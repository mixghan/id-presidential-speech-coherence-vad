"""Build a clean, justified English .docx manuscript following the Hieroglyph template."""
import pathlib, re
from docx import Document
from docx.shared import Cm, Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "manuscript-hieroglyph-en.docx"
FIG = ROOT / "results" / "lintasan_en.png"
FIG2 = ROOT / "results" / "perbandingan_konteks_en.png"
FONT = "Palatino Linotype"

def set_font(run, size=12, bold=False, italic=False, color=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_rich_runs(p, text, size=12, base_bold=False, base_italic=False):
    """Parse *italic* and **bold** inline markers cleanly."""
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            set_font(r, size=size, bold=True, italic=base_italic)
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            set_font(r, size=size, bold=base_bold, italic=True)
        else:
            r = p.add_run(tok)
            set_font(r, size=size, bold=base_bold, italic=base_italic)

def add_body(doc, text, size=12, space_after=6, justify=True, first_line_indent=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if first_line_indent:
        p.paragraph_format.first_line_indent = Cm(first_line_indent)
    add_rich_runs(p, text, size=size)
    return p

def add_heading(doc, text, size=12, space_before=12, space_after=4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_font(r, size=size, bold=True)
    return p

def style_table(table, col_widths=None, font_size=10):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="444444"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="444444"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)
    for r_idx, row in enumerate(table.rows):
        for c_idx, cell in enumerate(row.cells):
            if col_widths and c_idx < len(col_widths):
                cell.width = Cm(col_widths[c_idx])
            tcPr = cell._tc.get_or_add_tcPr()
            if r_idx == 0:
                tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="EFEFEF"/>'))
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx <= 2 else WD_ALIGN_PARAGRAPH.RIGHT
                for run in p.runs:
                    set_font(run, size=font_size, bold=(r_idx == 0))

def add_table_data(doc, caption, headers, rows, col_widths=None):
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(8)
    cap.paragraph_format.space_after = Pt(4)
    cap.paragraph_format.keep_with_next = True
    add_rich_runs(cap, caption, size=10)
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    for j, h in enumerate(headers):
        tbl.rows[0].cells[j].text = h
    for i, row in enumerate(rows, 1):
        for j, val in enumerate(row):
            tbl.rows[i].cells[j].text = val
    style_table(tbl, col_widths=col_widths, font_size=10)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

def main():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)

    # Title & Author Block
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_title.paragraph_format.space_after = Pt(6)
    r_t = p_title.add_run(
        "Semantic Coherence and Affective Trajectories in Indonesian Presidential Speeches: "
        "A Computational Psycholinguistic Pilot Study of Official English Transcripts"
    )
    set_font(r_t, size=18, bold=True)

    p_auth = doc.add_paragraph()
    p_auth.paragraph_format.space_after = Pt(2)
    add_rich_runs(p_auth, "**Mixghan Norman Antono¹*, Wevi Lutfitasari¹, Masykur Izzy Baiquni²**", size=11)

    p_aff = doc.add_paragraph()
    p_aff.paragraph_format.space_after = Pt(8)
    add_rich_runs(
        p_aff,
        "¹ Universitas Trunojoyo Madura, Jl. Raya Telang, Kamal, Bangkalan, East Java 69162, Indonesia\n"
        "² Doctoral Program in Indonesian Language Education, Universitas Negeri Yogyakarta, Jl. Colombo No. 1, Karangmalang, Yogyakarta 55281, Indonesia\n"
        "*Correspondence: mixghan.norman@trunojoyo.ac.id",
        size=8
    )

    # Template Two-Column Metadata + Abstract Box
    meta_tbl = doc.add_table(rows=1, cols=2)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = meta_tbl.rows[0].cells
    c0.width = Cm(5.5)
    c1.width = Cm(11.5)
    tblPr = meta_tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="888888"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="888888"/>'
        '<w:insideV w:val="single" w:sz="6" w:space="0" w:color="888888"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideH w:val="none"/>'
        '</w:tblBorders>'
    ))
    p_left = c0.paragraphs[0]
    p_left.paragraph_format.space_after = Pt(2)
    add_rich_runs(
        p_left,
        "DOI: https://doi.org/10.xxxxx/xxxxx\n"
        "*Correspondence: Mixghan Norman Antono\n"
        "Email: mixghan.norman@trunojoyo.ac.id\n"
        "Received: [date]\nAccepted: [date]\nPublished: [date]\n\n"
        "Copyright: © 2026 by the authors. Submitted for open access publication under the terms and "
        "conditions of the Creative Commons Attribution (CC BY) license "
        "(http://creativecommons.org/licenses/by/4.0/).",
        size=8
    )

    p_abs = c1.paragraphs[0]
    p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs.paragraph_format.space_after = Pt(4)
    p_abs.paragraph_format.line_spacing = 1.1
    add_rich_runs(
        p_abs,
        "**Abstract:** Political speeches serve as a naturalistic window into how leaders organise meaning "
        "and modulate emotion for diverse audiences. This exploratory pilot study examines how semantic "
        "coherence and affective valence, arousal, and dominance unfold across Indonesian presidential "
        "speeches, and whether these patterns differ between international and domestic contexts. Ten "
        "official English transcripts (9,926 words; 12 October-29 November 2026) published by the Indonesian "
        "Cabinet Secretariat were preprocessed to remove protocol salutations, yielding 604 analytical "
        "sentences. Local coherence (cosine similarity between adjacent sentence embeddings from "
        "all-mpnet-base-v2), global coherence (similarity to the speech centroid), and lemmatised "
        "sentence-level affective norms (Warriner et al., 2013) were computed and analysed using linear "
        "mixed-effects models and speech-level permutation tests. Observed local coherence significantly "
        "exceeded a sentence-shuffled baseline across all speeches (t(9) = 6.38, p < .001), confirming "
        "sensitivity to discourse structure. International speeches exhibited higher local coherence "
        "(+0.100, p_perm = .024), global coherence (+0.154, p_perm = .005), valence (+0.171, p_perm = .010), "
        "and arousal (+0.121, p_perm = .005) than domestic speeches, while global coherence declined toward "
        "speech closings (b = -0.051, 95% CI [-0.082, -0.021]). Lemmatised affective lexicon coverage "
        "averaged 49.1%, and lower local coherence consistently predicted larger sentence-to-sentence "
        "arousal shifts even after controlling for sentence length and lexicon coverage (b = -0.258, 95% CI "
        "[-0.388, -0.128]). The study demonstrates a transparent, reproducible computational pipeline for "
        "official translated political discourse and provides variance estimates for future full-corpus research.",
        size=9
    )
    p_kw = c1.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_kw.paragraph_format.space_before = Pt(2)
    add_rich_runs(
        p_kw,
        "**Keywords:** computational psycholinguistics; discourse coherence; sentence embeddings; affective norms; Indonesian presidential speech",
        size=9
    )

    # 1. Introduction
    add_heading(doc, "Introduction", size=12, space_before=14)
    intro_paras = [
        "Presidential speeches do not merely function as channels for policy delivery; they are persuasive texts designed so that listeners and readers can comprehend complex ideas, sustain attention, and respond emotionally. From the perspective of discourse psycholinguistics, the effectiveness of a speech rests on two cognitive-linguistic mechanisms operating in parallel: managing semantic coherence across sentences so recipients can construct an integrated mental representation without excessive processing load, and regulating affective trajectories through lexical choices that modulate emotional tone across the text. In contemporary diplomacy, presidential addresses are also disseminated as official English translations published openly to global audiences, making the coherence and affective resonance of those official translated texts an important bridge between domestic communication and international diplomacy.",
        "From the standpoint of discourse comprehension, listeners do not store sentences in isolation word by word; instead, they integrate information across sentences into a unified mental representation known as a situation model (Kintsch, 1988, 1998; Zwaan & Radvansky, 1998), aligning with psycholinguistic findings on the interplay among memory, cognition, and lexical retrieval in language processing (Antono & Halimah, 2025). The ease of constructing a situation model depends heavily on two levels of coherence: local coherence, referring to the semantic connectedness between adjacent sentences, and global coherence, referring to the alignment of each sentence with the overarching theme of the discourse. Computationally, Foltz, Kintsch, and Landauer (1998) demonstrated that textual coherence can be measured objectively through vector-based semantic similarity across text segments, an approach further developed in automated cohesion tools such as Coh-Metrix (Graesser et al., 2004) and eye-tracking investigations of causal and semantic text relations (Nahatame, 2022). That classic Latent Semantic Analysis approach has been substantially advanced by transformer-based sentence embeddings such as Sentence-BERT and MPNet (Reimers & Gurevych, 2019; Song et al., 2020), which have proven effective in modelling coherence in natural speech (Bedi et al., 2015) and capturing contextual semantic similarity at the sentence level without relying on identical surface word overlap.",
        "With respect to emotion, affective meaning in psycholinguistics is commonly mapped onto the circumplex model of affect along three core dimensions: valence (positive versus negative pleasantness), arousal (emotional activation or intensity), and dominance (perceived control or authority) (Russell, 1980). The availability of large-scale psycholinguistic norms rated by native English speakers, such as the 13,915-lemma norms by Warriner, Kuperman, and Brysbaert (2013) and the NRC VAD Lexicon by Mohammad (2018), enables automated measurement of affective content at the sentence level. When computed sequentially from opening to closing, these scores form an emotional arc, an approach popularized by Reagan et al. (2016) in modelling narrative structure across large text corpora. In political discourse, mapping such trajectories can reveal whether a speaker maintains a measured technocratic tone, builds intensity mid-speech, or closes on an optimistic note.",
        "In the Indonesian context, linguistic scholarship on presidential speeches across the Joko Widodo and Prabowo Subianto administrations has grown steadily, yet remains dominated by qualitative or critical-descriptive approaches. Prior studies have largely focused on Critical Discourse Analysis (CDA) to uncover ideology and power legitimation in victory and inauguration speeches (Muhibbun & Priyadarshani, 2024; Hariati & Purwarno, 2025), rhetorical strategies at international summits and national public addresses (Nugraha et al., 2025; Saputra et al., 2023), socio-pragmatic and language-function analyses of Indonesian oral discourse and traditional performances (Saddhono, 2012; Saddhono & Rakhmawati, 2018; Setyawan et al., 2023), Systemic Functional Linguistics (SFL) analyses of transitivity in campaign addresses and translated G20 presidential texts (Guswita & Suhardi, 2020; Hardiyanti et al., 2023), and analyses of translation methods and styles in rendering Indonesian presidential speeches into English and other languages (Pamungkas, 2020; Hutabarat, 2021). While these studies offer rich insights into ideological choices and grammatical structures, manual close-reading methods face limitations in quantifying micro-level sentence-to-sentence dynamics and are difficult to replicate identically across multiple speeches.",
        "The Cabinet Secretariat of the Republic of Indonesia (Setkab RI) routinely publishes official English transcripts of presidential remarks, speeches, and press statements across domestic and international events, providing an open corpus suitable for automated, reproducible measurement. To date, however, little research in Indonesian applied linguistics and political discourse has simultaneously combined transformer-based semantic coherence and valence-arousal-dominance (VAD) trajectories on official English presidential transcripts, or compared their dynamics between scripted international forum addresses and semi-spontaneous domestic events.",
        "Addressing this gap, the present study is designed as an exploratory case study of ten official English transcripts of Indonesian presidential speeches published by Setkab RI between 12 October and 29 November 2026. Specifically, the study investigates how valence, arousal, and dominance trajectories unfold across each speech, how local and global semantic coherence vary by sentence position and whether observed coherence exceeds a shuffled-sentence baseline, and whether coherence and affective patterns tend to differ between international and domestic contexts. Given the small sample size (N = 10 speeches; 604 analytical sentences after preprocessing), the findings are framed strictly as an exploratory baseline and a feasibility test of a transparent, reproducible computational pipeline for future full-corpus research rather than statistical generalisations across all presidential communication."
    ]
    for para in intro_paras:
        add_body(doc, para, size=12)

    # 2. Methodology
    add_heading(doc, "Methodology", size=12, space_before=12)
    add_body(
        doc,
        "This study employed a computational corpus design using publicly available secondary government texts without recruiting human participants. The dataset comprised ten official English transcripts published under the Speech Transcript category on the Cabinet Secretariat of the Republic of Indonesia website (setkab.go.id/en/category/speech-transcript/) between 12 October and 29 November 2026, totalling 9,926 words. Because automated probing of the server's robots.txt file indicated access restrictions, all texts in this pilot corpus were collected directly from the official public pages with source URLs recorded for attribution, and raw texts are not redistributed. Corpus composition is detailed in Table 1."
    )

    add_table_data(
        doc,
        "**Table 1.** Summary of the Indonesian Presidential Speech Transcript Corpus (12 October-29 November 2026)",
        ["ID", "Date", "Type (Title)", "Context", "Words", "Raw Sent. (>=4 w)", "Analysed Sent."],
        [
            ["1", "16 Nov 2026", "Remarks (27th ASEAN-ROK Summit)", "International", "384", "24", "22"],
            ["2", "17 Nov 2026", "Remarks (29th ASEAN-Japan Summit)", "International", "448", "26", "24"],
            ["3", "19 Nov 2026", "Remarks (33rd APEC Leaders' Meeting)", "International", "571", "41", "37"],
            ["4", "29 Nov 2026", "Remarks (Harapan Kita-Tokushukai Inaug.)", "Domestic", "1,423", "88", "65"],
            ["5", "23 Nov 2026", "Press Statement (VP Nominee Submission)", "Domestic", "415", "26", "23"],
            ["6", "17 Nov 2026", "Remarks (21st East Asia Summit)", "International", "508", "33", "32"],
            ["7", "15 Nov 2026", "Remarks (49th ASEAN Summit Plenary)", "International", "952", "59", "55"],
            ["8", "14 Nov 2026", "Remarks (114th Muhammadiyah Anniv.)", "Domestic", "3,708", "291", "267"],
            ["9", "12 Oct 2026", "Remarks (Forest Fire Limited Meeting)", "Domestic", "562", "51", "48"],
            ["10", "12 Oct 2026", "Press Statement (Indonesia-Egypt Bilateral)", "International", "955", "39", "31"],
            ["", "**Total**", "", "", "**9,926**", "**678**", "**604**"],
        ],
        col_widths=[1.0, 2.3, 5.5, 2.3, 1.5, 2.2, 2.2]
    )

    meth_paras = [
        "Metadata coding followed explicit title-based rules because website category labels on Setkab were inconsistent between Remarks and Speech Transcript even when titles shared the same Remarks prefix. Speech type was determined from the opening phrase of the title (Remarks vs. Press Statement), while context was coded as international when the title contained foreign forum, location, or bilateral diplomatic markers (e.g., ASEAN, APEC, East Asia Summit, bilateral, Manila, Shenzhen) and domestic otherwise. In Speeches 5 and 9, which included multi-speaker exchanges, utterances by non-presidential speakers (journalists, the Assembly Speaker, Cabinet Secretary, Head of BNPB, and Regional Military Commander) were excluded so that only presidential utterances were analysed. In addition, Speech 8 accounted for 37.4% of all corpus words and contained extensive semi-spontaneous delivery; its influence was controlled statistically via speech length and evaluated in a sensitivity analysis excluding Speech 8. As a data-transparency note, Speech 7 was delivered on 15 November 2026 and referenced the 2015 forest-fire episode as historical context for regional cooperation; the text was analysed verbatim as published in the official transcript.",
        "During preprocessing, each transcript was segmented into sentences using NLTK's sent_tokenize (punkt/punkt_tab). Sentences shorter than four words were removed to avoid fragmentary semantic representations. Opening prayers, religious greetings, closing thanks, and lengthy protocol honorific lists (e.g., Bismillahirrahmanirrahim, Assalamu'alaikum, Excellencies, Distinguished, Ladies and Gentlemen, The Minister of...) were filtered out using a deterministic regular expression so that lists of officials would not distort coherence or affective scores. Across 678 raw sentences of at least four words, this filter removed 74 sentences (10.9%), leaving 604 analytical sentences. Relative sentence position within each speech was normalised as p_i = i / (n - 1) on a 0 (opening) to 1 (closing) scale.",
        "Semantic coherence was quantified by encoding each analytical sentence into a 768-dimensional L2-normalised vector using sentence-transformers/all-mpnet-base-v2 (Reimers & Gurevych, 2019; Song et al., 2020). Because vectors are unit-normalised, cosine similarity equals the dot product. Local coherence for sentence i >= 1 was defined as C_local(i) = e_i . e_{i-1}, capturing adjacent sentence-to-sentence semantic continuity. Global coherence was defined as C_global(i) = e_i . c_hat, where c_hat is the L2-normalised centroid of all sentence vectors in the same speech. To verify that observed local coherence reflected genuine discourse ordering rather than topic-level lexical overlap, a shuffled baseline was constructed by randomly permuting sentence order within each speech using a deterministic random seed (speech_id) and recomputing adjacent cosine similarity.",
        "Affective content was measured lexically using the psycholinguistic norms of Warriner, Kuperman, and Brysbaert (2013), comprising 13,915 English lemmas rated by human judges on 1-to-9 scales for valence, arousal, and dominance. Each sentence was word-tokenised with NLTK (word_tokenize), filtered to alphabetic tokens, and lowercased. To handle inflected word forms not directly listed in the lemma table, part-of-speech tagging (averaged_perceptron_tagger_eng) followed by WordNet lemmatisation (WordNetLemmatizer) was applied to tokens absent from the direct index. Sentence-level valence, arousal, and dominance were computed as the mean scores of matched words, alongside lexicon coverage (proportion of alphabetic words matched per sentence). Inferential affective models were restricted to sentences exceeding 20% lexicon coverage (n = 595) to minimise noise from sparsely matched sentences.",
        "Statistical analyses were conducted in Python (statsmodels, scipy) at two complementary levels matching the hierarchical data structure. First, at the speech level as the true independent unit (N = 10), differences between international (n = 6) and domestic (n = 4) speech means were tested using exact permutation tests across all 210 combinations (minimum theoretical two-sided p = .010) with Holm-Bonferroni correction (p_Holm) for multiple testing, consistent with permutation-based quantitative approaches in Indonesian linguistics (Saddhono & Hartanto, 2021), while observed versus shuffled local coherence was compared via a speech-level paired t-test. Second, at the sentence level (n = 604), linear mixed-effects models (LMM; REML estimation) with random intercepts by speech_id tested context, log speech length (log n_sent), and linear and quadratic position effects. Sensitivity checks excluded Speech 8, replicated coherence computation with a second embedding model (sentence-transformers/all-MiniLM-L6-v2), and tested whether local coherence predicted sentence-to-sentence arousal shifts (|delta arousal|) while controlling for current and preceding sentence length (log words), lexicon coverage, and stricter word-count subsets (>=3 scored words; >=10 words). All estimates are reported with 95% confidence intervals and interpreted strictly as exploratory."
    ]
    for para in meth_paras:
        add_body(doc, para, size=12)

    # 3. Result and Discussion
    add_heading(doc, "Result and Discussion", size=12, space_before=12)
    add_body(
        doc,
        "Following the removal of 74 protocol and salutation sentences (10.9%) from 678 raw sentences, 604 analytical sentences remained across the ten transcripts. Baseline validation confirmed that observed local coherence significantly exceeded the sentence-shuffled baseline in every speech (speech-level paired t-test, N = 10: t(9) = 6.38, p < .001), ranging from 0.391 versus 0.359 in Speech 2 to 0.314 versus 0.123 in Speech 8 and 0.510 versus 0.377 in Speech 10. This confirms that all-mpnet-base-v2 captures genuine sequential discourse structure rather than general within-speech topical similarity. Descriptive statistics per speech are presented in Table 2."
    )

    add_table_data(
        doc,
        "**Table 2.** Descriptive Statistics for Semantic Coherence and Lemmatised Affective Norms (Warriner et al., 2013) per Speech",
        ["ID", "Ctx", "Type", "n", "Local (M ± SD)", "Global (M)", "Shuffled", "Valence", "Arousal", "Dominance", "VAD Cov."],
        [
            ["1", "Int.", "Remarks", "22", ".421 ± .123", ".592", ".320", "5.985", "3.999", "5.845", "60.6%"],
            ["2", "Int.", "Remarks", "24", ".391 ± .125", ".582", ".359", "6.167", "4.045", "5.899", "51.8%"],
            ["3", "Int.", "Remarks", "37", ".311 ± .137", ".529", ".273", "5.942", "4.036", "5.615", "51.6%"],
            ["6", "Int.", "Remarks", "32", ".394 ± .153", ".576", ".283", "5.881", "3.971", "5.838", "53.1%"],
            ["7", "Int.", "Remarks", "55", ".384 ± .157", ".535", ".260", "5.864", "4.109", "5.788", "51.3%"],
            ["10", "Int.", "Press st.", "31", ".510 ± .136", ".630", ".377", "5.948", "4.021", "5.835", "49.2%"],
            ["4", "Dom.", "Remarks", "65", ".311 ± .215", ".399", ".163", "5.825", "3.921", "5.538", "46.5%"],
            ["5", "Dom.", "Press st.", "23", ".299 ± .169", ".501", ".250", "5.739", "3.879", "5.666", "47.1%"],
            ["8", "Dom.", "Remarks", "267", ".314 ± .181", ".357", ".123", "5.822", "3.937", "5.692", "47.4%"],
            ["9", "Dom.", "Remarks", "48", ".284 ± .199", ".425", ".176", "5.788", "3.901", "5.774", "49.8%"],
        ],
        col_widths=[0.8, 1.1, 1.6, 0.9, 2.4, 1.7, 1.5, 1.7, 1.7, 1.9, 1.7]
    )

    add_body(
        doc,
        "WordNet-based lemmatisation raised Warriner lexicon coverage from 31.8% to an average of 49.1% of words per sentence (range 46.5%-60.6%), leaving only 1 of 604 sentences without matched words and allowing 595 sentences to meet the 20% coverage threshold. As shown in Table 2, speech-level affective means clustered around the midpoint of the 1-to-9 scale: valence from 5.74 to 6.17, arousal from 3.88 to 4.11, and dominance from 5.54 to 5.90. Across early (0-33%), middle (33-66%), and late (66-100%) segments, speech-averaged valence shifted slightly from 5.91 to 5.85 and 5.93, whereas arousal (3.96, 3.99, 4.00) and dominance (5.73, 5.71, 5.80) remained flat. In the mixed-effects model (n = 595), neither linear position (b = -0.072, 95% CI [-0.210, 0.066], p = .304) nor quadratic position (b = 0.476, 95% CI [-0.051, 1.004], p = .077) yielded reliable trends, and trajectories in Figure 1 (right panel) fluctuated without a single shared narrative arc. Qualitatively, sentence-level scores aligned with intuitive affective meaning: high-valence sentences expressed nurturing or optimism (e.g., \"Twenty thousand kindergartens, 20,000 Indonesian children are educated, nurtured, and raised\", Speech 8; V = 6.66, A = 4.19, coverage 60%), whereas the lowest valence and highest arousal occurred in references to firefighting casualties (\"We have lost 16, died, many more wounded fighting the fire\", Speech 7; V = 3.58, A = 5.58, coverage 50%) and regional conflict risks (\"Any conflict in the Indo-Pacific would carry far-reaching and devastating consequences\", Speech 6; V = 4.12, A = 4.50, coverage 56%), while normative calls on technological equity paired positive valence with elevated arousal (\"Innovation must not become a new wall between the rich and the poor\", Speech 3; A = 4.78, V = 5.99, coverage 54%)."
    )

    if FIG.exists():
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(str(FIG), width=Cm(16.5))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_cap.paragraph_format.space_after = Pt(8)
        add_rich_runs(
            p_cap,
            "**Figure 1.** Trajectories of local coherence (A), global coherence (B), and affective valence (C) across relative speech position (10%-90%). Solid blue lines with circles show the international speech mean (n = 6), dashed red lines with squares show the domestic speech mean (n = 4), shaded bands denote +/-1 SE across speeches, numeric labels indicate segment means, and faint background lines show individual speeches.",
            size=10
        )

    add_body(
        doc,
        "With respect to discourse position (Figure 1, left panel), speech-averaged local coherence remained stable across opening (0.365), middle (0.365), and closing (0.357) segments, consistent with mixed-effects position estimates (linear b = -0.012, 95% CI [-0.061, 0.037], p = .639; quadratic b = 0.055, 95% CI [-0.134, 0.243]). This stability held across both international (0.404, 0.401, 0.403) and domestic speeches (0.306, 0.310, 0.288), with no position-by-context interaction (b = 0.000, 95% CI [-0.103, 0.104], p = .994). Even so, Speech 4 (domestic) exhibited a notable local-coherence drop in its final third (from 0.357 in the middle to 0.226 at the end) as the speaker shifted to personal anecdotes and informal remarks. Linguistically, the highest local-coherence pairs reflected tight syntactic parallelism and semantic continuation, such as in Speech 4 (\"We hope that the Indonesian people will no longer need to travel abroad and incur substantial expenses to obtain medical treatment\" followed by \"We also hope that the people from remote areas of Indonesia will no longer have to travel long distances by air to receive the care they need\"; C_local = 0.888) and Speech 10 (\"These agreements reflect our shared commitment to further strengthening the strategic partnership between Indonesia and Egypt\" followed by \"Guided by the spirit of brotherhood that has long united our two countries and our shared commitment...\"; C_local = 0.818). Conversely, the lowest local-coherence transitions marked abrupt topic switches or spontaneous audience interactions, such as at the end of Speech 4 (\"I do not want to undergo surgery\" followed by \"Are all of you from of the Ministry of Health?\"; C_local = -0.080) and an unbridged shift from export reporting to regional problems in Speech 8 (\"It must not be 100 tons in reality but only 50 or 30 tons on paper\" followed by \"The governors have reported that many regions are facing various problems\"; C_local = -0.026)."
    )
    add_body(
        doc,
        "By contrast, global coherence declined progressively toward speech closings (speech-averaged early 0.515, middle 0.526, late 0.498; full-corpus LMM linear b = -0.051, 95% CI [-0.082, -0.021], p = .001; see Figure 1, middle panel). Disaggregating by context revealed that this downward shift was more pronounced in domestic speeches (0.420, 0.442, 0.400; domestic slope b = -0.059, 95% CI [-0.097, -0.021]) than international speeches (0.578, 0.582, 0.563; interaction b = +0.022, 95% CI [-0.043, 0.086], p = .512). Moreover, excluding Speech 8 attenuated the positional slope and widened the confidence interval across zero (b = -0.029, 95% CI [-0.071, 0.014], p = .186)."
    )
    add_body(
        doc,
        "Contextual comparisons summarised in Table 3 and illustrated in Figure 2 revealed much sharper differences across the expanded ten-speech corpus (6 international vs. 4 domestic; 210 permutations). Under exact speech-level permutation tests with Holm-Bonferroni correction, all four primary differences remained below .05: international speeches scored higher on local coherence (0.402 vs. 0.302; difference = +0.100, p_perm = .024, p_Holm = .048), global coherence (0.574 vs. 0.420; +0.154, p_perm = .005, p_Holm = .024), valence (5.965 vs. 5.794; +0.171, p_perm = .010, p_Holm = .029), and arousal (4.030 vs. 3.909; +0.121, p_perm = .005, p_Holm = .024), whereas dominance did not reach conventional significance (5.803 vs. 5.667; +0.136, p_perm = .076, p_Holm = .076). In sentence-level LMMs controlling for log speech length, international context remained positively associated with local coherence (b = 0.098, 95% CI [0.017, 0.178]), global coherence (b = 0.115, 95% CI [0.072, 0.157]), valence (b = 0.137, 95% CI [0.011, 0.262]), and arousal (b = 0.150, 95% CI [0.068, 0.232]), while speech length correlated negatively with global coherence (b = -0.054, 95% CI [-0.081, -0.027]). Excluding Speech 8 yielded consistent coherence estimates (local b = 0.102, 95% CI [0.027, 0.178], p = .008; global b = 0.135, 95% CI [0.077, 0.193], p < .001). Furthermore, robustness checks using a second embedding model (all-MiniLM-L6-v2) showed strong sentence-level correlation with all-mpnet-base-v2 (r = 0.897 for local coherence; r = 0.900 for global coherence), confirmed the shuffled-baseline advantage (t(9) = 5.04, p < .001), and replicated higher global coherence in international speeches (+0.121, p_perm = .005), with local coherence showing a more moderate positive difference (+0.054, p_perm = .071)."
    )

    if FIG2.exists():
        p_img2 = doc.add_paragraph()
        p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img2.paragraph_format.space_before = Pt(6)
        p_img2.paragraph_format.space_after = Pt(4)
        p_img2.paragraph_format.keep_with_next = True
        p_img2.add_run().add_picture(str(FIG2), width=Cm(16.5))

        p_cap2 = doc.add_paragraph()
        p_cap2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_cap2.paragraph_format.space_after = Pt(8)
        add_rich_runs(
            p_cap2,
            "**Figure 2.** Speech-level comparison between international (n = 6, blue) and domestic (n = 4, red) contexts across local coherence, global coherence, valence, arousal, and dominance. Transparent dots represent individual speeches, solid markers with numeric labels show group means (+/-1 SE), and p-values below panel titles come from exact speech-level permutation tests (210 permutations).",
            size=10
        )

    add_table_data(
        doc,
        "**Table 3.** Summary of Speech-Level Permutation Tests (N = 10), Holm-Bonferroni Correction, and Sentence-Level Mixed-Effects Models",
        ["Measure", "Diff. (Int. - Dom.)", "p_perm", "p_Holm", "LMM Est. (b)", "95% CI"],
        [
            ["Local Coherence", "+0.100", ".024", ".048", "+0.098", "[0.017, 0.178]"],
            ["Global Coherence", "+0.154", ".005", ".024", "+0.115", "[0.072, 0.157]"],
            ["Valence", "+0.171", ".010", ".029", "+0.137", "[0.011, 0.262]"],
            ["Arousal", "+0.121", ".005", ".024", "+0.150", "[0.068, 0.232]"],
            ["Dominance", "+0.136", ".076", ".076", "+0.117", "[-0.036, 0.269]"],
        ],
        col_widths=[3.6, 2.5, 2.0, 2.0, 2.7, 4.2]
    )

    add_body(
        doc,
        "Finally, with lemmatised coverage at 49.1% across ten speeches (n = 592 sentence pairs), the exploratory check examining whether lower local coherence predicted larger sentence-to-sentence arousal shifts (|delta arousal|) proved robust across all specifications. Uncontrolled local coherence correlated negatively with |delta arousal| (b = -0.323, 95% CI [-0.454, -0.191], p < .001); adding current and preceding sentence length yielded b = -0.273 (95% CI [-0.403, -0.143], p < .001); and adding lexicon coverage maintained the effect at b = -0.258 (95% CI [-0.388, -0.128], p < .001). The association also held when restricted to sentence pairs with at least three scored words in both sentences (n = 482: b = -0.252, 95% CI [-0.385, -0.118], p < .001) and longer sentences of at least ten words (n = 257: b = -0.193, 95% CI [-0.357, -0.029], p = .021)."
    )

    # 4. Discussion
    add_heading(doc, "Discussion", size=12, space_before=12)
    disc_paras = [
        "This pilot study examined how embedding-based semantic coherence and lemmatised lexicon-based affective trajectories behave across ten official English transcripts of Indonesian presidential speeches. Taken together, the findings demonstrate consistent patterns across both coherence and affective dimensions. Observed local coherence reliably surpassed a sentence-shuffled baseline across all transcripts (t(9) = 6.38, p < .001), local coherence remained stable across discourse position, global coherence declined toward speech closings (b = -0.051) and was higher in international than domestic speeches (p_perm = .005), and with 49.1% lemmatised lexicon coverage, international speeches exhibited higher local coherence, valence, and arousal while lower local coherence consistently predicted larger sentence-to-sentence arousal shifts (b = -0.258, p < .001).",
        "From a psycholinguistic perspective, the divergence between stable local coherence and declining global coherence illuminates how speakers manage listener comprehension load. Within Kintsch's (1988, 1998) Construction-Integration model and Zwaan and Radvansky's (1998) situation-model framework, listeners rely on continuous sentence-to-sentence links to integrate incoming propositions smoothly (Foltz et al., 1998). Maintaining steady local coherence across both scripted diplomatic remarks and looser domestic remarks prevents abrupt local processing disruptions. By contrast, the gradual decline in global coherence toward speech closings, concentrated in longer semi-spontaneous domestic speeches (Speeches 4 and 8), reflects a functional rhetorical shift from core policy arguments to personal anecdotes, gratitude, and ceremonial remarks further from the central topic centroid.",
        "The higher coherence, valence, and arousal observed in international speeches also highlight the interplay among forum context, delivery style, and official translation practices. International remarks at ASEAN, APEC, the East Asia Summit, and the Indonesia-Egypt bilateral press statement (Speech 10, which recorded the highest local and global coherence at 0.510 and 0.630) are typically concise, scripted around focused multilateral or diplomatic agendas, and translated into standardised English rich in positive, urgent diplomatic vocabulary. Conversely, domestic transcripts included operational crisis briefings (Speech 9, lowest local coherence at 0.284) and lengthy semi-spontaneous addresses (Speeches 4 and 8). These quantitative patterns complement prior qualitative CDA, SFL, socio-pragmatic, and rhetorical studies of Indonesian presidential discourse (Saddhono, 2012; Saddhono & Rakhmawati, 2018; Guswita & Suhardi, 2020; Pamungkas, 2020; Hutabarat, 2021; Hardiyanti et al., 2023; Saputra et al., 2023; Muhibbun & Priyadarshani, 2024; Hariati & Purwarno, 2025; Nugraha et al., 2025) by showing how scripted diplomatic translation yields tighter semantic cohesion and distinct affective framing.",
        "On the affective dimension, although valence did not follow a single uniform narrative arc as in fiction (Reagan et al., 2016) because state speeches maintain measured institutional tone around the midpoint of Russell's (1980) circumplex space, WordNet lemmatisation proved decisive. Raising lexicon coverage from 31.8% to 49.1% eliminated inflectional noise and revealed that topic shifts (lower local coherence) are reliably accompanied by larger sentence-to-sentence arousal shifts even in strict length-controlled models.",
        "Practically, this study demonstrates that psycholinguistic and translation researchers can combine published human affective norms with open government archives to build objective, reproducible workflows without recruiting new human participants. The variance estimates obtained here provide an empirical foundation for power calculations in full-corpus studies spanning the more than 2,100 transcripts archived by Setkab RI.",
        "Several limitations bound the interpretation of these results. First, the sample remains small (N = 10 speeches across two months) and purposively selected as a pilot corpus, precluding generalisation across administrations. Second, forum context is partially confounded with text length and scripted versus semi-spontaneous delivery. Third, the corpus consists of official English translations involving speechwriters and state translators rather than spontaneous Indonesian speech. Fourth, general English norms (Warriner et al., 2013) still miss domain-specific political terms. Future work should pursue stratified or full-corpus sampling upon securing archive permissions, compare results against NRC VAD Lexicon v2 and alternative embeddings such as bge-large, and conduct parallel Indonesian-English comparisons against Setkab's original Indonesian transcripts."
    ]
    for para in disc_paras:
        add_body(doc, para, size=12)

    # 5. Conclusion
    add_heading(doc, "Conclusion", size=12, space_before=12)
    concl_paras = [
        "This exploratory case study demonstrates that a computational psycholinguistic approach combining transformer-based sentence embeddings with lemmatised lexical affect norms validly captures discourse coherence and emotional dynamics in official English transcripts of Indonesian presidential speeches above a shuffled-sentence baseline. Across the ten analysed speeches, local coherence remained stable from opening to closing, whereas global coherence declined toward the end, particularly in longer, semi-spontaneous domestic addresses. Furthermore, international speeches consistently exhibited higher local coherence, global coherence, valence, and arousal than domestic speeches, and topic shifts between adjacent sentences reliably co-occurred with larger arousal shifts once lemmatisation raised lexicon coverage to 49.1%.",
        "Theoretically and methodologically, these findings enrich Indonesian political discourse and translation scholarship, which has long been dominated by qualitative close reading, by introducing reproducible quantitative indicators of situation-model processing ease and affective modulation. The open workflow presented here confirms that discourse psycholinguistics can be conducted objectively, ethically, and transparently without recruiting new human participants by pairing established psycholinguistic norms with public government archives.",
        "While the present corpus is limited to ten speeches from October to November 2026 and cannot fully disentangle forum context from delivery mode or translator mediation, the resulting variance estimates establish a solid empirical basis for larger investigations. Subsequent research should draw stratified samples from the full Setkab RI archive, benchmark robustness using NRC VAD Lexicon v2 and multilingual embeddings, and perform parallel comparisons between original Indonesian speeches and their official English translations."
    ]
    for para in concl_paras:
        add_body(doc, para, size=12)

    # Disclosure Statements
    add_heading(doc, "Disclosure Statements", size=12, space_before=12)
    disclosures = [
        ("Author Contributions", "All authors contributed substantially to the conception and design of the study, data collection and preprocessing, computational and statistical analysis, interpretation of the results, and preparation and approval of the final manuscript."),
        ("Funding Statement", "The authors declare that this research received no specific grant or financial support from any funding agency in the public, commercial, or not-for-profit sectors."),
        ("Conflict of Interest", "The authors declare that they have no financial, professional, or personal conflicts of interest that could have influenced the research, interpretation of the results, or preparation of this manuscript."),
        ("Acknowledgements", "The authors acknowledge the Cabinet Secretariat of the Republic of Indonesia for maintaining open public access to official presidential speech transcripts."),
        ("Artificial Intelligence (AI) Use Statement", "Generative artificial intelligence tools were used to assist with Python script development, statistical workflow verification, and English language editing of the manuscript draft. All data verification, methodological decisions, scientific interpretations, and citation checks remain the sole responsibility of the authors."),
        ("Data Availability Statement", "All speech transcripts were obtained from publicly available pages of the Cabinet Secretariat of the Republic of Indonesia (setkab.go.id/en/category/speech-transcript/). Preprocessing scripts, feature-extraction code, and statistical analysis scripts are available via the authors' repository [insert OSF/GitHub URL upon upload]; raw transcripts are not redistributed in accordance with source terms."),
        ("Ethics Statement", "Ethical approval was not required for this study because it exclusively analysed publicly available official government transcripts without recruiting human participants or collecting personal data.")
    ]
    for sub, body in disclosures:
        p_sub = doc.add_paragraph()
        p_sub.paragraph_format.space_before = Pt(6)
        p_sub.paragraph_format.space_after = Pt(2)
        p_sub.paragraph_format.keep_with_next = True
        set_font(p_sub.add_run(sub), size=12, bold=True, italic=True)
        add_body(doc, body, size=12, space_after=4)

    # References
    add_heading(doc, "References", size=12, space_before=12)
    refs = [
        "Antono, M. N., & Halimah, E. N. (2025). Peran interaksi memori, pikiran, dan bahasa dalam proses retrieval kata pada mahasiswa penghafal Al-Qur'an. *GHÂNCARAN: Jurnal Pendidikan Bahasa dan Sastra Indonesia*, Special Edition: Lalonget VI, 988-995. https://doi.org/10.19105/ghancaran.vi.21671",
        "Bedi, G., Carrillo, F., Cecchi, G. A., Slezak, D. F., Sigman, M., Mota, N. B., Ribeiro, S., Javitt, D. C., Copelli, M., & Corcoran, C. M. (2015). Automated analysis of free speech predicts psychosis onset in high-risk youths. *npj Schizophrenia*, *1*, 15030. https://doi.org/10.1038/npjschz.2015.30",
        "Foltz, P. W., Kintsch, W., & Landauer, T. K. (1998). The measurement of textual coherence with latent semantic analysis. *Discourse Processes*, *25*(2-3), 285-307. https://doi.org/10.1080/01638539809545029",
        "Graesser, A. C., McNamara, D. S., Louwerse, M. M., & Cai, Z. (2004). Coh-Metrix: Analysis of text on cohesion and language. *Behavior Research Methods, Instruments, & Computers*, *36*(2), 193-202. https://doi.org/10.3758/BF03195564",
        "Guswita, K. A., & Suhardi, S. (2020). Transitivity analysis of Jokowi and Prabowo campaign speech in Indonesian presidential election 2019. *Indonesian Journal of EFL and Linguistics*, *5*(1), 143-159. https://doi.org/10.21462/ijefl.v5i1.234",
        "Hardiyanti, S., Setiawan, I., Nurmiwati, & Oktaviani, F. S. (2023). Transitivity of President Jokowi's speech text at the G20 event: Systemic functional linguistics study. *Indonesian Journal of EFL and Linguistics*, *8*(1), 151-168. https://doi.org/10.21462/ijefl.v8i1.593",
        "Hariati, P., & Purwarno. (2025). Ideological rhetoric: A critical discourse analysis of Prabowo's first inauguration speech. *JOALL (Journal of Applied Linguistics and Literature)*, *10*(1), 136-156. https://doi.org/10.33369/joall.v10i1.37663",
        "Hutabarat, A. N. V. (2021). Style translation in President Jokowi's speech text from Indonesian to Mandarin. *Jurnal Penerjemahan*, *8*(1). https://doi.org/10.64571/ojp.v8i1.69",
        "Kintsch, W. (1988). The role of knowledge in discourse comprehension: A construction-integration model. *Psychological Review*, *95*(2), 163-182. https://doi.org/10.1037/0033-295X.95.2.163",
        "Kintsch, W. (1998). *Comprehension: A paradigm for cognition*. Cambridge University Press.",
        "Mohammad, S. M. (2018). Obtaining reliable human ratings of valence, arousal, and dominance for 20,000 English words. *Proceedings of the 56th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*, 174-184. https://doi.org/10.18653/v1/P18-1017",
        "Muhibbun, A., & Priyadarshani, H. E. N. (2024). Analysis of Prabowo Subianto's first speech as Indonesia's president-elect (2024): Critical discourse analysis. *Lingua: Journal of Linguistics and Language*, *2*(2), 74-87. https://doi.org/10.61978/lingua.v2i2.454",
        "Nahatame, S. (2022). Causal and semantic relations in L2 text processing: An eye-tracking study. *Reading in a Foreign Language*, *34*(1), 91-115. https://doi.org/10.64152/10125/67414",
        "Nugraha, M., Sudar, S., Vezner, I. A., & Caomuzilige, C. (2025). Rhetorical strategies in President Prabowo's speech at the 11th D-8 Summit. *Scripta: English Department Journal*, *12*(2), 296-304. https://doi.org/10.37729/scripta.v12i2.6165",
        "Pamungkas, M. E. (2020). Translation methods in political speeches: A case study of English translation of President Joko Widodo's inaugural address. *Paradigma: Jurnal Kajian Budaya*, *10*(2). https://doi.org/10.17510/paradigma.v10i2.289",
        "Reagan, A. J., Mitchell, L., Kiley, D., Danforth, C. M., & Dodds, P. S. (2016). The emotional arcs of stories are dominated by six basic shapes. *EPJ Data Science*, *5*, 31. https://doi.org/10.1140/epjds/s13688-016-0093-1",
        "Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using Siamese BERT-networks. *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP)*, 3982-3992. https://doi.org/10.18653/v1/D19-1410",
        "Russell, J. A. (1980). A circumplex model of affect. *Journal of Personality and Social Psychology*, *39*(6), 1161-1178. https://doi.org/10.1037/h0077714",
        "Saddhono, K. (2012). The discourse of Friday sermon in Surakarta: A socio-pragmatic study. *Wacana, Journal of the Humanities of Indonesia*, *14*(1), 145-153. https://doi.org/10.17510/wjhi.v14i1.53",
        "Saddhono, K., & Hartanto, W. (2021). A dialect geography in Yogyakarta-Surakarta isolect in Wedi District: An examination of permutation and phonological dialectometry as an endeavor to preserve Javanese language in Indonesia. *Heliyon*, e07660. https://doi.org/10.1016/j.heliyon.2021.e07660",
        "Saddhono, K., & Rakhmawati, A. (2018). The discourse of Friday sermon in Indonesia: A socio-cultural aspects and language function studies. *Jurnal Komunikasi Islam*, *8*(2), 217-238. https://doi.org/10.15642/jki.2018.8.2.217-238",
        "Saputra, A. D., Debi, F., & Saddhono, K. (2023). Discourse on artistic evidence and the five canons of rhetoric in the 2022 National Education Day speech. *Journal of Pragmatics and Discourse Research*, *3*(2), 137-149. https://doi.org/10.51817/jpdr.v3i2.327",
        "Setyawan, B. W., Hidayah, S. N., & Saddhono, K. (2023). Tindak tutur komisif dalam pementasan ketoprak lakon Rembulan Wungu: Analisis sosiopragmatik. *SPHOTA: Jurnal Linguistik dan Sastra*, *15*(2), 66-80. https://doi.org/10.36733/sphota.v15i2.6903",
        "Song, K., Tan, X., Qin, T., Lu, J., & Liu, T.-Y. (2020). MPNet: Masked and permuted pre-training for language understanding. *Advances in Neural Information Processing Systems*, *33*, 16857-16867.",
        "Warriner, A. B., Kuperman, V., & Brysbaert, M. (2013). Norms of valence, arousal, and dominance for 13,915 English lemmas. *Behavior Research Methods*, *45*(4), 1191-1207. https://doi.org/10.3758/s13428-012-0314-x",
        "Zwaan, R. A., & Radvansky, G. A. (1998). Situation models in language comprehension and memory. *Psychological Bulletin*, *123*(2), 162-185. https://doi.org/10.1037/0033-2909.123.2.162"
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        add_rich_runs(p, ref, size=12)

    doc.save(OUT)
    print("Saved:", OUT)

if __name__ == "__main__":
    main()
