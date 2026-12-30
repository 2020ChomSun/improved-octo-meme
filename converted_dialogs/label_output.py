"""Formatting helpers for Avery 5160 mailing-label sheets."""

from __future__ import annotations

from html import escape


def _format_name(raw_name: str) -> str:
    name = raw_name.strip()
    if name.upper() in {
        "",
        "UNKNOWN",
        "OWNER",
        "RESIDENT",
        "OWNERSHIP NOT LISTED",
        "NOT LISTED",
        "N/A",
        "CURRENT RESIDENT",
    }:
        return "Current Resident"
    formatted: list[str] = []
    for owner in name.split("&"):
        owner = owner.strip()
        if "," in owner:
            last, first = (part.strip() for part in owner.split(",", 1))
            owner = " ".join(part for part in (first, last) if part)
        if owner:
            formatted.append(owner)
    return " & ".join(formatted) or "Current Resident"


def recipient_label(row: list[str]) -> list[str]:
    """Return printable lines for one mailing-list recipient."""
    street = " ".join(part.strip() for part in (row[3], row[4]) if part.strip())
    city_state_zip = " ".join(
        part.strip() for part in (row[5], row[6], row[7]) if part.strip()
    )
    return [
        _format_name(row[2]),
        street,
        city_state_zip,
    ]


def return_label(row: list[str]) -> list[str]:
    """Return printable lines for one return-address profile."""
    lines: list[str] = []
    organization = row[1].strip()
    contact = row[2].strip()
    if organization:
        lines.append(organization)
        if contact and contact.casefold() not in organization.casefold():
            lines.append(contact)
    elif contact:
        lines.append(contact)

    street = " ".join(part.strip() for part in (row[4], row[5]) if part.strip())
    if street:
        lines.append(street)
    if row[6].strip():
        lines.append(row[6].strip())
    city_state_zip = " ".join(
        part.strip() for part in (row[7], row[8], row[9]) if part.strip()
    )
    if city_state_zip:
        lines.append(city_state_zip)
    return lines


def render_avery5160_html(label_blocks: list[list[str]], title: str) -> str:
    """Render print-ready Letter paper with 30 Avery 5160 labels per page."""
    pages = [
        label_blocks[start:start + 30]
        for start in range(0, len(label_blocks), 30)
    ]
    page_markup = []
    for page in pages:
        labels = []
        for block in page:
            content = "<br>".join(escape(line) for line in block if line.strip())
            labels.append(f'<div class="label">{content}</div>')
        labels.extend('<div class="label"></div>' for _ in range(30 - len(page)))
        page_markup.append(f'<section class="sheet">{"".join(labels)}</section>')

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{escape(title)}</title>
<style>
@page {{ size: letter; margin: 0.5in 0.1875in; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; }}
.sheet {{
  width: 8.125in;
  height: 10in;
  display: grid;
  grid-template-columns: repeat(3, 2.625in);
  grid-template-rows: repeat(10, 1in);
  column-gap: 0.125in;
  break-after: page;
}}
.sheet:last-child {{ break-after: auto; }}
.label {{
  width: 2.625in;
  height: 1in;
  padding: 0.08in 0.1in;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: center;
  font: 9pt/1.18 Arial, sans-serif;
  color: #000;
  overflow-wrap: anywhere;
}}
@media screen {{
  body {{ background: #e5e7eb; }}
  .sheet {{
    margin: 0.5in auto;
    background: white;
    box-shadow: 0 1px 5px #777;
  }}
}}
</style>
</head>
<body>
{"".join(page_markup)}
</body>
</html>
"""
