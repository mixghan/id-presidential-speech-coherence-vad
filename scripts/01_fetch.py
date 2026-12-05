"""Unduh transkrip Setkab (kategori Speech Transcript, ID 89) lewat REST API publik.
PENTING: jalankan massal HANYA setelah syarat penggunaan Setkab dicek / izin didapat.
Contoh uji kecil:  python 01_fetch.py --max-posts 5
"""
import argparse, json, re, time, pathlib
import requests
from bs4 import BeautifulSoup

API = "https://setkab.go.id/en/api/wp/v2/posts"
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "raw_posts.jsonl"
UA = "academic-research-bot (psycholinguistics study; contact: ISI_EMAIL_ANDA)"

def clean(html):
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "figure", "iframe"]):
        t.decompose()
    text = soup.get_text("\n")
    return re.sub(r"\n{2,}", "\n", text).strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-posts", type=int, default=5)
    ap.add_argument("--per-page", type=int, default=20)
    ap.add_argument("--delay", type=float, default=2.0, help="detik antar request")
    a = ap.parse_args()
    OUT.parent.mkdir(exist_ok=True)
    done = set()
    if OUT.exists():
        done = {json.loads(l)["id"] for l in OUT.open(encoding="utf-8")}
    n, page = 0, 1
    with OUT.open("a", encoding="utf-8") as f:
        while n < a.max_posts:
            r = requests.get(API, params={"categories": 89, "per_page": a.per_page, "page": page,
                                          "_fields": "id,date,link,title,content"},
                             headers={"User-Agent": UA}, timeout=30)
            if r.status_code != 200:
                print("Stop, HTTP", r.status_code); break
            items = r.json()
            if not items: break
            for it in items:
                if it["id"] in done: continue
                rec = {"id": it["id"], "date": it["date"], "url": it["link"],
                       "title": clean(it["title"]["rendered"]),
                       "text": clean(it["content"]["rendered"])}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n"); n += 1
                if n >= a.max_posts: break
            page += 1; time.sleep(a.delay)
    print("Tersimpan:", n, "->", OUT)

if __name__ == "__main__":
    main()
