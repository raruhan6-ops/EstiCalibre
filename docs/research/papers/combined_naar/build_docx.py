"""Build the NAAR submission .docx from the journal template and paper_combined_numbered.md.

Keeps the template's front-matter block, headers, footers and styles, fills in the
front matter, and replaces the template body with the paper.

Usage: python build_docx.py <template.docx> <out.docx>
"""
import re
import shutil
import struct
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
MD = (HERE / "paper_combined_numbered.md").read_text(encoding="utf-8")
TEXT_WIDTH = 11906 - 2 * 680  # A4 width minus template margins, in twips
SZ = 20  # 10 pt body text, as the template asks

# ---------------------------------------------------------------- front matter
meta = dict(re.findall(r"^(\w+): \"?(.*?)\"?$", MD.split("---")[1], flags=re.M))
abstract = MD.split("# Abstract", 1)[1].split("# Introduction", 1)[0].strip()
body_md = "# Introduction" + MD.split("# Introduction", 1)[1]


def t(text):
    return f'<w:t xml:space="preserve">{escape(text)}</w:t>'


def run(text, rpr=""):
    return f"<w:r><w:rPr>{rpr}</w:rPr>{t(text)}</w:r>" if text else ""


def inline(text, base_rpr=""):
    """Markdown inline (**bold**, *italic*, \\* escapes, x^y superscripts) to runs."""
    text = text.replace("\\*", "\u0000")
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part:
            continue
        rpr = base_rpr
        if part.startswith("**"):
            part, rpr = part[2:-2], base_rpr + "<w:b/><w:bCs/>"
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, rpr = part[1:-1], base_rpr + "<w:i/><w:iCs/>"
        part = part.replace("\u0000", "*")
        for k, piece in enumerate(re.split(r"\^(\d+)", part)):
            if k % 2:
                out.append(run(piece, rpr + '<w:vertAlign w:val="superscript"/>'))
            else:
                out.append(run(piece, rpr))
    return "".join(out)


def sized(extra=""):
    return f'{extra}<w:sz w:val="{SZ}"/><w:szCs w:val="{SZ}"/>'


def para(runs, jc="both", before=0, after=80, ind="", keep=False):
    ppr = f'<w:pPr>{"<w:keepNext/>" if keep else ""}<w:spacing w:before="{before}" w:after="{after}"/>{ind}<w:jc w:val="{jc}"/></w:pPr>'
    return f"<w:p>{ppr}{runs}</w:p>"


def fill_front(doc):
    def sub_para(doc, marker, new_runs):
        m = None
        for m_ in re.finditer(r"<w:p[ >](?:(?!<w:p[ >]).)*?</w:p>", doc, flags=re.S):
            if marker in m_.group(0):
                m = m_
                break
        assert m, marker
        p = m.group(0)
        ppr = re.search(r"<w:pPr>.*?</w:pPr>", p, flags=re.S)
        first = re.search(r"<w:r[ >].*?</w:r>", p, flags=re.S).group(0)
        rpr = re.search(r"<w:rPr>(.*?)</w:rPr>", first, flags=re.S)
        new = "<w:p>" + (ppr.group(0) if ppr else "") + new_runs(rpr.group(1) if rpr else "") + "</w:p>"
        return doc[: m.start()] + new + doc[m.end():]

    doc = sub_para(doc, ">Research<", lambda r: run("Original Research", r))
    doc = sub_para(doc, ">Strengthening<", lambda r: run(meta["title"], r))
    sup = lambda r: re.sub(r"<w:vertAlign[^>]*/>", "", r) + '<w:vertAlign w:val="superscript"/>'
    plain = lambda r: re.sub(r"<w:vertAlign[^>]*/>", "", r)
    doc = sub_para(doc, ">1</w:t>", lambda r: run("1", sup(r)) + run(" " + meta["affiliation1"], plain(r)))
    doc = sub_para(doc, "Massachusetts Institute of Technology", lambda r: run("2", sup(r)) + run(" " + meta["affiliation2"], plain(r)))
    doc = sub_para(doc, "Department, University, Address, City, Post Code, Country</w:t></w:r></w:p>", lambda r: "<w:r><w:br/></w:r>".join(run(x.strip(), r) for x in meta["correspondence"].split(",")))
    doc = sub_para(doc, ">First Last Name<", lambda r: run(meta["author1"], r) + run("1", sup(r)) + run(", " + meta["author2"], r) + run("2*", sup(r)))
    abs_text = re.sub(r"\s+", " ", abstract)
    doc = sub_para(doc, "A single paragraph of about", lambda r: inline(abs_text, r))
    doc = sub_para(doc, ">Keywords<", lambda r: run("Keywords", r + "<w:b/><w:bCs/>") + run(": " + meta["keywords"], r))
    doc = sub_para(doc, "Author, Author (202", lambda r: run(f"{meta['cite_authors']} (2026). {meta['title']}. North American Academic Research, 9(11), [pages]. doi: https://doi.org/[to be assigned]", r))
    # Left-align the correspondence block and the citation so Word does not stretch short lines.
    for key in (meta["correspondence"].split(",")[-1].strip(), meta["cite_authors"] + " (2026)"):
        m = [m for m in re.finditer(r"<w:p[ >](?:(?!<w:p[ >]).)*?</w:p>", doc, flags=re.S) if escape(key) in m.group(0)][0]
        doc = doc[: m.start()] + m.group(0).replace('<w:jc w:val="both"/>', '<w:jc w:val="left"/>') + doc[m.end():]
    return doc


# ---------------------------------------------------------------- body blocks
images = []


def table_xml(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    header, data = cells[0], [r for r in cells[2:]]
    ncol = len(header)
    col = [[re.sub(r"\\?\*", "", r[i]) if i < len(r) else "" for r in [header] + data] for i in range(ncol)]
    lens = [min(max(max(len(c) for c in cs), 4), 60) for cs in col]
    # Every column gets room for its longest word (8 pt text, ~85 twips a character, plus
    # cell margins) so no word breaks; the rest is shared in proportion to the remaining text.
    floors = [85 * max([len(w) for c in cs for w in (c.split() or [""])] + [len(cs[0]) if len(cs[0]) <= 12 else 0])
              + 160 for cs in col]
    if sum(floors) > TEXT_WIDTH:
        floors = [int(f * TEXT_WIDTH / sum(floors)) for f in floors]
    extra = [max(l - f / 85, 1) for l, f in zip(lens, floors)]
    widths = [int(f + (TEXT_WIDTH - sum(floors)) * e / sum(extra)) for f, e in zip(floors, extra)]
    widths[-1] = TEXT_WIDTH - sum(widths[:-1])
    border = '<w:top w:val="single" w:sz="8" w:color="000000"/><w:bottom w:val="single" w:sz="8" w:color="000000"/>'
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    numre = r"[−+\-\d.,<>% ×\[\]()/]+"
    numeric = [i > 0 and all(re.fullmatch(numre, r[i]) for r in data if i < len(r) and r[i]) for i in range(ncol)]
    out = [f'<w:tbl><w:tblPr><w:tblW w:w="{TEXT_WIDTH}" w:type="dxa"/><w:tblBorders>{border}</w:tblBorders>'
           f'<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="60" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>{grid}</w:tblGrid>']
    for k, r in enumerate([header] + data):
        r = (r + [""] * ncol)[:ncol]
        cells_xml = []
        for i, c in enumerate(r):
            rpr = '<w:sz w:val="16"/><w:szCs w:val="16"/>' + ("<w:b/><w:bCs/>" if k == 0 else "")
            right = numeric[i]
            tcb = '<w:tcBorders><w:bottom w:val="single" w:sz="4" w:color="000000"/></w:tcBorders>' if k == 0 else ""
            cells_xml.append(f'<w:tc><w:tcPr><w:tcW w:w="{widths[i]}" w:type="dxa"/>{tcb}</w:tcPr>'
                             f'<w:p><w:pPr><w:spacing w:before="20" w:after="20"/><w:jc w:val="{"right" if right else "left"}"/><w:rPr><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr></w:pPr>{inline(c, rpr)}</w:p></w:tc>')
        out.append(f'<w:tr>{"<w:trPr><w:tblHeader/></w:trPr>" if k == 0 else ""}{"".join(cells_xml)}</w:tr>')
    out.append("</w:tbl>")
    return "".join(out)


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def figure_xml(caption, path):
    n = len(images) + 1
    rid = f"rIdFig{n}"
    images.append((rid, path))
    w_px, h_px = png_size(HERE / path)
    cx = TEXT_WIDTH * 635  # twips to EMU
    cy = int(cx * h_px / w_px)
    drawing = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
               f'<wp:docPr id="{900 + n}" name="Figure {n}"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
               f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
               f'<pic:nvPicPr><pic:cNvPr id="{900 + n}" name="fig{n}.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
               f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
    label, rest = caption.split(":", 1)
    cap = (f'<w:p><w:pPr><w:pStyle w:val="Caption"/><w:spacing w:before="60" w:after="160"/><w:jc w:val="center"/></w:pPr>'
           f'{run(label + ":", "<w:b/><w:bCs/>")}{inline(rest)}</w:p>')
    return para(drawing, jc="center", before=120, after=0, keep=True) + cap


def body_xml(md):
    out = []
    blocks = re.split(r"\n\s*\n", md.split("# Back matter")[0])
    for b in blocks:
        b = b.strip()
        if not b:
            continue
        if b.startswith("# "):
            out.append(para(run(b[2:], sized("<w:b/><w:bCs/>")), jc="center", before=200, after=100, keep=True))
        elif b.startswith("### "):
            out.append(para(run(b[4:], sized("<w:b/><w:bCs/><w:i/><w:iCs/>")), jc="left", before=120, after=60, keep=True))
        elif b.startswith("## "):
            out.append(para(run(b[3:], sized("<w:b/><w:bCs/>")), jc="left", before=160, after=80, keep=True))
        elif b.startswith("|"):
            out.append(table_xml(b.splitlines()))
        elif b.startswith("!["):
            m = re.match(r"!\[(.*)\]\((.*)\)", b, flags=re.S)
            out.append(figure_xml(m.group(1).replace("\\*", "*"), m.group(2)))
        elif re.match(r"\*Table \d+\.", b):
            label, rest = b.strip("*").split(".", 1)
            out.append(f'<w:p><w:pPr><w:pStyle w:val="Caption"/><w:spacing w:before="60" w:after="160"/><w:jc w:val="center"/></w:pPr>'
                       f'{run(label + ":", "<w:b/><w:bCs/>")}{inline(rest.replace(chr(92) + "*", chr(0)).replace(chr(0), chr(92) + "*"))}</w:p>')
        elif re.match(r"\d+\. ", b):
            for line in b.splitlines():
                num, txt = line.split(" ", 1)
                out.append(para(run(num + " ", sized()) + inline(txt, sized()), after=60,
                                ind='<w:ind w:left="360" w:hanging="360"/>'))
        else:
            out.append(para(inline(re.sub(r"\s+", " ", b), sized())))
    return "".join(out)


def back_xml(md):
    back = md.split("# Back matter", 1)[1].split("# References", 1)[0]
    back, _, bios = back.partition("# About the authors")
    refs = md.split("# References", 1)[1].strip().splitlines()
    out = [para("", after=0)]
    for b in [x.strip() for x in back.split("\n\n") if x.strip()]:
        m = re.match(r"\*\*(.+?):\*\* (.*)", b, flags=re.S)
        out.append(para(run(m.group(1) + ": ", sized("<w:b/><w:bCs/>")) + inline(m.group(2), sized()), after=40))
    out.append(para(run("References", sized("<w:b/><w:bCs/>")), jc="center", before=200, after=100, keep=True))
    for r in refs:
        out.append(para(inline(r.replace("*", "\\*"), '<w:sz w:val="18"/><w:szCs w:val="18"/>'), jc="left", after=40,
                        ind='<w:ind w:left="400" w:hanging="400"/>'))
    if bios.strip():
        out.append(para(run("About the authors", sized("<w:b/><w:bCs/>")), jc="center", before=200, after=100, keep=True))
        for b in [x.strip() for x in re.split(r"\n\s*\n", bios) if x.strip()]:
            out.append(para(inline(b, sized()), after=80))
    return "".join(out)


def main(template, out_path):
    work = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(template) as z:
        for info in z.infolist():
            target = (work / info.filename).resolve()
            assert str(target).startswith(str(work.resolve())), info.filename
        z.extractall(work)
    doc_path = work / "word" / "document.xml"
    doc = doc_path.read_text(encoding="utf-8")
    start = doc.index("<w:p ", doc.rindex("</w:tbl>", 0, doc.index(">Introduction<")))
    sect = re.search(r"<w:sectPr[ >].*?</w:sectPr>\s*</w:body>", doc[start:], flags=re.S)
    head = fill_front(doc[:start])
    new = head + body_xml(body_md) + back_xml(MD) + sect.group(0) + doc[start:][sect.end():]
    doc_path.write_text(new, encoding="utf-8")
    # The template footer carries a sample page range and an empty DOI; mark both as unassigned.
    footer = work / "word" / "footer1.xml"
    fx = footer.read_text(encoding="utf-8")
    assert "<w:t>, 1-6,</w:t>" in fx and ">https://doi.org/<" in fx, "template footer changed"
    fx = fx.replace("<w:t>, 1-6,</w:t>", "<w:t>, [pages],</w:t>").replace(">https://doi.org/<", ">[to be assigned]<")
    footer.write_text(fx, encoding="utf-8")
    rels = work / "word" / "_rels" / "document.xml.rels"
    rx = rels.read_text(encoding="utf-8")
    media = work / "word" / "media"
    for rid, path in images:
        name = f"paper_{Path(path).name}"
        shutil.copy(HERE / path, media / name)
        rx = rx.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/></Relationships>')
    rels.write_text(rx, encoding="utf-8")
    # Reset template authorship metadata.
    core = work / "docProps" / "core.xml"
    cx = core.read_text(encoding="utf-8")
    cx = re.sub(r"<dc:creator>.*?</dc:creator>", f"<dc:creator>{meta['author1']}; {meta['author2']}</dc:creator>", cx)
    cx = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", f"<cp:lastModifiedBy>{meta['author1']}</cp:lastModifiedBy>", cx)
    cx = re.sub(r"<dc:title>.*?</dc:title>", f"<dc:title>{escape(meta['title'])}</dc:title>", cx)
    core.write_text(cx, encoding="utf-8")
    out_path = Path(out_path)
    if out_path.exists():
        out_path.unlink()
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(work.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(work).as_posix())
    shutil.rmtree(work)
    print("wrote", out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
