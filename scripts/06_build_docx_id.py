"""Konversi naskah Bahasa Indonesia ke format .docx rapi (justified, Palatino Linotype) sesuai template."""
import importlib.util, pathlib, re
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("b05", ROOT / "scripts" / "05_build_docx.py")
b05 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b05)

OUT = ROOT / "manuscript-hieroglyph-id.docx"
FIG = ROOT / "results" / "lintasan.png"
MD = (ROOT / "manuskrip-imrad-draf1.md").read_text(encoding="utf-8")

def clean_md(s):
    s = s.replace("`", "")
    s = re.sub(r"\$([^$]+)\$", r"\1", s)
    s = s.replace("\\text{perm}", "perm").replace("\\text{kalimat}", "kalimat")
    s = s.replace("\\text{kata}", "kata").replace("\\text{lokal}", "lokal").replace("\\text{global}", "global")
    s = s.replace("\\log ", "log ").replace("\\log", "log ").replace("\\Delta ", "delta ")
    s = s.replace("\\hat{\\mathbf{c}}", "c_hat").replace("\\mathbf{e}", "e")
    s = s.replace("\\|\mathbf{e}_i\\| = 1", "||e_i|| = 1").replace("\\cdot", ".")
    s = s.replace("\\ge", ">=").replace("\\in", "dalam").replace("\\binom{8}{3}", "C(8,3)")
    s = s.replace("_{", "_").replace("}", "").replace("{", "")
    return s

def main():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.0); sec.right_margin = Cm(2.0)
    doc.styles["Normal"].font.name = b05.FONT
    doc.styles["Normal"].font.size = Pt(12)

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(6)
    b05.set_font(p_title.add_run(
        "Koherensi Semantik dan Lintasan Afek dalam Pidato Presiden Indonesia: "
        "Studi Percontohan Psikolinguistik Komputasional atas Transkrip Resmi Berbahasa Inggris"
    ), size=18, bold=True)

    p_auth = doc.add_paragraph(); p_auth.paragraph_format.space_after = Pt(2)
    b05.add_rich_runs(p_auth, "**Mixghan Norman Antono¹*, Wevi Lutfitasari¹, Masykur Izzy Baiquni²**", size=11)

    p_aff = doc.add_paragraph(); p_aff.paragraph_format.space_after = Pt(8)
    b05.add_rich_runs(
        p_aff,
        "¹ Universitas Trunojoyo Madura, Jl. Raya Telang, Kamal, Bangkalan, Jawa Timur 69162, Indonesia\n"
        "² Doktor Pendidikan Bahasa Indonesia, Universitas Negeri Yogyakarta, Jl. Colombo No. 1, Karangmalang, Yogyakarta 55281, Indonesia\n"
        "*Korespondensi: mixghan.norman@trunojoyo.ac.id",
        size=8
    )

    meta_tbl = doc.add_table(rows=1, cols=2)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = meta_tbl.rows[0].cells
    c0.width = Cm(5.5); c1.width = Cm(11.5)
    meta_tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="888888"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="888888"/>'
        '<w:insideV w:val="single" w:sz="6" w:space="0" w:color="888888"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideH w:val="none"/>'
        '</w:tblBorders>'
    ))
    p_left = c0.paragraphs[0]; p_left.paragraph_format.space_after = Pt(2)
    b05.add_rich_runs(p_left,
        "DOI: https://doi.org/10.xxxxx/xxxxx\n*Korespondensi: Mixghan Norman Antono\nEmail: mixghan.norman@trunojoyo.ac.id\n"
        "Diterima: [tanggal]\nDisetujui: [tanggal]\nTerbit: [tanggal]\n\n"
        "Hak Cipta: © 2026 oleh penulis. Artikel akses terbuka di bawah lisensi Creative Commons Attribution (CC BY) "
        "(http://creativecommons.org/licenses/by/4.0/).", size=8)

    p_abs = c1.paragraphs[0]; p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs.paragraph_format.space_after = Pt(4); p_abs.paragraph_format.line_spacing = 1.1
    b05.add_rich_runs(p_abs,
        "**Abstrak:** Pidato politik menjadi jendela alamiah untuk melihat bagaimana pemimpin menata makna dan "
        "memodulasi emosi bagi beragam audiens. Studi percontohan eksploratori ini menelaah bagaimana koherensi "
        "semantik serta valence, arousal, dan dominance bergerak di sepanjang pidato Presiden RI, dan apakah "
        "polanya berbeda antara konteks internasional dan domestik. Sepuluh transkrip resmi berbahasa Inggris "
        "(9.926 kata; 12 Oktober-29 November 2026) yang dipublikasikan Sekretariat Kabinet RI dibersihkan dari sapaan "
        "protokoler sehingga menghasilkan 604 kalimat analisis. Koherensi lokal (kesamaan kosinus antarkalimat "
        "berdekatan menggunakan all-mpnet-base-v2), koherensi global (kesamaan terhadap centroid pidato), dan "
        "norma afek leksikal hasil lemmatization (Warriner et al., 2013) dihitung dan dianalisis menggunakan model "
        "campuran linear serta uji permutasi tingkat pidato. Koherensi lokal asli melampaui baseline kalimat acak "
        "secara signifikan (t(9) = 6,38, p < .001). Pidato internasional menunjukkan koherensi lokal (+0,100, "
        "p_perm = .024), koherensi global (+0,154, p_perm = .005), valence (+0,171, p_perm = .010), dan arousal "
        "(+0,121, p_perm = .005) lebih tinggi dibanding pidato domestik, sedangkan koherensi global menurun menuju "
        "akhir pidato (b = -0,051, 95% CI [-0,082, -0,021]). Cakupan kamus afek rata-rata 49,1%, dan penurunan "
        "koherensi lokal secara konsisten memprediksi perubahan arousal yang lebih besar bahkan setelah panjang "
        "kalimat serta cakupan kamus dikendalikan (b = -0,258, 95% CI [-0,388, -0,128]). Studi ini menunjukkan alur "
        "kerja komputasional yang transparan dan dapat direplikasi untuk kajian wacana politik dan terjemahan resmi.", size=9)

    p_kw = c1.add_paragraph(); p_kw.paragraph_format.space_before = Pt(2)
    b05.add_rich_runs(p_kw, "**Kata Kunci:** psikolinguistik komputasional; koherensi wacana; sentence embeddings; norma afek; pidato presiden Indonesia", size=9)

    # Parse body sections from manuskrip-imrad-draf1.md starting at ## 1. Introduction
    body_md = MD[MD.index("## 1. Introduction"):]
    heading_map = {
        "## 1. Introduction": "Pendahuluan",
        "## 2. Methodology": "Metode Penelitian",
        "## 3. Result and Discussion": "Hasil dan Pembahasan",
        "## 4. Discussion": "Pembahasan",
        "## 5. Conclusion": "Simpulan",
        "## Disclosure Statements": "Pernyataan Keterbukaan",
        "## References": "Daftar Pustaka",
    }

    lines = body_md.splitlines()
    i = 0
    in_refs = False
    while i < len(lines):
        line = lines[i].strip()
        if not line or line == "---":
            i += 1; continue
        if line in heading_map:
            in_refs = (line == "## References")
            b05.add_heading(doc, heading_map[line], size=12, space_before=12)
            i += 1; continue
        if line.startswith("### "):
            sub = line[4:].strip()
            p_sub = doc.add_paragraph()
            p_sub.paragraph_format.space_before = Pt(8); p_sub.paragraph_format.space_after = Pt(2)
            p_sub.paragraph_format.keep_with_next = True
            b05.set_font(p_sub.add_run(sub), size=12, bold=True, italic=True)
            i += 1; continue
        if line.startswith("**Table ") and i + 2 < len(lines) and lines[i + 2].strip().startswith("|"):
            cap = line.replace("**Table ", "**Tabel ")
            i += 2
            headers = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            i += 2 # skip separator
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([clean_md(c.strip()) for c in lines[i].strip().strip("|").split("|")])
                i += 1
            b05.add_table_data(doc, cap, headers, rows)
            continue
        if line.startswith("!["):
            m_img = re.search(r"\(([^)]+)\)", line)
            img_p = (ROOT / m_img.group(1)) if m_img else FIG
            if img_p.exists():
                p_img = doc.add_paragraph(); p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(6); p_img.paragraph_format.space_after = Pt(4)
                p_img.paragraph_format.keep_with_next = True
                p_img.add_run().add_picture(str(img_p), width=Cm(16.5))
            i += 1; continue
        if line.startswith("**Figure 1.**") or line.startswith("**Figure 2.**"):
            p_cap = doc.add_paragraph(); p_cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p_cap.paragraph_format.space_after = Pt(8)
            cap_id = line.replace("**Figure 1.**", "**Gambar 1.**").replace("**Figure 2.**", "**Gambar 2.**")
            b05.add_rich_runs(p_cap, clean_md(cap_id), size=10)
            i += 1; continue
        if in_refs:
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(1.27); p.paragraph_format.first_line_indent = Cm(-1.27)
            p.paragraph_format.space_after = Pt(6); p.paragraph_format.line_spacing = 1.15
            b05.add_rich_runs(p, clean_md(line), size=12)
            i += 1; continue
        b05.add_body(doc, clean_md(line), size=12)
        i += 1

    doc.save(OUT)
    print("Saved:", OUT)

if __name__ == "__main__":
    main()
