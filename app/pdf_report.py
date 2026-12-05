"""Printable A4 report using the application's installed Matplotlib runtime."""

from functools import lru_cache
import io
from itertools import zip_longest
from pathlib import Path
import os
import re

from pandas import DataFrame
from matplotlib import rc_context
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.image import imread
from matplotlib.patches import Rectangle
from matplotlib.textpath import TextToPath

from presentation_style import ACCENT, ASSOCIATION, FIGURES, GRID, INK, PALE


WIDTH, HEIGHT = (value * 72 / 25.4 for value in (210, 297))
MARGIN = 47
CONTENT = WIDTH - 2 * MARGIN
BOTTOM = 53
WINDOWS_FONTS = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
MEASURE = TextToPath()


@lru_cache(maxsize=24)
def font(size, bold=False, display=False):
    family = "Georgia" if display else "Arial"
    filename = ("georgiab.ttf" if bold else "georgia.ttf") if display else ("arialbd.ttf" if bold else "arial.ttf")
    candidate = WINDOWS_FONTS / filename
    return FontProperties(fname=str(candidate), size=size) if candidate.is_file() else FontProperties(
        family=[family, "DejaVu Serif" if display else "DejaVu Sans"],
        size=size, weight="bold" if bold else "normal",
    )


@lru_cache(maxsize=4096)
def width(value, size, bold=False):
    return MEASURE.get_text_width_height_descent(value, font(size, bold), ismath=False)[0]


def spans(value, highlight):
    if not highlight:
        return [(value, False)]
    parts = []
    start = 0
    for match in FIGURES.finditer(value):
        if match.start() > start:
            parts.append((value[start:match.start()], False))
        parts.append((match[0], True))
        start = match.end()
    if start < len(value):
        parts.append((value[start:], False))
    return parts


def wrapped(value, limit, size, *, bold=False, highlight=False, break_words=True):
    """Wrap against the actual local font metrics, preserving words where they fit."""
    for paragraph in str(value).splitlines() or [""]:
        line = ""
        for token in re.findall(r"\S+", paragraph):
            candidate = f"{line} {token}" if line else token
            measure = sum(width(part, size, bold or strong) for part, strong in spans(candidate, highlight))
            if line and measure > limit:
                yield line
                line = ""
            if break_words and width(token, size, bold or highlight) > limit:
                # Long file names and free-form labels still fit without clipping.
                chunk = ""
                for char in token:
                    if chunk and width(chunk + char, size, bold or highlight) > limit:
                        yield chunk
                        chunk = ""
                    chunk += char
                line = chunk
            else:
                line = f"{line} {token}" if line else token
        yield line


def table_cell(value, limit, size, *, bold=False, preserve_words=False):
    if preserve_words:
        longest = max((width(word, size, bold) for word in str(value).split()), default=0)
        if longest > limit:
            size *= (limit - .1) / longest
    return list(wrapped(value, limit, size, bold=bold, break_words=not preserve_words)), size


class PDFLayout:
    def __init__(self, pdf):
        self.pdf = pdf
        self.figure = None
        self.page = 0
        self.new_page()

    def new_page(self):
        if self.figure is not None:
            self.pdf.savefig(self.figure)
        self.page += 1
        self.figure = Figure(figsize=(WIDTH / 72, HEIGHT / 72), facecolor="white")
        self.y = HEIGHT - MARGIN
        self.write(str(self.page), WIDTH - MARGIN, 30, size=8, align="right", color=ACCENT)

    def write(self, text, x, y, *, size=10, bold=False, display=False, color=INK, align="left"):
        self.figure.text(x / WIDTH, y / HEIGHT, text, va="top", ha=align, color=color,
                         fontproperties=font(size, bold, display), parse_math=False)

    def rect(self, x, y, w, h, color, edge="none"):
        self.figure.add_artist(Rectangle((x / WIDTH, y / HEIGHT), w / WIDTH, h / HEIGHT,
                                         transform=self.figure.transFigure, facecolor=color,
                                         edgecolor=edge, linewidth=.45, zorder=-1))

    def ensure(self, height):
        if self.y - height < BOTTOM:
            self.new_page()

    def heading(self, title, *, reserve=55):
        lines = list(wrapped(title, CONTENT - 22, 12, bold=True))
        height = 11 + 15 * len(lines)
        self.ensure(height + reserve)
        self.rect(MARGIN, self.y - height, CONTENT, height, ACCENT)
        for step, line in enumerate(lines):
            self.write(line, MARGIN + 11, self.y - 5 - 15 * step, size=12, bold=True, color="white")
        self.y -= height + 8

    def callout(self, paragraphs, *, size=10.6, headline=False):
        if isinstance(paragraphs, str):
            paragraphs = [paragraphs] if paragraphs else []
        blue = PALE if headline else "#F1F5F9"
        line_height = size * 1.44
        for paragraph in paragraphs:
            lines = [line for text in paragraph.split("\n")
                     for line in wrapped(text, CONTENT - 22, size, highlight=True)]
            for start in range(0, len(lines), 32):
                group = lines[start:start + 32]
                height = line_height * len(group) + 13
                self.ensure(height)
                self.rect(MARGIN, self.y - height, CONTENT, height, blue)
                self.rect(MARGIN, self.y - height, 2.5, height, ACCENT if headline else "#91A8C0")
                for index, line in enumerate(group):
                    x = MARGIN + 11
                    for part, strong in spans(line, True):
                        self.write(part, x, self.y - 7 - line_height * index, size=size, bold=strong)
                        x += width(part, size, strong)
                self.y -= height + 5

    def table(self, frame):
        if frame is None or frame.empty:
            return
        columns = list(frame.columns)
        is_audit = {"Before", "After", "Reason"} <= set(columns)
        groups = [columns] if len(columns) <= 6 or is_audit else [
            [*columns[:2], *columns[start:start + 4]] for start in range(2, len(columns), 4)
        ]
        size, leading = (8.0, 10.1) if is_audit else (9.0, 12.1)
        for group in groups:
            weights = [3.8 if name == "Reason" else 2.05 if name == "Step" else
                       1.15 if name in {"Before", "After"} else 1.5
                       for name in group] if is_audit else [1] * len(group)
            widths = [CONTENT * weight / sum(weights) for weight in weights]
            head = [table_cell(label, cell_width - 10, size, bold=True, preserve_words=is_audit)
                    for label, cell_width in zip(group, widths)]

            def row(cells, fill, *, header=False):
                height = max(len(lines) for lines, _ in cells) * leading + 7
                x = MARGIN
                for (cell, cell_size), cell_width in zip(cells, widths):
                    self.rect(x, self.y - height, cell_width, height, fill, GRID)
                    for step, line in enumerate(cell):
                        self.write(line, x + 5, self.y - 3.5 - step * leading,
                                   size=cell_size, bold=header, color="white" if header else INK)
                    x += cell_width
                self.y -= height

            head_height = max(len(lines) for lines, _ in head) * leading + 7
            self.ensure(head_height + 25)
            row(head, ACCENT, header=True)
            for index, record in enumerate(frame[group].itertuples(index=False, name=None)):
                wrapped_record = [table_cell(value, cell_width - 10, size, preserve_words=is_audit)
                                  for value, cell_width in zip(record, widths)]
                longest_cell = max(len(lines) for lines, _ in wrapped_record)
                for start in range(0, longest_cell, 36):
                    cells = [(lines[start:start + 36], cell_size) for lines, cell_size in wrapped_record]
                    if self.y - (max(len(lines) for lines, _ in cells) * leading + 7) < BOTTOM:
                        self.new_page()
                        row(head, ACCENT, header=True)
                    row(cells, "#F3F7FB" if index % 2 else "white")
            self.y -= 10

    def chart(self, figure):
        buffer = io.BytesIO()
        figure.savefig(buffer, format="png", dpi=205)
        buffer.seek(0)
        chart = imread(buffer)
        height = min(295, CONTENT * chart.shape[0] / chart.shape[1])
        self.ensure(height + 12)
        ax = self.figure.add_axes([MARGIN / WIDTH, (self.y - height) / HEIGHT,
                                    CONTENT / WIDTH, height / HEIGHT])
        ax.imshow(chart)
        ax.axis("off")
        self.y -= height + 12

    def comparison(self, comparison):
        current, other, changes = comparison
        self.heading("Compare two runs")
        self.table(DataFrame(
            list(zip_longest(current[2], other[2], fillvalue="—")), columns=(current[0], other[0])))
        self.callout(changes)

    def finish(self, source):
        config, data, folder = source
        provenance = f"Config file: {config}   ·   Data file: {data}   ·   Run folder: {folder}"
        size = 7.5
        measured = width(provenance, size)
        if measured > CONTENT - 23:
            size *= (CONTENT - 23) / measured
        self.write(provenance, MARGIN, 30, size=size)
        self.pdf.savefig(self.figure)


def make_pdf(report, comparison=None):
    output = io.BytesIO()
    with rc_context({"pdf.fonttype": 42, "savefig.bbox": None}), PdfPages(
        output, metadata={"Title": "Ratings analysis report", "Author": "Ratings tool"}
    ) as pdf:
        page = PDFLayout(pdf)
        page.write("Ratings tool", WIDTH / 2, page.y, size=26, bold=True, display=True, align="center", color=ACCENT)
        page.y -= 41
        page.heading("What the ratings show")
        if report.example:
            page.callout("Example data · synthetic ratings with known answers.")
        page.callout(report.headlines, size=12, headline=True)
        page.callout(report.cautions)
        page.callout(ASSOCIATION)
        chart_reserve = 420 if any("\n" in headline for headline in report.headlines) else 350
        for section in report.sections:
            if section.title:
                page.heading(section.title, reserve=chart_reserve if section.figure is not None else 145)
            page.callout(section.description)
            if section.figure is not None:
                page.chart(section.figure)
            elif section.table is not None:
                page.table(section.table)
                if section.table.empty:
                    page.callout("No rows are available for this run.")
            page.callout(section.interpretation)
        if comparison is not None:
            page.comparison(comparison)
        page.new_page()
        page.heading("How the data were processed")
        page.table(report.audit.table)
        page.finish(report.source)
    return output.getvalue()
