"""Build printable AxiomWorks guides from docs/guide.*.md using ReportLab 4."""

from __future__ import annotations

import argparse
import os
import re
from html import escape
from io import BytesIO
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Preformatted, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
DOCS = ROOT / "docs"
WIDTH, HEIGHT = A4
MARGIN = 46
LINE = WIDTH - 2 * MARGIN
RED, ORANGE, GOLD = "#B7291D", "#F5522C", "#FFD166"
PAPER, INK, MUTED = "#FFFAF0", "#2A1914", "#735348"
RULE, PALE = "#EAD8C4", "#FFF2DB"


def register_fonts(folder: Path) -> None:
    files = {
        "Sans": ("segoeui.ttf", "sans.ttf"),
        "Strong": ("segoeuib.ttf", "sans-bold.ttf"),
        "Han": ("msyh.ttc", "cjk.ttf"),
        "HanBold": ("msyhbd.ttc", "cjk-bold.ttf"),
        "Mono": ("consola.ttf", "mono.ttf"),
    }
    for name, options in files.items():
        path = next((folder / file for file in options if (folder / file).is_file()), None)
        if path is None:
            raise SystemExit(f"Missing {options[0]} or {options[1]} in {folder}. See --help.")
        pdfmetrics.registerFont(TTFont(name, str(path)))


def text(page, x, y, content, font, size, color=INK, *, right=False):
    page.setFont(font, size)
    page.setFillColor(HexColor(color))
    draw = page.drawRightString if right else page.drawString
    draw(x, y, content)


def fill(page, x, y, width, height, color):
    page.setFillColor(HexColor(color))
    page.rect(x, y, width, height, fill=1, stroke=0)


def polygon(page, points, color):
    path = page.beginPath()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    path.close()
    page.setFillColor(HexColor(color))
    page.drawPath(path, fill=1, stroke=0)


def cover_illustration(page):
    """Use the same four exploded layers as the source banner, in print coordinates."""
    page.saveState()
    page.translate(MARGIN, 147)
    page.scale(LINE / 522, LINE / 522)
    page.setStrokeColor(HexColor("#F3DDC8"))
    page.setLineWidth(0.55)
    for origin in range(-350, 660, 40):
        page.line(origin, -20, origin + 850, 388)
        page.line(origin, 388, origin + 378, -20)
    page.setStrokeColor(HexColor("#CD8D6D"))
    page.setDash(3, 4)
    for x, y in [(0, 198), (344, 363), (522, 171), (96, 127), (426, 126)]:
        page.line(x, y + 18, x, y - 150)
    page.setDash()
    for index, (top, edge) in enumerate(
        [("#9D231A", "#761C16"), ("#DF3C23", RED), ("#FF7747", ORANGE), (GOLD, "#FFA63B")]
    ):
        y = 39 * index
        front = [(0, y + 81), (96, y + 10), (326, y + 120), (426, y + 9), (522, y + 54)]
        polygon(page, [*front, *((x, v - 12) for x, v in reversed(front))], edge)
        polygon(page, [front[0], (344, y + 246), *reversed(front[1:])], top)
    page.setLineWidth(1.15)
    page.setStrokeColor(HexColor("#9C4228"))
    page.line(-40, 179, 344, 363)
    page.line(344, 363, 557, 133)
    page.setFillColor(HexColor(PAPER))
    for x, y in [(0, 198), (344, 363), (522, 171)]:
        page.circle(x, y, 4, stroke=1, fill=1)
    page.restoreState()


def cover(page, title, subtitle, zh):
    page.bookmarkPage("cover")
    page.addOutlineEntry(title, "cover")
    page.setTitle(title)
    page.setAuthor("AxiomWorks by FMS")
    page.setSubject(subtitle)
    fill(page, 0, 0, WIDTH, HEIGHT, PAPER)
    cover_illustration(page)
    text(page, MARGIN, 786, "AxiomWorks by FMS", "Strong", 12, RED)
    text(page, WIDTH - MARGIN, 786, VERSION, "Mono", 11, MUTED, right=True)
    fill(page, MARGIN, 765, LINE, 0.7, RULE)
    text(page, MARGIN - 3, 687, "Axiom", "Strong", 64)
    end = MARGIN - 3 + pdfmetrics.stringWidth("Axiom", "Strong", 64)
    text(page, end, 687, "Works", "Strong", 64, RED)
    text(page, MARGIN, 649, "Engineering from First Principles.", "Sans", 21, MUTED)
    text(page, MARGIN, 604, title.removeprefix("AxiomWorks "), "HanBold" if zh else "Strong", 26)
    lead = paragraph(subtitle, zh, 13, 20, MUTED)
    _, h = lead.wrap(LINE - 90, HEIGHT)
    lead.drawOn(page, MARGIN, 585 - h)
    fill(page, 0, 0, WIDTH, 93, RED)
    fill(page, WIDTH * 0.68, 83, WIDTH * 0.32, 10, ORANGE)
    fill(page, WIDTH * 0.86, 83, WIDTH * 0.14, 10, GOLD)
    text(
        page,
        MARGIN,
        40,
        "简体中文  /  本地开发版" if zh else "English  /  Local development build",
        "Han" if zh else "Sans",
        12,
        PAPER,
    )
    text(
        page,
        WIDTH - MARGIN,
        40,
        "目录  >" if zh else "Contents  >",
        "HanBold" if zh else "Strong",
        12,
        PAPER,
        right=True,
    )
    page.linkRect("", "toc", (WIDTH - 158, 20, WIDTH - 30, 67), relative=0, thickness=0)
    page.showPage()


def frame(page, zh, number, total):
    fill(page, 0, 0, WIDTH, HEIGHT, "#FFFDF8")
    fill(page, MARGIN, HEIGHT - 40, 14, 4, RED)
    fill(page, MARGIN + 14, HEIGHT - 40, 9, 4, ORANGE)
    fill(page, MARGIN + 23, HEIGHT - 40, 6, 4, GOLD)
    text(page, MARGIN + 37, HEIGHT - 42, "AxiomWorks", "Strong", 11)
    text(
        page,
        WIDTH - MARGIN,
        HEIGHT - 42,
        "用户手册" if zh else "User Guide",
        "Han" if zh else "Sans",
        10,
        MUTED,
        right=True,
    )
    fill(page, MARGIN, HEIGHT - 55, LINE, 0.75, RULE)
    fill(page, MARGIN, 52, LINE, 0.75, RULE)
    text(page, MARGIN, 32, "AxiomWorks by FMS    /    " + VERSION, "Sans", 9, MUTED)
    if number > 2:
        text(
            page,
            WIDTH - 133,
            32,
            "返回目录" if zh else "Contents",
            "HanBold" if zh else "Strong",
            9,
            RED,
            right=True,
        )
        page.linkRect("", "toc", (WIDTH - 208, 20, WIDTH - 127, 48), relative=0, thickness=0)
    text(page, WIDTH - MARGIN, 32, f"{number:02} / {total:02}", "Mono", 10, INK, right=True)


def contents(page, chapters, zh):
    heading = "目录" if zh else "Contents"
    page.bookmarkPage("toc")
    page.addOutlineEntry(heading, "toc")
    frame(page, zh, 2, len(chapters) + 2)
    font = "HanBold" if zh else "Strong"
    text(page, MARGIN, HEIGHT - 110, heading, font, 32)
    row = 615 / len(chapters)
    for index, (title, _) in enumerate(chapters, 1):
        y = HEIGHT - 140 - (index - 1) * row
        text(page, MARGIN, y - 27, f"{index:02}", "Mono", 13, RED)
        text(page, MARGIN + 38, y - 27, title, font, 13)
        text(page, WIDTH - MARGIN, y - 27, f"{index + 2:02}", "Mono", 12, MUTED, right=True)
        fill(page, MARGIN, y - row, LINE, 0.65, RULE)
        page.linkRect(
            "", f"ch{index}", (MARGIN, y - row, WIDTH - MARGIN, y), relative=0, thickness=0
        )
    page.showPage()


def paragraph(value, zh, size, leading, color=INK, *, bold=False):
    regular, strong = ("Han", "HanBold") if zh else ("Sans", "Strong")
    markup = []
    for part in re.split(r"(`[^`]+`)", value):
        if part.startswith("`"):
            markup.append(f'<nobr><font color="{RED}">{escape(part[1:-1])}</font></nobr>')
        else:
            segment = escape(part)
            if not zh:
                segment = re.sub(
                    r"[\u3000-\u9fff\uff00-\uffef]+", r'<font name="Han">\g<0></font>', segment
                )
            markup.append(segment)
    style = ParagraphStyle(
        "text",
        fontName=strong if bold else regular,
        fontSize=size,
        leading=leading,
        textColor=HexColor(color),
        wordWrap="CJK" if zh else None,
    )
    return Paragraph("".join(markup), style)


def shaded(content, background, height, accent=None):
    style = [
        ("BACKGROUND", (0, 0), (-1, -1), HexColor(background)),
        ("TOPPADDING", (0, 0), (-1, -1), height),
        ("BOTTOMPADDING", (0, 0), (-1, -1), height),
        ("LEFTPADDING", (0, 0), (-1, -1), 13),
        ("RIGHTPADDING", (0, 0), (-1, -1), 13),
    ]
    if accent:
        style.append(("LINEBEFORE", (0, 0), (-1, -1), 3.2, HexColor(accent)))
    return Table([[content]], colWidths=[LINE], style=TableStyle(style))


def data_table(block, zh, scale):
    source = [[v.strip() for v in line.strip("|").split("|")] for line in block.splitlines()]
    del source[1]  # Markdown header divider
    widths = (0.25, 0.75) if len(source[0]) == 2 else (0.21, 0.34, 0.45)
    rows = []
    for index, row in enumerate(source):
        line = []
        for column, cell in enumerate(row):
            line.append(
                paragraph(
                    cell,
                    zh,
                    10.4 * scale,
                    15.3 * scale,
                    PAPER if index == 0 else INK,
                    bold=not index or not column,
                )
            )
        rows.append(line)
    style = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BACKGROUND", (0, 0), (-1, 0), HexColor(RED)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#FFFAEF"), HexColor("#FFF4E3")]),
        ("LINEBELOW", (0, 1), (-1, -1), 0.45, HexColor(RULE)),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6.5 * scale),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6.5 * scale),
    ]
    return Table(rows, colWidths=[LINE * value for value in widths], style=TableStyle(style))


def code_block(block, scale):
    commands = block.splitlines()[1:-1]
    longest = max(pdfmetrics.stringWidth(line, "Mono", 1) for line in commands)
    size = min(10.2 * scale, (LINE - 27) / longest)
    if size < 7.6:
        raise ValueError(
            f"Command exceeds line width. Shorten it in the Markdown source: {commands}"
        )
    style = ParagraphStyle(
        "code", fontName="Mono", fontSize=size, leading=15 * scale, textColor=HexColor(PAPER)
    )
    return shaded(Preformatted("\n".join(commands), style), INK, 9 * scale, ORANGE)


def layout(blocks, zh, scale):
    """Map the guide's small Markdown subset to printable paragraphs and tables."""
    parts = []
    for index, block in enumerate(blocks):
        if block.startswith("### "):
            parts.append(Spacer(1, 5 * scale))
            item = paragraph(block[4:], zh, 14.4 * scale, 20 * scale, RED, bold=True)
        elif block.startswith("```"):
            item = code_block(block, scale)
        elif block.startswith("|"):
            item = data_table(block, zh, scale)
        elif block.startswith("> "):
            quote = paragraph(block[2:], zh, 11 * scale, 17 * scale)
            item = shaded(quote, PALE, 9 * scale, GOLD)
        elif index == 0:
            item = paragraph(block, zh, 12.4 * scale, 18.7 * scale, MUTED)
        else:
            item = paragraph(block, zh, 11.3 * scale, 17.4 * scale)
        parts.extend([item, Spacer(1, 9 * scale)])
    return [(item, item.wrap(LINE, HEIGHT)[1]) for item in parts[:-1]]


def chapter(page, title, blocks, zh, index, total):
    page.bookmarkPage(f"ch{index}")
    page.addOutlineEntry(title, f"ch{index}")
    frame(page, zh, index + 2, total)
    font = "HanBold" if zh else "Strong"
    size = min(27, (LINE - 55) / pdfmetrics.stringWidth(title, font, 1))
    text(page, MARGIN, HEIGHT - 103, f"{index:02}", "Mono", 21, RED)
    text(page, MARGIN + 44, HEIGHT - 103, title, font, size)
    top = HEIGHT - 125
    for percent in range(106, 83, -1):
        items = layout(blocks, zh, percent / 100)
        remaining = top - sum(height for _, height in items)
        if remaining >= 66:
            break
    else:
        raise ValueError(f"Chapter is too long for one page: {title}")
    for item, height in items:
        top -= height
        item.drawOn(page, MARGIN, top)
    page.showPage()


def generate(locale):
    source = (DOCS / f"guide.{locale}.md").read_text(encoding="utf-8")
    front, *sections = source.strip().split("\n## ")
    title, subtitle = front.strip().removeprefix("# ").split("\n\n")
    chapters = []
    for section in sections:
        heading, body = section.strip().split("\n\n", 1)
        chapters.append((heading, body.split("\n\n")))
    zh = locale == "zh-CN"
    data = BytesIO()
    page = Canvas(data, pagesize=A4, invariant=True, pageCompression=1, lang=locale)
    cover(page, title, subtitle, zh)
    contents(page, chapters, zh)
    for index, (heading, blocks) in enumerate(chapters, 1):
        chapter(page, heading, blocks, zh, index, len(chapters) + 2)
    page.save()
    return data.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fonts",
        type=Path,
        default=Path(os.getenv("WINDIR", "C:/Windows")) / "Fonts",
        help="Folder with Segoe UI, Microsoft YaHei and Consolas or embeddable "
        "TrueType files sans.ttf, sans-bold.ttf, cjk.ttf, cjk-bold.ttf and mono.ttf",
    )
    parser.add_argument("--out", type=Path, default=DOCS / "manuals", help="Output folder")
    args = parser.parse_args()
    register_fonts(args.fonts)
    outputs = {locale: generate(locale) for locale in ("zh-CN", "en")}
    args.out.mkdir(parents=True, exist_ok=True)
    for locale, data in outputs.items():
        path = args.out / f"AxiomWorks-User-Guide-{locale}.pdf"
        path.write_bytes(data)
        print(path.name, len(data), "bytes")


if __name__ == "__main__":
    main()
