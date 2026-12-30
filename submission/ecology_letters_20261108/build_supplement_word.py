"""Build the integrated Ecology Letters supplement, including its seven original figures."""

from pathlib import Path
import re
import os
import subprocess
import tempfile
from urllib.parse import quote, unquote, urlsplit

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


# The source-data and figure links identify the exact repository version reviewed.
ROOT = Path(__file__).resolve().parents[2]
SOURCE_REF = os.environ.get("FROGCS_SOURCE_REF") or subprocess.check_output(
    ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
).strip()
if not re.fullmatch(r"[a-f0-9]{40}", SOURCE_REF):
    raise ValueError("Use an exact manuscript source commit SHA")
ARCHIVE_URL = f"https://github.com/zuizui0223/frogcs/blob/{SOURCE_REF}/"
MARKDOWN_LINK = re.compile(r"(!?\[[^\]\n]*?\])\(([^()\s]+)\)")
ARTICLE_TITLE = (
    "Relative developmental timing can reverse the demographic effects of habitat-mediated predation"
)


def _prepare_markdown(source: Path, repo: Path) -> str:
    text = source.read_text(encoding="utf-8")
    # This Word file can be opened independently of the adjacent manuscript.
    text = text.replace(
        "Accompanies the [main text](MAIN_TEXT_CD_ECOLOGY_LETTERS_2026-11-09.md).",
        f"*{ARTICLE_TITLE}*",
    )
    text = text.replace(r"\`", "`")
    # Literal magnitude bars in this column label are not table separators.
    text = text.replace("Max-|Z| familywise p |", r"Max-\|Z\| familywise p |")

    def resolve_link(match: re.Match) -> str:
        label, target = match.groups()
        parts = urlsplit(target)
        if parts.scheme or target.startswith("#"):
            return match.group()
        # The source can be an edited copy located outside the checkout.
        path = (repo / "editorial" / unquote(parts.path)).resolve()
        if not path.is_relative_to(repo) or not path.exists():
            raise ValueError(f"Unresolved supplement link {target!r} in {source}")
        if label.startswith("!"):
            return f"{label}({path}){{width=6.30in}}"
        archived = ARCHIVE_URL + quote(path.relative_to(repo).as_posix(), safe="/")
        if parts.fragment:
            archived += "#" + parts.fragment
        return f"{label}({archived})"

    return MARKDOWN_LINK.sub(resolve_link, text)


def _style_text(doc) -> None:
    sizes = {
        "Normal": 10.6, "First Paragraph": 10.6, "Body Text": 10.6, "Caption": 10.6,
        "Heading 1": 20, "Heading 2": 14, "Heading 3": 12, "Verbatim Char": 9.3,
    }
    for name, size in sizes.items():
        # Pandoc names some styles differently from their OOXML identifiers.
        style = next(style for style in doc.styles if style.style_id == name.replace(" ", ""))
        heading = name.startswith("Heading")
        face = "Liberation Sans" if heading else "Liberation Serif"
        if name == "Verbatim Char":
            face = "Liberation Mono"
        style.font.name = face
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string("182B31")
        fonts = style.element.get_or_add_rPr().rFonts
        for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fonts.attrib.pop(qn(f"w:{attr}"), None)
        for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
            fonts.set(qn(f"w:{attr}"), face)

        if name != "Verbatim Char":
            spacing = style.paragraph_format
            spacing.space_after = Pt(5)
            spacing.space_before = Pt(8 if heading else 0)
            spacing.line_spacing = 1.15
            spacing.widow_control = True
            if heading:
                spacing.keep_with_next = True
                style.font.bold = True


def _style_tables(doc) -> None:
    for table in doc.tables:
        lengths = [[len(cell.text) for cell in row.cells] for row in table.rows]
        # Wide comparison columns need space for prose; numeric columns can be narrow.
        weights = []
        for column in zip(*lengths):
            length = 0.4 * max(column) + 0.3 * sum(column) / len(column) + 0.3 * column[0]
            weights.append(max(15, min(125, length)) ** 0.66)
        widths = [Inches(6.62 * weight / sum(weights)) for weight in weights]
        table.autofit = False
        for column, width in zip(table.columns, widths):
            column.width = width

        font_size = Pt(8.5 if len(widths) >= 5 else 9)
        for index, row in enumerate(table.rows):
            properties = row._tr.get_or_add_trPr()
            properties.append(OxmlElement("w:cantSplit"))
            if index == 0:
                properties.append(OxmlElement("w:tblHeader"))
            for cell, width in zip(row.cells, widths):
                cell.width = width
                if index == 0:
                    shade = OxmlElement("w:shd")
                    shade.set(qn("w:fill"), "EAF0F1")
                    cell._tc.get_or_add_tcPr().append(shade)
                for paragraph in cell.paragraphs:
                    spacing = paragraph.paragraph_format
                    spacing.space_before = Pt(2)
                    spacing.space_after = Pt(2)
                    spacing.line_spacing = 1.02
                    for run in paragraph.runs:
                        run.font.size = font_size


def build_supplement_word(source: Path, repo: Path, output: Path) -> None:
    """Render the supplement from Markdown, resolving original assets in the checkout."""
    markdown = _prepare_markdown(source, repo.resolve())
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        manuscript = Path(temporary) / "supplement.md"
        manuscript.write_text(markdown, encoding="utf-8")
        intermediate = Path(temporary) / "supplement.docx"
        subprocess.run(
            [
                "pandoc", str(manuscript), "-f",
                "markdown+tex_math_single_backslash+tex_math_dollars-implicit_figures",
                "-t", "docx", "-o", str(intermediate),
            ],
            check=True,
        )
        doc = Document(intermediate)

    if len(doc.inline_shapes) != markdown.count("{width=6.30in}"):
        raise ValueError("Pandoc did not embed every figure referenced in the supplement")
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.27), Inches(11.69)
    section.left_margin = section.right_margin = Inches(0.81)
    section.top_margin = section.bottom_margin = Inches(0.76)
    section.footer_distance = Inches(0.34)
    _style_text(doc)
    for paragraph in doc.paragraphs:
        if paragraph._p.xpath(".//w:drawing"):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.keep_with_next = True
        following = paragraph._p.getnext()
        if paragraph.text.strip().startswith("Table S") and following is not None and following.tag == qn("w:tbl"):
            paragraph.paragraph_format.keep_with_next = True
        if paragraph.text.startswith("Supplementary Figure") and len(paragraph.text) > 40:
            paragraph.paragraph_format.keep_together = True
    _style_tables(doc)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.add_run("Supporting Information     ").font.size = Pt(9)
    page_number = OxmlElement("w:fldSimple")
    page_number.set(qn("w:instr"), "PAGE")
    footer._p.append(page_number)
    doc.core_properties.title = "Supporting Information — " + ARTICLE_TITLE
    doc.core_properties.author = ""
    doc.save(output)
