#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
import json
import re
from collections import defaultdict
from copy import copy
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit

from openpyxl import load_workbook
from openpyxl.worksheet.table import TableColumn
from openpyxl.utils import get_column_letter


LABEL_ORDER = ["品牌词", "AI模型词", "功能词", "竞品词", "促销优惠词"]


def load_keyword_rules():
    script = Path(__file__).with_name("tag_keywords.py")
    spec = importlib.util.spec_from_file_location("seo_keyword_tagging", script)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load keyword rules from {script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


keyword_rules = load_keyword_rules()


BRAND_PAGE_RE = re.compile(
    r"^(?:/?|profile|about|contact|trust|auth(?:/.*)?|me/settings(?:/.*)?|chat|chat-intro|community(?:/.*)?|blog|asset(?:/.*)?|library(?:/.*)?|collection(?:/.*)?|commercial|popcorn|home/desktop|privacy-policy|security-policy\.pdf|terms-of-use-agreement|cookie-notice|email-verification|newsletter|stay-in-touch|welcome-quiz|quiz|project/submit|onboarding|@[^/]+)$",
    re.I,
)

URL_FEATURE_RE = re.compile(
    r"(?:^|/)(?:apps?|flow|skills?|games?(?:-intro)?|generate|animate|edit|create/edit|mixed-media(?:[-/].*)?|recast-studio|camera-controls|moodboard(?:/.*)?|effects|keyframes|cursor|contests(?:/.*)?|creative-challenge|social-connectors|enterprise|earn|gift|manus|commercial-faces|api-keys|dashboard|voice-cloning|voice-changer|speak|vfx_4k|ai(?:[-/]video|[-/]image)?|character|audio|storyboard-generator|mcp|upscale|canvas-intro|cinema-studio|marketing-studio)(?:/|$)",
    re.I,
)

URL_PROMO_RE = re.compile(
    r"(?:pricing|promo|team-plan|subscription|usage|unlimited|paid-partnerships|earn|gift)",
    re.I,
)

FUNCTION_HINTS = [
    re.compile(pattern, re.I)
    for pattern in [
        r"\bapps?\b",
        r"\bplugins?\b",
        r"\bflow\b",
        r"\bskills?\b",
        r"\bgenerate\b",
        r"\bai\b",
        r"\bmotion\b",
        r"\bvideo\b",
        r"\bimage\b",
        r"\bcanvas\b",
        r"\bsupercomputer\b",
        r"\bmarketing\b",
        r"\bcinema\b",
        r"\bcharacter\b",
        r"\baudio\b",
        r"\bupscale\b",
        r"\bavatar\b",
        r"\blipsync\b",
        r"\bstoryboard\b",
        r"\bugc\b",
        r"\bplugin\b",
    ]
]


def copy_style(src, dst) -> None:
    if src.has_style:
        dst._style = copy(src._style)
    dst.number_format = src.number_format
    dst.alignment = copy(src.alignment)
    dst.protection = copy(src.protection)
    if src.hyperlink:
        dst._hyperlink = copy(src.hyperlink)
    if src.comment:
        dst.comment = copy(src.comment)


def find_sheet(wb, explicit: str | None):
    if explicit:
        return wb[explicit]
    preferred = ("Organic_Landing_Pages", "Paid_Landing_Pages", "Landing_Pages", "Landing Pages")
    for name in preferred:
        if name in wb.sheetnames:
            return wb[name]
    candidates = [ws for ws in wb.worksheets if "landing" in ws.title.lower() or "pages" in ws.title.lower()]
    return candidates[0] if candidates else max(wb.worksheets, key=lambda ws: ws.max_row * ws.max_column)


def find_column(ws, explicit: int | None, header_names: list[str], fallback: int) -> int:
    if explicit:
        return explicit
    headers = [str(ws.cell(1, col).value or "").strip().lower() for col in range(1, ws.max_column + 1)]
    wanted = {name.strip().lower() for name in header_names}
    for idx, header in enumerate(headers, start=1):
        if header in wanted:
            return idx
    return fallback


def ensure_tag_column(ws, source_col: int, tag_header: str) -> int:
    target_col = source_col + 1
    if ws.cell(1, target_col).value == tag_header:
        return target_col
    ws.insert_cols(target_col)
    ws.cell(1, target_col, tag_header)
    copy_style(ws.cell(1, source_col), ws.cell(1, target_col))
    ws.column_dimensions[get_column_letter(target_col)].width = 22
    return target_col


def update_tables(ws) -> None:
    if ws.max_row < 1 or ws.max_column < 1:
        return
    ref = f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"
    for table in ws.tables.values():
        if table.ref.startswith("A1:"):
            table.ref = ref
            if table.autoFilter:
                table.autoFilter.ref = ref
            table.tableColumns = [
                TableColumn(id=idx, name=str(ws.cell(row=1, column=idx).value or f"Column{idx}"))
                for idx in range(1, ws.max_column + 1)
            ]
    if ws.auto_filter and ws.auto_filter.ref:
        ws.auto_filter.ref = ref


def normalize_url_text(url: object, top_keyword: object = None) -> tuple[str, bool, str, str]:
    raw = "" if url is None else str(url).strip()
    parsed = urlsplit(raw if "://" in raw else f"https://{raw}")
    host = parsed.netloc.lower()
    path = unquote(parsed.path or "").strip("/")
    query_text = " ".join(f"{key} {value}" for key, value in parse_qsl(parsed.query))

    path_text = re.sub(r"[-_./]+", " ", path)
    path_text = re.sub(r"[{}()\[\]]+", " ", path_text)
    path_text = re.sub(r"\b[0-9a-f]{8,}(?:\s+[0-9a-f]{4,})*\b", " ", path_text, flags=re.I)
    text = f"{path_text} {query_text}".strip()

    sparse = not text or bool(re.fullmatch(r"(?:motion\s*)?[0-9a-f\s-]{12,}", text, re.I))
    if sparse and top_keyword:
        text = f"{text} {top_keyword}".strip()

    is_root = host in {"higgsfield.ai", "www.higgsfield.ai"} and path == ""
    return text or raw, is_root, host, path


def classify_url(url: object, top_keyword: object = None) -> str:
    text, is_root, host, path = normalize_url_text(url, top_keyword)
    labels: list[str] = []
    if is_root:
        labels.append("品牌词")
    if BRAND_PAGE_RE.fullmatch(path):
        labels.append("品牌词")
    if host in {"cloud.higgsfield.ai", "accounts.higgsfield.ai", "creators.higgsfield.ai", "trust.higgsfield.ai", "goto.higgsfield.ai", "clerk.higgsfield.ai"}:
        labels.append("品牌词")
    if re.search(r"(?:^|/)s/[A-Za-z0-9]+$", path):
        labels.append("品牌词")

    keyword_tag = keyword_rules.classify(text)
    if keyword_tag != "其他":
        labels.extend(keyword_tag.split("、"))

    if URL_FEATURE_RE.search(path):
        labels.append("功能词")
    if URL_PROMO_RE.search(path):
        labels.append("促销优惠词")
    if any(pattern.search(text) for pattern in FUNCTION_HINTS):
        labels.append("功能词")

    if re.match(r"^flow(?:/|$)", path, re.I):
        labels = [label for label in labels if label != "竞品词"]
        labels.append("功能词")

    if not labels and re.match(r"^blog(?:/|$)", path, re.I):
        labels.append("品牌词")

    deduped = []
    for label in LABEL_ORDER:
        if label in labels and label not in deduped:
            deduped.append(label)
    return "、".join(deduped) if deduped else "其他"


def tag_workbook(args) -> dict:
    wb = load_workbook(args.input)
    ws = find_sheet(wb, args.sheet)
    url_col = find_column(ws, args.url_column, ["url", "landing page", "landing pages", "落地页"], 1)
    tag_col = ensure_tag_column(ws, url_col, args.tag_header)

    top_keyword_col = None
    if args.top_keyword_column:
        headers = [str(ws.cell(1, col).value or "").strip() for col in range(1, ws.max_column + 1)]
        lowered = [header.lower() for header in headers]
        if args.top_keyword_column.lower() in lowered:
            top_keyword_col = lowered.index(args.top_keyword_column.lower()) + 1
            if top_keyword_col >= tag_col:
                top_keyword_col += 0

    counts = defaultdict(int)
    examples = defaultdict(list)
    for row in range(2, ws.max_row + 1):
        url = ws.cell(row, url_col).value
        top_keyword = ws.cell(row, top_keyword_col).value if top_keyword_col else None
        tag = classify_url(url, top_keyword)
        cell = ws.cell(row, tag_col, tag)
        copy_style(ws.cell(row, url_col), cell)
        for label in tag.split("、"):
            counts[label] += 1
            if len(examples[label]) < 8:
                examples[label].append(str(url))

    update_tables(ws)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(args.output)
    return {
        "sheet": ws.title,
        "rows_tagged": ws.max_row - 1,
        "url_col": url_col,
        "tag_col": tag_col,
        "counts": dict(counts),
        "examples": dict(examples),
    }


def split_labels(output: Path, split_output: Path, sheet_name: str, tag_col: int) -> dict:
    source_wb = load_workbook(output)
    target_wb = load_workbook(output)
    source_ws = source_wb[sheet_name]
    target_ws = target_wb[sheet_name]
    original_rows = source_ws.max_row - 1
    original_cols = source_ws.max_column
    expanded = []
    tag_counts = defaultdict(int)
    multi = 0

    for row in range(2, source_ws.max_row + 1):
        tags = [tag.strip() for tag in str(source_ws.cell(row, tag_col).value or "").split("、") if tag.strip()]
        if not tags:
            tags = ["其他"]
        if len(tags) > 1:
            multi += 1
        for tag in tags:
            expanded.append((row, tag))
            tag_counts[tag] += 1

    if target_ws.max_row > 1:
        target_ws.delete_rows(2, target_ws.max_row - 1)
    for out_row, (src_row, tag) in enumerate(expanded, start=2):
        for col in range(1, original_cols + 1):
            value = tag if col == tag_col else source_ws.cell(src_row, col).value
            dst = target_ws.cell(out_row, col, value)
            copy_style(source_ws.cell(src_row, col), dst)
            dst.value = value

    update_tables(target_ws)
    target_wb.save(split_output)
    return {
        "sheet": sheet_name,
        "original_url_rows": original_rows,
        "expanded_rows": len(expanded),
        "multi_label_urls": multi,
        "tag_counts": dict(tag_counts),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Tag landing-page URL spreadsheet exports.")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--split-output", type=Path)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--sheet")
    parser.add_argument("--url-column", type=int)
    parser.add_argument("--top-keyword-column", default="Top Keyword")
    parser.add_argument("--tag-header", default="落地页类型")
    args = parser.parse_args()

    tagging_summary = tag_workbook(args)
    summary = {"tagging": tagging_summary}
    if args.split_output:
        summary["split"] = split_labels(args.output, args.split_output, tagging_summary["sheet"], tagging_summary["tag_col"])
    if args.summary:
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
