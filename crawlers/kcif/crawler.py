"""KCIF report crawler: fetch the list, detect new reports, persist metadata.

New-detection key is rpt_no. State (seen rpt_no set + last run) lives in
state.json; collected metadata goes to data/<rpt_no>.json. Both are gitignored.

PDF download is not implemented yet: the list exposes only filePreview() calls
with encrypted file keys. pdf_args are captured so the actual endpoint can be
wired later without re-crawling.

Usage:
    python -m crawlers.kcif.crawler --pages 2 --per-page 30
    python -m crawlers.kcif.crawler --list-new   # print new, don't save
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from .parser import parse_list, Report, BASE

LIST_URL = "https://www.kcif.or.kr/report/reportList"
DOWNLOAD_URL = BASE + "/common/file/reportFileDownload"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Safari/537.36"

HERE = Path(__file__).resolve().parent
STATE_PATH = HERE / "state.json"
DATA_DIR = HERE / "data"


def _load_state() -> dict:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {"seen": [], "last_run": None}


def _save_state(state: dict) -> None:
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def fetch_list(pg: int = 1, pp: int = 10, *, timeout: int = 15) -> str:
    resp = requests.get(
        LIST_URL,
        params={"pg": pg, "pp": pp, "skey": "", "sval": ""},
        headers={"User-Agent": UA},
        timeout=timeout,
    )
    resp.raise_for_status()
    return resp.text


def download_pdf(report: Report, dest_dir: Path, *, timeout: int = 30) -> Path | None:
    """Download a report PDF via its atch_no token. Returns saved path or None.

    Endpoint: GET /common/file/reportFileDownload?atch_no=<token>&lang=KR
    (no AuthCheck needed for public reports). The atch_no from the list onclick
    is already URL-encoded, so it goes into the query verbatim -- passing it via
    requests params= would double-encode it. Returns None if the report has no
    token or the response is not a PDF (access-restricted / login-required).
    """
    if not report.pdf_atch_no:
        return None
    url = f"{DOWNLOAD_URL}?atch_no={report.pdf_atch_no}&lang=KR"
    resp = requests.get(url, headers={"User-Agent": UA}, timeout=timeout)
    resp.raise_for_status()
    if not resp.content.startswith(b"%PDF-"):
        return None
    dest_dir.mkdir(exist_ok=True)
    path = dest_dir / f"{report.rpt_no}.pdf"
    path.write_bytes(resp.content)
    return path


def collect(pages: int = 1, per_page: int = 30, *, delay: float = 1.0) -> list[Report]:
    """Fetch `pages` pages and return parsed reports (newest first, de-duped)."""
    seen_ids: set[str] = set()
    reports: list[Report] = []
    for pg in range(1, pages + 1):
        html = fetch_list(pg=pg, pp=per_page)
        for r in parse_list(html):
            if r.rpt_no not in seen_ids:
                seen_ids.add(r.rpt_no)
                reports.append(r)
        if pg < pages:
            time.sleep(delay)  # be polite
    return reports


def run(pages: int, per_page: int, *, save: bool = True, pdf: bool = False) -> list[Report]:
    state = _load_state()
    seen = set(state.get("seen", []))
    fetched = collect(pages=pages, per_page=per_page)
    new = [r for r in fetched if r.rpt_no not in seen]

    if save and new:
        DATA_DIR.mkdir(exist_ok=True)
        for r in new:
            (DATA_DIR / f"{r.rpt_no}.json").write_text(
                json.dumps(r.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8"
            )
            if pdf:
                download_pdf(r, DATA_DIR)
        state["seen"] = sorted(seen | {r.rpt_no for r in fetched}, key=int, reverse=True)
        state["last_run"] = datetime.now(timezone.utc).isoformat()
        _save_state(state)

    return new


def main() -> None:
    ap = argparse.ArgumentParser(description="KCIF report crawler")
    ap.add_argument("--pages", type=int, default=1, help="how many list pages to scan")
    ap.add_argument("--per-page", type=int, default=30, help="reports per page (pp)")
    ap.add_argument("--list-new", action="store_true", help="print new reports without saving")
    ap.add_argument("--pdf", action="store_true", help="also download each new report's PDF to data/")
    args = ap.parse_args()

    new = run(args.pages, args.per_page, save=not args.list_new, pdf=args.pdf)
    print(f"new reports: {len(new)}")
    for r in new:
        print(f"  {r.rpt_no} {r.date} [{r.category}] {r.title}")


if __name__ == "__main__":
    main()
