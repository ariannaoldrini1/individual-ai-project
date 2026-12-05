"""Local typography and shared report styling."""

from html import escape
import re

import streamlit as st


ACCENT = "#1F3A5F"
PALE = "#E8F0F8"
INK = "#263748"
GRID = "#AABBCD"
ASSOCIATION = ("These results describe associations among the analysed items. "
               "Causal effects are outside the scope of this analysis.")
FIGURES = re.compile(r"(?<![\w.])[−+\-]?\d+(?:\.\d+)?%?(?!\w)")


def ui_style():
    st.html("""
        <style>
        :root { --ratings-blue: #1F3A5F; --ratings-pale: #E8F0F8; --ratings-grid: #AABBCD; }
        [data-testid="stMain"], [data-testid="stSidebar"] {
            font-family: Arial, "DejaVu Sans", sans-serif;
        }
        .ratings-title {
            margin: 0 0 .45rem; padding: 0; text-align: center;
            font: 700 clamp(2.4rem, 5vw, 3.8rem)/1.13 Georgia, "DejaVu Serif", serif;
            color: var(--ratings-blue);
        }
        [data-testid="stHeading"] :is(h2,h3), [data-testid="stHeadingWithActionElements"] :is(h2,h3) {
            box-sizing: border-box; width: 100%; margin: .2rem 0 0; padding: .62rem .85rem;
            color: white; background: var(--ratings-blue);
            font: 700 1.15rem/1.26 Arial, "DejaVu Sans", sans-serif;
        }
        [data-testid="stHeadingWithActionElements"] { width: 100%; }
        [data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="base-input"],
        [data-baseweb="textarea"], [data-testid="stFileUploaderDropzone"] {
            background: var(--ratings-pale) !important;
        }
        [data-baseweb="input"] input, [data-baseweb="textarea"] textarea { background: transparent; }
        .ratings-callout, .ratings-headlines {
            box-sizing: border-box; padding: .85rem 1.05rem; background: #F1F5F9;
            border-left: .25rem solid #91A8C0; color: #263748;
            font: 1.04rem/1.62 Arial, "DejaVu Sans", sans-serif;
            overflow-wrap: anywhere;
        }
        .ratings-headlines { background: var(--ratings-pale); border-left-color: var(--ratings-blue); }
        .ratings-callout p, .ratings-headlines p { margin: 0 0 .48rem; }
        .ratings-callout p:last-child, .ratings-headlines p:last-child { margin-bottom: 0; }
        .ratings-headlines .key-number { color: var(--ratings-blue); font-size: inherit; line-height: inherit; }
        .ratings-headlines .association { color: #415467; font-size: .93rem; margin-top: .75rem; }
        .ratings-table-wrap { width: 100%; overflow-x: auto; }
        .ratings-table {
            width: 100%; border-collapse: collapse; color: #263748;
            font: .94rem/1.4 Arial, "DejaVu Sans", sans-serif;
        }
        .ratings-table :is(th,td) {
            padding: .42rem .58rem; border: 1px solid var(--ratings-grid);
            text-align: left; vertical-align: top;
        }
        .ratings-table thead th { background: var(--ratings-blue); color: white; }
        .ratings-table tbody tr:nth-child(even) { background: #F3F7FB; }
        .ratings-table .whole-word { display: inline-block; white-space: nowrap; }
        .ratings-ready { margin: 0; padding: .72rem .92rem; color: #195B39; background: #E7F5EB; }
        .ratings-checks { list-style: none; margin: 0; padding: 0; }
        .ratings-checks li { padding: .25rem 0; }
        .ratings-pass { color: #195B39; font-weight: bold; }
        .ratings-fail { color: #A02730; font-weight: bold; }
        .st-key-run_action [data-testid="stButton"] > button {
            min-height: 3.35rem; padding-inline: 2rem; font-size: 1.16rem; font-weight: 700;
        }
        .st-key-run_action [data-testid="stButton"] > button:not(:disabled) {
            background: var(--ratings-blue); color: white;
        }
        </style>
    """)


def emphasize(value, *, headline=False):
    parts = []
    start = 0
    for index, match in enumerate(FIGURES.finditer(value)):
        parts.append(escape(value[start:match.start()]))
        marker = ' class="key-number"' if headline and index == 0 else ""
        parts.append(f"<strong{marker}>{escape(match[0])}</strong>")
        start = match.end()
    parts.append(escape(value[start:]))
    return "".join(parts)


def callout(lines):
    if isinstance(lines, str):
        lines = [lines] if lines else []
    if lines:
        body = "".join(f"<p>{emphasize(line)}</p>" for line in lines)
        st.html(f'<div class="ratings-callout">{body}</div>')


def table(frame, *, keep_words=False):
    def cell_text(value):
        text = escape(str(value))
        if keep_words:
            return re.sub(r"\S+", lambda match: f'<span class="whole-word">{match[0]}</span>', text)
        return text

    headers = "".join(f'<th scope="col">{cell_text(name)}</th>' for name in frame.columns)
    rows = []
    for record in frame.itertuples(index=False, name=None):
        cells = "".join(f"<td>{cell_text(value)}</td>" for value in record)
        rows.append(f"<tr>{cells}</tr>")
    st.html(f'<div class="ratings-table-wrap"><table class="ratings-table"><thead><tr>{headers}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def scroll_to_title():
    # This script is static. No CSV or configuration values enter the JavaScript.
    st.html("""
        <script>
        requestAnimationFrame(() => requestAnimationFrame(() => {
            document.getElementById('ratings-top')?.scrollIntoView({block: 'start'});
            document.querySelector('[data-testid="stMain"]')?.scrollTo(0, 0);
            window.scrollTo(0, 0);
        }));
        </script>
    """, unsafe_allow_javascript=True)
