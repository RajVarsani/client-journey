#!/usr/bin/env python3
"""Render a markdown file to .docx using only the standard library.

A .docx is a zip of XML parts, so no third-party package is needed. This keeps
the skill installable anywhere Python 3.8+ runs, with no pip step to fail.

Supported markdown subset, chosen to match what document-extraction pipelines
actually read back out (python-docx, pdfplumber and friends):

    # / ## / ###      headings
    plain lines       paragraphs
    - item            bullets (rendered with a leading bullet glyph)
    **bold**          inline bold, works mid-line
    | a | b |         pipe tables, first row treated as the header
    ---               ignored

Usage:
    python3 write_docx.py notes.md                 -> notes.docx
    python3 write_docx.py notes.md out/notes.docx
    python3 write_docx.py --selftest               -> verifies output parses
"""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>"""

ROOT_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

DOC_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""


def _heading_style(style_id: str, name: str, level: int, half_points: int) -> str:
    return (
        f'<w:style w:type="paragraph" w:styleId="{style_id}">'
        f'<w:name w:val="{name}"/><w:basedOn w:val="Normal"/>'
        f'<w:pPr><w:keepNext/><w:outlineLvl w:val="{level}"/>'
        f'<w:spacing w:before="240" w:after="120"/></w:pPr>'
        f'<w:rPr><w:b/><w:sz w:val="{half_points}"/></w:rPr>'
        f"</w:style>"
    )


STYLES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    f'<w:styles xmlns:w="{W}">'
    '<w:docDefaults><w:rPrDefault><w:rPr>'
    '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/>'
    "</w:rPr></w:rPrDefault></w:docDefaults>"
    '<w:style w:type="paragraph" w:styleId="Normal" w:default="1">'
    '<w:name w:val="Normal"/><w:pPr><w:spacing w:after="120"/></w:pPr></w:style>'
    + _heading_style("Heading1", "heading 1", 0, 36)
    + _heading_style("Heading2", "heading 2", 1, 28)
    + _heading_style("Heading3", "heading 3", 2, 24)
    + '<w:style w:type="paragraph" w:styleId="ListParagraph">'
    '<w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/>'
    '<w:pPr><w:ind w:left="454"/><w:spacing w:after="60"/></w:pPr></w:style>'
    '<w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/>'
    "<w:tblPr><w:tblBorders>"
    + "".join(
        f'<w:{edge} w:val="single" w:sz="4" w:space="0" w:color="999999"/>'
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV")
    )
    + "</w:tblBorders></w:tblPr></w:style>"
    "</w:styles>"
)

_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_TABLE_ROW = re.compile(r"^\s*\|(.+)\|\s*$")
_SEPARATOR_ROW = re.compile(r"^[\s|:-]+$")


def esc(text: str) -> str:
    """XML-escape and drop characters Word rejects outright."""
    text = _CONTROL_CHARS.sub("", text)
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def runs(text: str) -> str:
    """Split a line into runs, honouring **bold** spans."""
    out = []
    cursor = 0
    for match in _BOLD.finditer(text):
        if match.start() > cursor:
            out.append(_run(text[cursor : match.start()]))
        out.append(_run(match.group(1), bold=True))
        cursor = match.end()
    if cursor < len(text):
        out.append(_run(text[cursor:]))
    return "".join(out) or _run("")


def _run(text: str, bold: bool = False) -> str:
    if not text:
        return ""
    props = "<w:rPr><w:b/></w:rPr>" if bold else ""
    return f'<w:r>{props}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


def paragraph(text: str, style: str | None = None) -> str:
    props = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return f"<w:p>{props}{runs(text)}</w:p>"


def _cells(row: str) -> list[str]:
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def table(rows: list[list[str]]) -> str:
    width = max(len(row) for row in rows)
    grid = "".join('<w:gridCol w:w="2400"/>' for _ in range(width))
    body = []
    for index, row in enumerate(rows):
        padded = row + [""] * (width - len(row))
        cells = []
        for cell in padded:
            text = f"**{cell}**" if index == 0 and cell else cell
            cells.append(
                '<w:tc><w:tcPr><w:tcW w:w="2400" w:type="dxa"/></w:tcPr>'
                f"{paragraph(text)}</w:tc>"
            )
        body.append(f"<w:tr>{''.join(cells)}</w:tr>")
    return (
        '<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/>'
        '<w:tblW w:w="0" w:type="auto"/></w:tblPr>'
        f"<w:tblGrid>{grid}</w:tblGrid>{''.join(body)}</w:tbl>"
    )


def markdown_to_body(markdown: str) -> str:
    parts: list[str] = []
    pending_table: list[list[str]] = []

    def flush_table() -> None:
        if pending_table:
            parts.append(table(list(pending_table)))
            pending_table.clear()

    for raw in markdown.splitlines():
        line = raw.rstrip()

        row = _TABLE_ROW.match(line)
        if row:
            if not _SEPARATOR_ROW.match(row.group(1)):
                pending_table.append(_cells(line))
            continue
        flush_table()

        if not line.strip():
            continue
        if line.startswith("### "):
            parts.append(paragraph(line[4:], "Heading3"))
        elif line.startswith("## "):
            parts.append(paragraph(line[3:], "Heading2"))
        elif line.startswith("# "):
            parts.append(paragraph(line[2:], "Heading1"))
        elif line.lstrip().startswith(("- ", "* ")):
            parts.append(paragraph("• " + line.lstrip()[2:], "ListParagraph"))
        elif set(line.strip()) <= {"-", "_", "*"} and len(line.strip()) >= 3:
            continue
        else:
            parts.append(paragraph(line))

    flush_table()
    return "".join(parts)


def build_document(markdown: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{W}"><w:body>{markdown_to_body(markdown)}'
        '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/>'
        "</w:sectPr></w:body></w:document>"
    )


def write_docx(markdown: str, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    document = build_document(markdown)
    # Parse before writing. A malformed part produces a file Word opens as
    # corrupt and extraction silently reads as empty, which is worse than failing.
    ElementTree.fromstring(document)
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", CONTENT_TYPES)
        archive.writestr("_rels/.rels", ROOT_RELS)
        archive.writestr("word/_rels/document.xml.rels", DOC_RELS)
        archive.writestr("word/styles.xml", STYLES)
        archive.writestr("word/document.xml", document)
    return destination


def read_back(path: Path) -> str:
    """Extract visible text without third-party packages, for verification."""
    with zipfile.ZipFile(path) as archive:
        root = ElementTree.fromstring(archive.read("word/document.xml"))
    return "\n".join(
        "".join(node.text or "" for node in para.iter(f"{{{W}}}t"))
        for para in root.iter(f"{{{W}}}p")
    )


SELFTEST_MARKDOWN = """# Annual Review Meeting

**Date:** 14 March 2026
**Attendees:** Priya Raman (adviser), Tom Whitfield, Sarah Whitfield

## Discussion

Tom confirmed his salary rose to £92,000 following the promotion in
November. Sarah has returned to work four days a week.

- Pension contributions increased to 8%
- Emergency fund now £24,000

## Facts updated

| Fact | Previous | Now |
|---|---|---|
| Tom gross salary | £78,000 | £92,000 |
| Cash savings | £18,500 | £24,000 |
"""


def selftest() -> int:
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        path = write_docx(SELFTEST_MARKDOWN, Path(tmp) / "selftest.docx")
        text = read_back(path)
        checks = {
            "heading kept": "Annual Review Meeting" in text,
            "bold label kept": "Date:" in text,
            "pound sign kept": "£92,000" in text,
            "bullet kept": "Pension contributions increased to 8%" in text,
            "table cell kept": "Tom gross salary" in text,
            "separator row dropped": "---" not in text,
            "zip is valid": zipfile.ZipFile(path).testzip() is None,
        }
    for label, passed in checks.items():
        print(f"  {'ok  ' if passed else 'FAIL'}  {label}")
    failed = [label for label, passed in checks.items() if not passed]
    print("selftest failed" if failed else "selftest passed")
    return 1 if failed else 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] in {"-h", "--help"}:
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        return selftest()

    source = Path(argv[0]).expanduser()
    if not source.is_file():
        print(f"error: no such file: {source}", file=sys.stderr)
        return 1
    destination = (
        Path(argv[1]).expanduser() if len(argv) > 1 else source.with_suffix(".docx")
    )
    write_docx(source.read_text(encoding="utf-8"), destination)
    print(destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
