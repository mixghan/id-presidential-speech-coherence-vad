"""Impor transkrip tempel-manual (data/manual/*.txt) ke data/raw_posts.jsonl.
Format file: baris TITLE:, DATE:, URL:, lalu '---', lalu teks pidato.
"""
import json, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "data"
out = D / "raw_posts.jsonl"
with out.open("w", encoding="utf-8") as f:
    for i, p in enumerate(sorted((D / "manual").glob("*.txt")), 1):
        head, _, body = p.read_text(encoding="utf-8").partition("\n---\n")
        meta = dict(l.split(": ", 1) for l in head.splitlines() if ": " in l)
        f.write(json.dumps({"id": i, "date": meta.get("DATE", ""), "url": meta.get("URL", ""),
                            "title": meta.get("TITLE", p.stem), "text": body.strip()},
                           ensure_ascii=False) + "\n")
print("Diimpor ke", out)
