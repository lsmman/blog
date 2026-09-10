"""Parse KCIF report list HTML into structured records.

The list page (https://www.kcif.or.kr/report/reportList?pg=N&pp=M) is static
HTML. Each report is a <li> inside <ul class="page_list">. This module only
parses; fetching and state live in crawler.py.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from urllib.parse import urljoin, parse_qs, urlparse

from bs4 import BeautifulSoup

BASE = "https://www.kcif.or.kr"


@dataclass
class Report:
    rpt_no: str                       # unique id, primary key for new-detection
    title: str
    category: str                     # e.g. "정기보고서 > 국제금융속보"
    author: str                       # department, e.g. "해외동향부"
    date: str                         # "YYYY-MM-DD"
    view_url: str                     # absolute reportView URL
    tags: list[str] = field(default_factory=list)
    views: int | None = None
    # PDF params captured from filePreview(sdir, sname, 'pdf', filename, atch_no).
    # atch_no is the download token; keys stay URL-encoded as in the onclick.
    pdf_filename: str | None = None
    pdf_atch_no: str | None = None    # pdf_args[4]: token for reportFileDownload
    pdf_args: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _norm_date(raw: str) -> str:
    # "2026.09.10" -> "2026-09-10"
    m = re.search(r"(\d{4})[.\-/](\d{1,2})[.\-/](\d{1,2})", raw or "")
    if not m:
        return ""
    y, mo, d = m.groups()
    return f"{y}-{int(mo):02d}-{int(d):02d}"


# filePreview('key1','key2','pdf','BR260910.pdf','key3')
_FILE_PREVIEW = re.compile(r"filePreview\((.*?)\)", re.S)
_ARG = re.compile(r"'([^']*)'")


def _parse_preview(onclick: str) -> tuple[str | None, list[str]]:
    m = _FILE_PREVIEW.search(onclick or "")
    if not m:
        return None, []
    args = _ARG.findall(m.group(1))
    filename = next((a for a in args if a.lower().endswith(".pdf")), None)
    return filename, args


def parse_list(html: str) -> list[Report]:
    soup = BeautifulSoup(html, "lxml")
    out: list[Report] = []
    ul = soup.select_one("ul.page_list")
    if not ul:
        return out

    # KCIF uses category-specific detail paths (reportView / financeView /
    # economyView ...), all sharing a ?rpt_no= query. Match on rpt_no, not path.
    for li in ul.find_all("li", recursive=False):
        link = li.select_one("div.tit_box a[href*='rpt_no=']")
        if not link:
            continue
        href = link.get("href", "")
        qs = parse_qs(urlparse(href).query)
        rpt_no = (qs.get("rpt_no") or [""])[0]
        if not rpt_no:
            continue

        title_el = link.select_one("p") or link
        cat_el = li.select_one("h5.tit_bar")
        views_el = li.select_one("p.views span")

        # txt_wrap holds: tag_wrap (tags), then <span>author</span><span>date</span>
        author, date = "", ""
        wrap = li.select_one("div.txt_wrap")
        tags: list[str] = []
        if wrap:
            tags = [_clean(t.get_text()) for t in wrap.select("div.tag_wrap a, div.tag_wrap span") if _clean(t.get_text())]
            spans = [s for s in wrap.find_all("span", recursive=False)]
            plain = [_clean(s.get_text()) for s in spans]
            for val in plain:
                if _norm_date(val):
                    date = _norm_date(val)
                elif val and not author:
                    author = val

        btn = li.select_one("button.preview, button[onclick*='filePreview']")
        pdf_name, pdf_args = _parse_preview(btn.get("onclick", "")) if btn else (None, [])
        atch_no = pdf_args[4] if len(pdf_args) >= 5 else None

        out.append(Report(
            rpt_no=rpt_no,
            title=_clean(title_el.get_text()),
            category=_clean(cat_el.get_text()).replace("\xa0", " ") if cat_el else "",
            author=author,
            date=date,
            view_url=urljoin(BASE, href),
            tags=tags,
            views=int(re.sub(r"\D", "", views_el.get_text()) or 0) if views_el else None,
            pdf_filename=pdf_name,
            pdf_atch_no=atch_no,
            pdf_args=pdf_args,
        ))
    return out
