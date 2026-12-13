# stages/s3_permission.py
from selectolax.lexbor import LexborHTMLParser as HTMLParser
from core.stage import BaseStage
from core.context import ScanContext
from urllib.parse import urljoin

class S3Permission(BaseStage):
    @property
    def name(self) -> str: return "Tahap 3 - Peta Permission & Crawler"

    def run(self, ctx: ScanContext) -> None:
        print(f"  [{self.name}] Memetakan link dari halaman panel...")
        
        base_urls = [ctx.target.base_url, urljoin(ctx.target.base_url, "/admin"), urljoin(ctx.target.base_url, "/backend")]
        if ctx.target.upload_url:
            base_urls.insert(0, ctx.target.upload_url)
            
        found_links = set()
        
        # G-1 & G-2: Crawl Link & Drill-down
        from core.http import polite_delay
        for b_url in base_urls:
            polite_delay() # C-6: Jeda
            try:
                res = ctx.client.get(b_url)
                if res.status_code == 200:
                    tree = HTMLParser(res.text)
                    for a in tree.css("a[href]"):
                        href = a.attributes.get("href")
                        if not href: continue
                        
                        full_link = urljoin(b_url, href)
                        # Filter link yang mengandung kata kunci relevan
                        if any(k in full_link.lower() for k in ["upload", "file", "add", "edit", "ac=", "mod=", "act=", "id="]):
                            found_links.add(full_link)
            except Exception:
                pass
                
        for link in found_links:
            ctx.allowed_actions.append(link)
            print(f"      -> KANDIDAT LINK: {link}")
            
        # Fallback: kalau nggak nemu link sama sekali, coba tebak path umum
        if not ctx.allowed_actions:
            print("      [!] Tidak ada link ditemukan. Menggunakan fallback path umum.")
            base_paths = ["/admin", "/backend", "/panel"]
            # D-1: Lengkapi daftar act
            actions = ["upload", "add", "edit", "list", "batch", "import", "save", "export", "insert", "update", "delete"]
            for base in base_paths:
                for act in actions:
                    ctx.allowed_actions.append(f"{base}/index.php?act={act}")