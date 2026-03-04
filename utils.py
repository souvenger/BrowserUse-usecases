import os
import re
import json
import logging
from datetime import datetime
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


# ── Excel helpers ────────────────────────────────────────────────────────────

HEADERS = ["#", "Company", "Role / Title", "Poster Name", "Post Link", "Location", "Date Found", "Notes"]
COL_WIDTHS = [4, 22, 30, 20, 50, 18, 14, 25]

HEADER_FILL  = PatternFill("solid", start_color="0A66C2")   # LinkedIn blue
HEADER_FONT  = Font(bold=True, color="FFFFFF", name="Calibri", size=11)
ROW_FONT     = Font(name="Calibri", size=10)
ALT_FILL     = PatternFill("solid", start_color="EBF5FB")
THIN_BORDER  = Border(
    left=Side(style="thin", color="CCCCCC"),
    right=Side(style="thin", color="CCCCCC"),
    top=Side(style="thin", color="CCCCCC"),
    bottom=Side(style="thin", color="CCCCCC"),
)


def _get_output_path() -> Path:
    out = Path("output")
    out.mkdir(exist_ok=True)
    date_str = datetime.now().strftime("%Y-%m-%d")
    return out / f"linkedin_jobs_{date_str}.xlsx"


def create_or_load_workbook(path: Path) -> tuple[Workbook, any]:
    if path.exists():
        wb = load_workbook(path)
        ws = wb.active
        logger.info(f"Loaded existing workbook: {path}")
    else:
        wb = Workbook()
        ws = wb.active
        ws.title = "LinkedIn Jobs"
        _write_header_row(ws)
        logger.info(f"Created new workbook: {path}")
    return wb, ws


def _write_header_row(ws):
    ws.append(HEADERS)
    for col_idx, (cell, width) in enumerate(zip(ws[1], COL_WIDTHS), start=1):
        cell.fill   = HEADER_FILL
        cell.font   = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    ws.row_dimensions[1].height = 22
    ws.freeze_panes = "A2"


def append_jobs_to_excel(jobs: list[dict]) -> Path:
    path = _get_output_path()
    wb, ws = create_or_load_workbook(path)

    start_row = ws.max_row + 1 if ws.max_row > 1 else 2
    existing_links = _get_existing_links(ws)
    added = 0

    for job in jobs:
        link = job.get("post_link", "").strip()
        if link in existing_links:
            logger.info(f"Skipping duplicate: {link}")
            continue

        row_num = ws.max_row + 1
        is_alt = (row_num % 2 == 0)

        row_data = [
            row_num - 1,                          # #
            job.get("company", ""),
            job.get("role", ""),
            job.get("poster_name", ""),
            link,
            job.get("location", ""),
            datetime.now().strftime("%Y-%m-%d"),
            job.get("notes", ""),
        ]
        ws.append(row_data)

        for col_idx, cell in enumerate(ws[ws.max_row], start=1):
            cell.font   = ROW_FONT
            cell.border = THIN_BORDER
            cell.alignment = Alignment(vertical="center", wrap_text=(col_idx == 5))
            if is_alt:
                cell.fill = ALT_FILL

        # Make the link clickable
        link_cell = ws.cell(row=ws.max_row, column=5)
        if link.startswith("http"):
            link_cell.hyperlink = link
            link_cell.font = Font(name="Calibri", size=10, color="0563C1", underline="single")

        existing_links.add(link)
        added += 1

    wb.save(path)
    logger.info(f"Saved {added} new jobs → {path}")
    return path


def _get_existing_links(ws) -> set:
    links = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[4]:
            links.add(str(row[4]).strip())
    return links


# ── Job parsing helpers ───────────────────────────────────────────────────────

def parse_jobs_from_text(raw: str) -> list[dict]:
    """Parse JSON block that the agent returns."""
    try:
        match = re.search(r"\[.*\]", raw, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception:
        pass
    return []


def sanitize_job(job: dict) -> dict:
    defaults = {
        "company": "Unknown",
        "role": "Unknown",
        "poster_name": "",
        "post_link": "",
        "location": "",
        "notes": "",
    }
    return {k: str(job.get(k, v)).strip() for k, v in defaults.items()}


def validate_jobs(jobs: list[dict]) -> list[dict]:
    valid = []
    for j in jobs:
        j = sanitize_job(j)
        if j["post_link"] and j["company"] != "Unknown":
            valid.append(j)
        else:
            logger.warning(f"Dropped incomplete job entry: {j}")
    return valid


# ── Misc ──────────────────────────────────────────────────────────────────────

def print_summary(jobs: list[dict]):
    print("\n" + "="*60)
    print(f"  ✅  Found {len(jobs)} hiring posts")
    print("="*60)
    for i, j in enumerate(jobs, 1):
        print(f"  {i:>2}. {j['company']:<22} | {j['role']:<28} | {j['poster_name']}")
    print("="*60 + "\n")
