"""Hitung fitur per kalimat: koherensi lokal/global (embedding) dan VAD (lexicon).
Lexicon: file CSV/TSV dengan kolom word,valence,arousal,dominance (NRC VAD v2 atau Warriner).
Taruh di data/vad_lexicon.csv (NRC perlu diunduh manual sesuai lisensi).
"""
import json, re, pathlib, argparse
import numpy as np, pandas as pd
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.stem import WordNetLemmatizer
from nltk.corpus import wordnet as wn
from sentence_transformers import SentenceTransformer

D = pathlib.Path(__file__).resolve().parent.parent / "data"

# Metadata dari judul (aturan sederhana, periksa manual!)
INTL = re.compile(r"\b(APEC|ASEAN|G20|G7|BRICS|United Nations|UN\b|summit|bilateral|forum|"
                  r"Shenzhen|Manila|Beijing|Washington|Tokyo|Paris|London|Moscow|New Delhi)", re.I)
def meta(title):
    t = title.lower()
    jenis = ("press_statement" if "press statement" in t else
             "remarks" if "remarks" in t else
             "speech" if "speech" in t or "address" in t else "other")
    ctx = "international" if INTL.search(title) else "domestic"
    return jenis, ctx

# Salam pembuka/penutup dan daftar sapaan protokoler (dibuang dari analisis; laporkan di Method)
BOILER = re.compile(
    r"^(assalamu|wassalamu|bismillah|om |shalom|salve|namo|greetings of virtue|may peace|peace and|"
    r"good (morning|afternoon|evening)|distinguished|your (excellency|majesty)|excellencies|"
    r"ladies and gentlemen|leaders of|the (minister|chief|chairperson|coordinating|cabinet secretary|"
    r"head of|vice minister|president director|ambassador)|his excellency|medical doctors|"
    r"all distinguished|also present|thank you|once again, thank)", re.I)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="sentence-transformers/all-mpnet-base-v2")
    ap.add_argument("--min-sent", type=int, default=15)
    a = ap.parse_args()
    for pkg in ("punkt", "punkt_tab", "wordnet", "omw-1.4", "averaged_perceptron_tagger", "averaged_perceptron_tagger_eng"):
        nltk.download(pkg, quiet=True)
    lem = WordNetLemmatizer()
    def to_wn(tag):
        return wn.VERB if tag.startswith("V") else wn.ADJ if tag.startswith("J") else wn.ADV if tag.startswith("R") else wn.NOUN
    lexf = D / "vad_lexicon.csv"
    if lexf.exists():
        lex = pd.read_csv(lexf, sep=None, engine="python")
        lex["word"] = lex["word"].str.lower()
        lex = lex.drop_duplicates("word").set_index("word")[["valence", "arousal", "dominance"]]
    else:
        print("PERINGATAN: vad_lexicon.csv tidak ada; VAD dilewati (NaN).")
        lex = pd.DataFrame(columns=["valence", "arousal", "dominance"])
    model = SentenceTransformer(a.model)
    rows = []
    for line in (D / "raw_posts.jsonl").open(encoding="utf-8"):
        p = json.loads(line)
        sents = [s.strip() for s in sent_tokenize(p["text"]) if len(s.split()) >= 4
                 and not BOILER.match(s.strip())]
        if len(sents) < a.min_sent: continue
        jenis, ctx = meta(p["title"])
        emb = model.encode(sents, normalize_embeddings=True, show_progress_bar=False)
        cen = emb.mean(0); cen /= np.linalg.norm(cen)
        glob = emb @ cen
        loc = np.r_[np.nan, (emb[1:] * emb[:-1]).sum(1)]
        for i, s in enumerate(sents):
            raw_w = [x.lower() for x in word_tokenize(s) if x.isalpha()]
            w = [lem.lemmatize(tok, to_wn(pos)) if tok not in lex.index else tok
                 for tok, pos in nltk.pos_tag(raw_w)]
            v = lex.reindex(w).dropna()
            rows.append(dict(speech_id=p["id"], year=p["date"][:4], jenis=jenis, context=ctx,
                             n_sent=len(sents), sent_idx=i, pos=i / (len(sents) - 1),
                             local_coh=loc[i], global_coh=glob[i], n_words=len(w),
                             coverage=len(v) / max(len(w), 1),
                             valence=v.valence.mean() if len(v) else np.nan,
                             arousal=v.arousal.mean() if len(v) else np.nan,
                             dominance=v.dominance.mean() if len(v) else np.nan))
        # baseline acak (kalimat diacak) untuk uji artefak
        perm = np.random.default_rng(p["id"]).permutation(len(sents))
        e2 = emb[perm]
        for i in range(len(sents)):
            rows[-len(sents) + i]["local_coh_shuffled"] = np.nan if i == 0 else float(e2[i] @ e2[i - 1])
    out = pd.DataFrame(rows)
    out.to_csv(D / "features_sentence.csv", index=False)
    print(out.speech_id.nunique(), "pidato,", len(out), "kalimat ->", D / "features_sentence.csv")

if __name__ == "__main__":
    main()
