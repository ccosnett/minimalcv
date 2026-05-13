#!/usr/bin/env python3

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml
from fpdf import FPDF


PAGE_MARGIN = 18
LINE_HEIGHT = 6


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Turn a simple YAML CV into a PDF.")
    parser.add_argument("input", type=Path, help="Path to the YAML file.")
    parser.add_argument("output", type=Path, help="Path to the PDF file to write.")
    return parser.parse_args()


def load_cv(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ValueError("Top-level YAML value must be a mapping.")
    if not isinstance(data.get("name"), str) or not data["name"].strip():
        raise ValueError("`name` must be a non-empty string.")
    sections = data.get("sections", [])
    if not isinstance(sections, list):
        raise ValueError("`sections` must be a list.")
    for index, section in enumerate(sections, start=1):
        if not isinstance(section, dict):
            raise ValueError(f"`sections[{index}]` must be a mapping.")
        if not isinstance(section.get("title"), str) or not section["title"].strip():
            raise ValueError(f"`sections[{index}].title` must be a non-empty string.")
        section["items"] = normalize_items(section.get("items", []), index)
    return data


def normalize_contact(raw: Any) -> str:
    if raw is None:
        return ""
    if isinstance(raw, str):
        return raw
    if isinstance(raw, list) and all(isinstance(item, str) for item in raw):
        return " | ".join(item.strip() for item in raw if item.strip())
    if isinstance(raw, dict):
        parts = [str(value).strip() for value in raw.values() if str(value).strip()]
        return " | ".join(parts)
    raise ValueError("`contact` must be a string, list of strings, or mapping.")


def normalize_items(raw: Any, section_index: int) -> list[str]:
    if not isinstance(raw, list):
        raise ValueError(f"`sections[{section_index}].items` must be a list.")

    items: list[str] = []
    for item in raw:
        if isinstance(item, str):
            text = item.strip()
        elif isinstance(item, dict):
            parts = [f"{key}: {value}".strip() for key, value in item.items()]
            text = "; ".join(part for part in parts if part and part != ":")
        else:
            raise ValueError(f"`sections[{section_index}].items` must contain strings or mappings.")

        if text:
            items.append(text)

    return items


def draw_bullets(pdf: FPDF, items: list[str]) -> None:
    bullet_indent = 6
    text_width = pdf.w - pdf.l_margin - pdf.r_margin - bullet_indent
    for item in items:
        pdf.set_font("Helvetica", size=11)
        pdf.set_x(pdf.l_margin)
        pdf.cell(bullet_indent, LINE_HEIGHT, "-")
        pdf.multi_cell(text_width, LINE_HEIGHT, item)


def render_pdf(data: dict[str, Any], output_path: Path) -> None:
    pdf = FPDF(format="Letter")
    pdf.set_margins(PAGE_MARGIN, PAGE_MARGIN, PAGE_MARGIN)
    pdf.set_auto_page_break(auto=True, margin=PAGE_MARGIN)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 24)
    pdf.set_text_color(24, 24, 27)
    pdf.multi_cell(0, 10, data["name"])

    title = str(data.get("title", "")).strip()
    if title:
        pdf.ln(1)
        pdf.set_font("Helvetica", size=14)
        pdf.set_text_color(82, 82, 91)
        pdf.multi_cell(0, 7, title)

    contact = normalize_contact(data.get("contact"))
    if contact:
        pdf.ln(1)
        pdf.set_font("Helvetica", size=10)
        pdf.set_text_color(63, 63, 70)
        pdf.multi_cell(0, 5, contact)

    summary = str(data.get("summary", "")).strip()
    if summary:
        pdf.ln(5)
        pdf.set_font("Helvetica", size=11)
        pdf.set_text_color(24, 24, 27)
        pdf.multi_cell(0, LINE_HEIGHT, summary)

    for section in data.get("sections", []):
        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(24, 24, 27)
        pdf.cell(0, 8, section["title"], new_x="LMARGIN", new_y="NEXT")
        draw_bullets(pdf, section.get("items", []))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(output_path))


def main() -> int:
    args = parse_args()
    try:
        data = load_cv(args.input)
        render_pdf(data, args.output)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
