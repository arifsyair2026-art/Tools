"""T-46 (PERBAIKAN #7): locate_stored_file wajib menemukan file nyata untuk
SETIAP urutan iterasi nama baru, bukan hanya untuk nama yang kebetulan pertama.

Regresi P7-1: `seen_dir` dulu dideklarasikan di luar loop nama sehingga nama
berikutnya tidak pernah diuji. Karena `new_files` adalah set, urutannya acak:
skrip repro eksternal pada kode lama gagal 4 dari 8 hash seed. Tes ini
mengulang skenario itu beberapa kali sehingga deteksinya kuat
(kode lama: ~0.5^5 peluang lolos).
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from stages.s6_control import locate_stored_file  # noqa: E402

BASE = "http://t"
EXPECT = b"CTRL"


class R:
    def __init__(self, code, content=b"", text=""):
        self.status_code = code
        self.content = content
        self.text = text


class FakeClient:
    """Hanya satu nama yang benar-benar ada di /uploads/."""

    def __init__(self, real_url, page):
        self.real_url = real_url
        self.page = page
        self.hits = []

    def get(self, url):
        self.hits.append(url)
        if url.rstrip("/") == BASE + "/panel":
            return R(200, self.page.encode(), self.page)
        if url == self.real_url:
            return R(200, EXPECT)
        return R(404)


class FakeTarget:
    base_url = BASE


class FakeCtx:
    def __init__(self, real_url, page):
        self.target = FakeTarget()
        self.client = FakeClient(real_url, page)
        self.phpinfo = {}


def _run_pair(tag_a, tag_b, real_tag):
    page = (f'<a href="/uploads/{tag_a}.jpg">{tag_a}.jpg</a> '
            f'<a href="/uploads/{tag_b}.jpg">{tag_b}.jpg</a>')
    real_url = f"{BASE}/uploads/{real_tag}.jpg"
    ctx = FakeCtx(real_url, page)
    url, name = locate_stored_file(
        ctx, R(302), "ctrl_zzz.jpg", EXPECT,
        action_url=BASE + "/panel/upload.php", strict=True,
        before_snapshot={"old.jpg"}, pages=[BASE + "/panel"],
    )
    return url, real_url, ctx.client.hits


def test_locate_finds_real_file_for_every_ordering():
    pasangan = [("aaa", "bbb"), ("bbb", "aaa"), ("ccc", "ddd"),
                ("ddd", "ccc"), ("eee", "fff")]
    gagal = []
    for a, b in pasangan:
        url, real_url, hits = _run_pair(a, b, b)
        if url != real_url:
            gagal.append({"nama": (a, b), "hits": hits})
    assert not gagal, f"{len(gagal)} skenario gagal menemukan file nyata: {gagal[:2]}"


def test_locate_probes_the_real_name():
    url, real_url, hits = _run_pair("aaa", "bbb", "bbb")
    assert url == real_url, f"hits={hits}"
    assert real_url in hits, f"nama nyata tidak pernah di-GET: {hits}"
