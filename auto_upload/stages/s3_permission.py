# stages/s3_permission.py
from collections import deque
from urllib.parse import urljoin
from selectolax.lexbor import LexborHTMLParser as HTMLParser
from core.stage import BaseStage
from core.context import ScanContext
from core.http import polite_delay, record_status

DRILL = (
    "ac=", "act=", "id=", "mod=", "page=", "edit", "add", "new", "upload",
    "save", "submit", "form", "gallery", "banner", "slider", "content",
    "social", "sitemap"
)
DENY = (
    "logout", "signout", "sign-out", "keluar", "delete", "remove",
    "hapus", "reset", "unsubscribe"
)
MAX_PAGES, MAX_DEPTH = 40, 2

class S3Permission(BaseStage):
    @property
    def name(self) -> str:
        return "Tahap 3 - Peta Panel (BFS)"

    def run(self, ctx: ScanContext) -> None:
        base = str(ctx.target.base_url).rstrip("/")
        roots = [u for u in (
            ctx.target.upload_url,
            ctx.panel_url,
            urljoin(base + "/", "/backend/admin.php"),
            urljoin(base + "/", "/admin/"),
            base + "/"
        ) if u]

        seen, queue = set(), deque()
        for r in roots:
            if r not in seen:
                seen.add(r)
                queue.append((r, 0))

        pages = 0
        while queue and pages < MAX_PAGES:
            if ctx.aborted or ctx.blocked_streak >= 2:
                print("      [!] Terdeteksi blokir. Berhenti crawl.")
                break
            url, depth = queue.popleft()
            if any(d in url.lower() for d in DENY):
                continue
            polite_delay(0.3, 1.0)
            try:
                res = ctx.client.get(url)
            except Exception:
                continue
            record_status(ctx, res.status_code)
            if ctx.aborted:
                break
            if res.status_code != 200:
                continue
            pages += 1
            ctx.crawl_pages.append(url)
            tree = HTMLParser(res.text)
            ctx.phpinfo.setdefault("links", []).append(url)

            if depth >= MAX_DEPTH:
                continue
            for a in tree.css("a[href]"):
                href = a.attributes.get("href")
                if not href:
                    continue
                full = urljoin(url, href)
                if not full.startswith(base):
                    continue
                low = full.lower()
                if any(d in low for d in DENY):
                    continue
                if full in seen:
                    continue
                seen.add(full)
                if any(k in low for k in DRILL):
                    queue.appendleft((full, depth + 1))
                else:
                    queue.append((full, depth + 1))
                print(f"      -> KANDIDAT LINK (d{depth+1}): {full}")

        # C-4: Fallback jika BFS tidak nemu link sama sekali
        if not ctx.crawl_pages:
            print("      [!] Tidak ada link ditemukan. Menggunakan fallback path umum.")
            base_paths = ["/admin", "/backend", "/panel"]
            actions = ["upload", "add", "edit", "list", "batch", "import", "save", "export"]
            mods = ["content", "gallery", "banner", "tour", "slider", "social", "sitemap", "profile", "user"]
            for b in base_paths:
                for act in actions:
                    ctx.crawl_pages.append(f"{b}/index.php?act={act}")
                for mod in mods:
                    ctx.crawl_pages.append(f"{b}/admin.php?mod={mod}")
                    ctx.crawl_pages.append(f"{b}/?page={mod}")

        ctx.allowed_actions = ctx.crawl_pages
        print(f"      -> {len(ctx.crawl_pages)} halaman diperiksa, {len(seen)} URL dilihat.")