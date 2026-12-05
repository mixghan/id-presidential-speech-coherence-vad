# Indonesian Presidential Speech Coherence & Affective Trajectories

Reproducible computational psycholinguistics pipeline for:
> **Antono, M. N., Lutfitasari, W., & Baiquni, M. I. (2026).** *Semantic Coherence and Affective Trajectories in Indonesian Presidential Speeches: A Computational Psycholinguistic Pilot Study of Official English Transcripts.*

## Overview
- **Corpus:** 10 official English speech transcripts (9,926 words; 604 analytical sentences after protocol filtering; 12 October–29 November 2026) from the Cabinet Secretariat of the Republic of Indonesia (`https://setkab.go.id/en/category/speech-transcript/`).
- **Semantic Coherence:** `sentence-transformers/all-mpnet-base-v2` (primary) and `sentence-transformers/all-MiniLM-L6-v2` (robustness check), computing adjacent local coherence, centroid-based global coherence, and shuffled-sentence baselines.
- **Affective Norms (VAD):** Warriner, Kuperman, & Brysbaert (2013) norms matched via POS-aware WordNet lemmatisation (`NLTK`).
- **Statistics:** Exact speech-level permutation tests (210 permutations) with Holm–Bonferroni correction, paired *t*-tests against shuffled baselines, and linear mixed-effects models (`statsmodels`).

## Repository Structure
- `scripts/00_import_manual.py` — Import formatted transcript files into JSONL.
- `scripts/01_fetch.py` — Polite REST API collector (for authorised full-corpus expansion).
- `scripts/02_features.py` — Preprocessing, protocol filtering, sentence embeddings, and lemmatised VAD scoring.
- `scripts/04_analysis.py` — Permutation tests, linear mixed-effects models, and RQ4 checks.
- `scripts/07_make_figures.py` — Generate 300 DPI publication figures (Figure 1 & Figure 2).
- `scripts/05_build_docx.py` & `scripts/06_build_docx_id.py` — Build formatted EN/ID `.docx` manuscripts.
- `requirements.txt` — Python dependencies.

## Data & Ethics Notice
Raw Setkab transcripts and third-party lexicon files (`Warriner et al., 2013`) are not redistributed in this repository in accordance with source terms and licensing. To replicate:
1. Install dependencies: `pip install -r requirements.txt`
2. Place `Ratings_Warriner_et_al.csv` in `data/` and convert `Word, V.Mean.Sum, A.Mean.Sum, D.Mean.Sum` to `data/vad_lexicon.csv`.
3. Run `python scripts/02_features.py --min-sent 15` and `python scripts/04_analysis.py`.

## License
Code in this repository is released under the **MIT License**.
