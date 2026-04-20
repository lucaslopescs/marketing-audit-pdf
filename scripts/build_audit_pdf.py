#!/usr/bin/env python3
"""
Nova Studios NJ — Marketing Audit Report PDF Generator
Accepts a JSON config file and produces a branded multi-page PDF report.

Usage:
    python build_audit_pdf.py <config.json> <output.pdf>
"""

import json
import math
import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfgen import canvas

# ── Brand Colors ─────────────────────────────────────────────────────
NAVY = HexColor("#1E2A3A")
GOLD = HexColor("#C5A55A")
WHITE = white
LIGHT_BG = HexColor("#F8F9FA")
LIGHT_GRAY = HexColor("#E8ECF0")
MED_GRAY = HexColor("#6B7280")
BODY_TEXT = HexColor("#374151")

COLOR_EXCELLENT = HexColor("#22C55E")
COLOR_GOOD = HexColor("#3B82F6")
COLOR_AVERAGE = HexColor("#EAB308")
COLOR_BELOW = HexColor("#F97316")
COLOR_CRITICAL = HexColor("#EF4444")

GAUGE_RED = HexColor("#EF4444")
GAUGE_ORANGE = HexColor("#F97316")
GAUGE_YELLOW = HexColor("#EAB308")
GAUGE_BLUE = HexColor("#3B82F6")
GAUGE_GREEN = HexColor("#22C55E")

PAGE_W, PAGE_H = letter
MARGIN = 0.75 * inch
HEADER_H = 36
FOOTER_H = 40
CONTENT_TOP = PAGE_H - HEADER_H - 0.4 * inch
CONTENT_BOTTOM = FOOTER_H + 0.5 * inch


def score_status(s):
    if s >= 85: return "Excellent", COLOR_EXCELLENT
    if s >= 70: return "Good", COLOR_GOOD
    if s >= 55: return "Average", COLOR_AVERAGE
    if s >= 40: return "Below Average", COLOR_BELOW
    return "Critical", COLOR_CRITICAL


def score_bar_color(s):
    if s >= 55: return HexColor("#3B82F6")
    if s >= 40: return HexColor("#F59E0B")
    return HexColor("#EF4444")


# ── Page Chrome (header + footer for content pages) ──────────────────

def draw_page_header(c, report_title):
    """Dark navy header bar with report title on left, Nova Studios NJ on right."""
    c.setFillColor(NAVY)
    c.rect(0, PAGE_H - HEADER_H, PAGE_W, HEADER_H, fill=1, stroke=0)
    # Gold accent line below header
    c.setFillColor(GOLD)
    c.rect(0, PAGE_H - HEADER_H - 2, PAGE_W, 2, fill=1, stroke=0)

    c.setFont("Helvetica-Bold", 8.5)
    c.setFillColor(WHITE)
    c.drawString(MARGIN, PAGE_H - HEADER_H + 13, report_title.upper())
    c.setFont("Helvetica", 8.5)
    c.setFillColor(GOLD)
    c.drawRightString(PAGE_W - MARGIN, PAGE_H - HEADER_H + 13, "Nova Studios NJ")


def draw_page_footer(c, page_num, audit_date=""):
    """Branded footer: attribution on left, page number on right."""
    # Thin gold line above footer
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.5)
    c.line(MARGIN, FOOTER_H, PAGE_W - MARGIN, FOOTER_H)

    date_part = f"  |  {audit_date}" if audit_date else ""
    c.setFont("Helvetica", 7.5)
    c.setFillColor(MED_GRAY)
    c.drawString(MARGIN, FOOTER_H - 14,
                 f"Prepared by Nova Studios NJ{date_part}  |  novastudiosnj.com")
    c.drawRightString(PAGE_W - MARGIN, FOOTER_H - 14, f"Page {page_num}")


# ── Drawing Functions ────────────────────────────────────────────────

def draw_gauge(c, cx, cy, radius, score):
    segments = [
        (180, 144, GAUGE_RED),
        (144, 108, GAUGE_ORANGE),
        (108, 72, GAUGE_YELLOW),
        (72, 36, GAUGE_BLUE),
        (36, 0, GAUGE_GREEN),
    ]
    arc_width = radius * 0.35
    outer_r = radius
    inner_r = radius - arc_width

    for start_deg, end_deg, color in segments:
        c.setFillColor(color)
        c.setStrokeColor(color)
        path = c.beginPath()
        steps = 20
        for i in range(steps + 1):
            angle = math.radians(start_deg - (start_deg - end_deg) * i / steps)
            x = cx + outer_r * math.cos(angle)
            y = cy + outer_r * math.sin(angle)
            if i == 0:
                path.moveTo(x, y)
            else:
                path.lineTo(x, y)
        for i in range(steps + 1):
            angle = math.radians(end_deg + (start_deg - end_deg) * i / steps)
            x = cx + inner_r * math.cos(angle)
            y = cy + inner_r * math.sin(angle)
            path.lineTo(x, y)
        path.close()
        c.drawPath(path, fill=1, stroke=0)

    needle_angle = math.radians(180 - (score / 100.0) * 180)
    needle_len = radius * 0.85
    nx = cx + needle_len * math.cos(needle_angle)
    ny = cy + needle_len * math.sin(needle_angle)

    c.setStrokeColor(NAVY)
    c.setLineWidth(3)
    c.line(cx, cy, nx, ny)
    c.setFillColor(NAVY)
    c.circle(cx, cy, 6, fill=1, stroke=0)

    c.setFont("Helvetica-Bold", 42)
    c.setFillColor(NAVY)
    c.drawCentredString(cx, cy - 45, str(score))
    c.setFont("Helvetica", 13)
    c.setFillColor(MED_GRAY)
    c.drawCentredString(cx, cy - 62, "/ 100")


def draw_bar_chart(c, y_start, categories):
    bar_height = 22
    spacing = 32
    label_width = 180
    bar_max_width = 280
    x_start = MARGIN + label_width + 10

    for i, (name, score, weight) in enumerate(categories):
        y = y_start - i * spacing
        c.setFont("Helvetica", 10)
        c.setFillColor(BODY_TEXT)
        c.drawRightString(MARGIN + label_width, y + 6, name)

        c.setFillColor(LIGHT_GRAY)
        c.roundRect(x_start, y, bar_max_width, bar_height, 3, fill=1, stroke=0)

        bar_w = (score / 100.0) * bar_max_width
        color = score_bar_color(score)
        c.setFillColor(color)
        c.roundRect(x_start, y, max(bar_w, 6), bar_height, 3, fill=1, stroke=0)

        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(NAVY)
        c.drawString(x_start + bar_max_width + 12, y + 6, str(score))

    return y_start - len(categories) * spacing


def draw_findings_table(c, y, findings, start_idx=0):
    table_w = PAGE_W - 2 * MARGIN
    col1_w = 90
    col2_w = table_w - col1_w
    x = MARGIN
    header_h = 28

    severity_colors = {
        "Critical": COLOR_CRITICAL,
        "High": COLOR_BELOW,
        "Medium": COLOR_AVERAGE,
        "Low": HexColor("#3B82F6"),
    }

    if start_idx == 0:
        c.setFillColor(NAVY)
        c.rect(x, y - header_h, table_w, header_h, fill=1, stroke=0)
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(WHITE)
        c.drawString(x + 8, y - header_h + 9, "Severity")
        c.drawString(x + col1_w + 8, y - header_h + 9, "Finding")
        cy = y - header_h
    else:
        cy = y

    for i in range(start_idx, len(findings)):
        severity, text = findings[i]

        style = ParagraphStyle('cell', fontName='Helvetica', fontSize=9, leading=12, textColor=BODY_TEXT)
        p = Paragraph(text, style)
        w, h = p.wrap(col2_w - 16, 500)
        row_h = max(h + 16, 32)

        if cy - row_h < CONTENT_BOTTOM:
            return cy, i

        if i % 2 == 0:
            c.setFillColor(WHITE)
        else:
            c.setFillColor(LIGHT_BG)
        c.rect(x, cy - row_h, table_w, row_h, fill=1, stroke=0)

        c.setStrokeColor(LIGHT_GRAY)
        c.setLineWidth(0.5)
        c.line(x, cy - row_h, x + table_w, cy - row_h)

        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(severity_colors.get(severity, BODY_TEXT))
        c.drawString(x + 8, cy - 18, severity)

        p.drawOn(c, x + col1_w + 8, cy - row_h + 8)
        cy -= row_h

    return cy, len(findings)


def draw_numbered_list(c, y, items, x_offset=MARGIN, max_width=None):
    if max_width is None:
        max_width = PAGE_W - 2 * MARGIN - 30

    for i, item in enumerate(items):
        style = ParagraphStyle(
            'listitem', fontName='Helvetica', fontSize=9.5, leading=13, textColor=BODY_TEXT,
        )
        p = Paragraph(f"<b>{i + 1}.</b> {item}", style)
        w, h = p.wrap(max_width, 500)

        if y - h < CONTENT_BOTTOM:
            return y, i

        p.drawOn(c, x_offset + 20, y - h)
        y -= h + 6

    return y, len(items)


def draw_competitor_table(c, y, competitors, headers):
    table_w = PAGE_W - 2 * MARGIN
    num_cols = len(headers)
    col1_w = 80
    remaining = table_w - col1_w
    col_widths = [col1_w] + [remaining / (num_cols - 1)] * (num_cols - 1)

    x = MARGIN
    header_h = 36

    c.setFillColor(NAVY)
    c.rect(x, y - header_h, table_w, header_h, fill=1, stroke=0)
    c.setFont("Helvetica-Bold", 8.5)
    c.setFillColor(WHITE)
    cx = x
    for i, h in enumerate(headers):
        c.drawString(cx + 6, y - header_h + 12, h)
        cx += col_widths[i]

    cy = y - header_h

    for ri, row_data in enumerate(competitors):
        max_h = 28
        for ci, cell in enumerate(row_data):
            est_lines = max(1, len(str(cell)) // int(col_widths[ci] / 5))
            cell_h = est_lines * 12 + 14
            max_h = max(max_h, cell_h)
        row_h = min(max_h, 65)

        if cy - row_h < CONTENT_BOTTOM:
            return cy, ri

        if ri % 2 == 0:
            c.setFillColor(WHITE)
        else:
            c.setFillColor(LIGHT_BG)
        c.rect(x, cy - row_h, table_w, row_h, fill=1, stroke=0)

        c.setStrokeColor(LIGHT_GRAY)
        c.setLineWidth(0.5)
        c.line(x, cy - row_h, x + table_w, cy - row_h)

        cx = x
        for ci, cell in enumerate(row_data):
            style = ParagraphStyle(
                'cell', fontName='Helvetica-Bold' if ci == 0 else 'Helvetica',
                fontSize=8.5, leading=11, textColor=NAVY if ci == 0 else BODY_TEXT
            )
            p = Paragraph(str(cell), style)
            w, h = p.wrap(col_widths[ci] - 12, row_h - 4)
            p.drawOn(c, cx + 6, cy - row_h + max(4, (row_h - h) / 2))
            cx += col_widths[ci]

        cy -= row_h

    return cy, len(competitors)


def draw_keyword_table(c, y, keywords, headers, col_widths, start_idx=0):
    """Draw a keyword opportunity table. Each keyword row is [keyword, intent/angle, opportunity/note]."""
    table_w = sum(col_widths)
    x = MARGIN
    header_h = 28

    opportunity_colors = {
        "HIGH": COLOR_EXCELLENT,
        "MEDIUM": COLOR_AVERAGE,
        "LOW": MED_GRAY,
    }

    if start_idx == 0:
        c.setFillColor(NAVY)
        c.rect(x, y - header_h, table_w, header_h, fill=1, stroke=0)
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(WHITE)
        hx = x
        for i, h in enumerate(headers):
            c.drawString(hx + 6, y - header_h + 9, h)
            hx += col_widths[i]
        cy = y - header_h
    else:
        cy = y

    for i in range(start_idx, len(keywords)):
        row = keywords[i]
        # Measure all cells to determine row height
        max_h = 28
        paragraphs = []
        for ci, cell in enumerate(row):
            style = ParagraphStyle(
                f'kwcell{ci}', fontName='Helvetica-Bold' if ci == 0 else 'Helvetica',
                fontSize=9, leading=12, textColor=NAVY if ci == 0 else BODY_TEXT
            )
            p = Paragraph(str(cell), style)
            w, h = p.wrap(col_widths[ci] - 12, 500)
            max_h = max(max_h, h + 14)
            paragraphs.append((p, w, h))
        row_h = min(max_h, 65)

        if cy - row_h < CONTENT_BOTTOM:
            return cy, i

        if i % 2 == 0:
            c.setFillColor(WHITE)
        else:
            c.setFillColor(LIGHT_BG)
        c.rect(x, cy - row_h, table_w, row_h, fill=1, stroke=0)
        c.setStrokeColor(LIGHT_GRAY)
        c.setLineWidth(0.5)
        c.line(x, cy - row_h, x + table_w, cy - row_h)

        # Draw cells
        cx = x
        for ci, (p, pw, ph) in enumerate(paragraphs):
            # Color opportunity tags (last column) based on HIGH/MEDIUM/LOW prefix
            if ci == len(row) - 1:
                cell_text = str(row[ci]).upper()
                for tag, color in opportunity_colors.items():
                    if cell_text.startswith(tag):
                        style = ParagraphStyle(
                            f'kwop{ci}', fontName='Helvetica-Bold',
                            fontSize=9, leading=12, textColor=color
                        )
                        p = Paragraph(str(row[ci]), style)
                        p.wrap(col_widths[ci] - 12, 500)
                        break
            p.drawOn(c, cx + 6, cy - row_h + max(4, (row_h - ph) / 2))
            cx += col_widths[ci]

        cy -= row_h

    return cy, len(keywords)


def draw_simple_table(c, y, rows, headers, col_widths, start_idx=0, severity_col=None):
    """Generic two/three-column table with navy header, alternating row bg, wrapping cells.
    If severity_col is set (int index), that column's cell color is driven by the value
    ("Critical"/"High"/"Medium"/"Low"/"Good"/"OK"/"Missing"/"Yes"/"No")."""
    table_w = sum(col_widths)
    x = MARGIN
    header_h = 26

    severity_colors = {
        "CRITICAL": COLOR_CRITICAL, "HIGH": COLOR_BELOW, "MEDIUM": COLOR_AVERAGE,
        "LOW": COLOR_GOOD, "GOOD": COLOR_EXCELLENT, "OK": COLOR_EXCELLENT,
        "YES": COLOR_EXCELLENT, "✅": COLOR_EXCELLENT,
        "MISSING": COLOR_CRITICAL, "NO": COLOR_CRITICAL, "❌": COLOR_CRITICAL,
        "N/A": MED_GRAY,
    }

    if start_idx == 0:
        c.setFillColor(NAVY)
        c.rect(x, y - header_h, table_w, header_h, fill=1, stroke=0)
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(WHITE)
        hx = x
        for i, h in enumerate(headers):
            c.drawString(hx + 6, y - header_h + 9, h)
            hx += col_widths[i]
        cy = y - header_h
    else:
        cy = y

    for i in range(start_idx, len(rows)):
        row = rows[i]
        max_h = 24
        paragraphs = []
        for ci, cell in enumerate(row):
            is_first = ci == 0
            style = ParagraphStyle(
                f'stcell{ci}', fontName='Helvetica-Bold' if is_first else 'Helvetica',
                fontSize=8.5, leading=11, textColor=NAVY if is_first else BODY_TEXT
            )
            p = Paragraph(str(cell), style)
            w, h = p.wrap(col_widths[ci] - 12, 500)
            max_h = max(max_h, h + 12)
            paragraphs.append((p, w, h))
        row_h = min(max_h, 75)

        if cy - row_h < CONTENT_BOTTOM:
            return cy, i

        if i % 2 == 0:
            c.setFillColor(WHITE)
        else:
            c.setFillColor(LIGHT_BG)
        c.rect(x, cy - row_h, table_w, row_h, fill=1, stroke=0)
        c.setStrokeColor(LIGHT_GRAY)
        c.setLineWidth(0.5)
        c.line(x, cy - row_h, x + table_w, cy - row_h)

        cx = x
        for ci, (p, pw, ph) in enumerate(paragraphs):
            if severity_col is not None and ci == severity_col:
                token = str(row[ci]).strip().upper().split()[0] if str(row[ci]).strip() else ""
                color = severity_colors.get(token)
                if color:
                    style = ParagraphStyle(
                        f'stsev{ci}', fontName='Helvetica-Bold',
                        fontSize=8.5, leading=11, textColor=color
                    )
                    p = Paragraph(str(row[ci]), style)
                    p.wrap(col_widths[ci] - 12, 500)
            p.drawOn(c, cx + 6, cy - row_h + max(4, (row_h - ph) / 2))
            cx += col_widths[ci]

        cy -= row_h

    return cy, len(rows)


def draw_section_title(c, y, title, underline_width=280):
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(NAVY)
    c.drawString(MARGIN, y, title)
    c.setStrokeColor(GOLD)
    c.setLineWidth(2)
    c.line(MARGIN, y - 6, MARGIN + underline_width, y - 6)
    return y - 0.35 * inch


def draw_subhead(c, y, text):
    c.setFont("Helvetica-Bold", 13)
    c.setFillColor(NAVY)
    c.drawString(MARGIN, y, text)
    return y - 0.2 * inch


def draw_body_paragraph(c, y, text, italic=False, size=10):
    font = 'Helvetica-Oblique' if italic else 'Helvetica'
    color = MED_GRAY if italic else BODY_TEXT
    style = ParagraphStyle('body', fontName=font, fontSize=size, leading=size + 4, textColor=color)
    p = Paragraph(text, style)
    w, h = p.wrap(PAGE_W - 2 * MARGIN, 400)
    p.drawOn(c, MARGIN, y - h)
    return y - h - 0.1 * inch


def draw_bullet_list(c, y, items, max_width=None):
    if max_width is None:
        max_width = PAGE_W - 2 * MARGIN - 20
    style = ParagraphStyle('bullet', fontName='Helvetica', fontSize=10, leading=14, textColor=BODY_TEXT)
    for item in items:
        p = Paragraph(item, style)
        w, h = p.wrap(max_width, 400)
        if y - h < CONTENT_BOTTOM:
            return y, False
        c.setFillColor(GOLD)
        c.circle(MARGIN + 5, y - 6, 2.5, fill=1, stroke=0)
        p.drawOn(c, MARGIN + 16, y - h)
        y -= h + 6
    return y, True


def render_seo_deep_dive(c, data, report_title, audit_date, page_num):
    """Render the SEO Deep Dive block of pages. Returns updated page_num.
    Skips entirely if data['seo_deep_dive'] is absent."""
    seo = data.get('seo_deep_dive')
    if not seo:
        return page_num

    # ── Page: SEO — What's Working ──────────────────────────────────
    whats_working = seo.get('whats_working')
    if whats_working:
        draw_page_header(c, report_title)
        y = draw_section_title(c, CONTENT_TOP, "SEO — What's Working")
        y = draw_body_paragraph(c, y,
            "Before we dig into what's broken, here is what is already working. "
            "Every signal below is verified from live data and is a foundation the rest of the plan builds on.",
            italic=True)
        y, _ = draw_simple_table(
            c, y - 0.1 * inch, whats_working,
            headers=["Signal", "Detail"],
            col_widths=[170, PAGE_W - 2 * MARGIN - 170])
        draw_page_footer(c, page_num, audit_date)
        c.showPage()
        page_num += 1

    # ── Page: Crawlability & Technical SEO ──────────────────────────
    crawl = seo.get('crawlability')
    technical = seo.get('technical')
    if crawl or technical:
        draw_page_header(c, report_title)
        y = draw_section_title(c, CONTENT_TOP, "SEO — Crawlability & Technical", underline_width=320)

        if crawl:
            y = draw_subhead(c, y, "Crawlability & Indexability")
            y, _ = draw_simple_table(
                c, y, crawl,
                headers=["Check", "Result", "Severity"],
                col_widths=[160, PAGE_W - 2 * MARGIN - 260, 100],
                severity_col=2)
            y -= 0.2 * inch

        if technical and y - 0.5 * inch > CONTENT_BOTTOM:
            y = draw_subhead(c, y, "Technical SEO")
            y, _ = draw_simple_table(
                c, y, technical,
                headers=["Area", "Finding"],
                col_widths=[160, PAGE_W - 2 * MARGIN - 160])

        draw_page_footer(c, page_num, audit_date)
        c.showPage()
        page_num += 1

        # Overflow if technical was too long for one page
        if technical and y - 0.5 * inch <= CONTENT_BOTTOM:
            draw_page_header(c, report_title)
            y = draw_section_title(c, CONTENT_TOP, "SEO — Technical (continued)", underline_width=300)
            y, _ = draw_simple_table(
                c, y, technical,
                headers=["Area", "Finding"],
                col_widths=[160, PAGE_W - 2 * MARGIN - 160])
            draw_page_footer(c, page_num, audit_date)
            c.showPage()
            page_num += 1

    # ── Page: On-Page SEO ───────────────────────────────────────────
    on_page = seo.get('on_page')
    if on_page:
        draw_page_header(c, report_title)
        y = draw_section_title(c, CONTENT_TOP, "SEO — On-Page SEO", underline_width=260)
        y = draw_body_paragraph(c, y,
            "Per-element review of what the live page delivers to search engines today.",
            italic=True)
        y, done = draw_simple_table(
            c, y - 0.1 * inch, on_page,
            headers=["Element", "Current value", "Issue"],
            col_widths=[120, 200, PAGE_W - 2 * MARGIN - 320])
        draw_page_footer(c, page_num, audit_date)
        c.showPage()
        page_num += 1
        while done < len(on_page):
            draw_page_header(c, report_title)
            y = draw_section_title(c, CONTENT_TOP, "SEO — On-Page (continued)", underline_width=280)
            y, done = draw_simple_table(
                c, y, on_page,
                headers=["Element", "Current value", "Issue"],
                col_widths=[120, 200, PAGE_W - 2 * MARGIN - 320],
                start_idx=done)
            draw_page_footer(c, page_num, audit_date)
            c.showPage()
            page_num += 1

    # ── Page: Content Quality & Depth ───────────────────────────────
    content_depth = seo.get('content_depth')
    if content_depth:
        draw_page_header(c, report_title)
        y = draw_section_title(c, CONTENT_TOP, "SEO — Content Quality & Depth", underline_width=320)
        y, _ = draw_bullet_list(c, y, content_depth)
        draw_page_footer(c, page_num, audit_date)
        c.showPage()
        page_num += 1

    # ── Page: Local SEO ─────────────────────────────────────────────
    local = seo.get('local_seo') or {}
    if local:
        draw_page_header(c, report_title)
        y = draw_section_title(c, CONTENT_TOP, "SEO — Local SEO", underline_width=240)

        if local.get('gbp'):
            y = draw_subhead(c, y, "Google Business Profile")
            y, _ = draw_simple_table(
                c, y, local['gbp'],
                headers=["Field", "Status", "Action"],
                col_widths=[130, 200, PAGE_W - 2 * MARGIN - 330])
            y -= 0.15 * inch

        if local.get('nap') and y - 0.5 * inch > CONTENT_BOTTOM:
            y = draw_subhead(c, y, "NAP Consistency (name · address · phone · hours)")
            y, _ = draw_simple_table(
                c, y, local['nap'],
                headers=["Source", "Name", "Address", "Phone", "Hours"],
                col_widths=[100, 110, 140, 70, (PAGE_W - 2 * MARGIN - 420)])

        draw_page_footer(c, page_num, audit_date)
        c.showPage()
        page_num += 1

        # Page: Directories + Reviews summary
        if local.get('directories') or local.get('reviews_summary'):
            draw_page_header(c, report_title)
            y = draw_section_title(c, CONTENT_TOP, "SEO — Local SEO (continued)", underline_width=320)

            if local.get('directories'):
                y = draw_subhead(c, y, "Directory Presence")
                y, _ = draw_simple_table(
                    c, y, local['directories'],
                    headers=["Directory", "Listed", "Action"],
                    col_widths=[160, 120, PAGE_W - 2 * MARGIN - 280],
                    severity_col=1)
                y -= 0.2 * inch

            if local.get('reviews_summary') and y - 0.5 * inch > CONTENT_BOTTOM:
                y = draw_subhead(c, y, "Reviews Summary")
                y = draw_body_paragraph(c, y, local['reviews_summary'])

            draw_page_footer(c, page_num, audit_date)
            c.showPage()
            page_num += 1

    # ── Page: Backlinks + AI Search Visibility ──────────────────────
    backlinks = seo.get('backlinks')
    ai_vis = seo.get('ai_visibility')
    if backlinks or ai_vis:
        draw_page_header(c, report_title)
        y = draw_section_title(c, CONTENT_TOP, "SEO — Backlinks & AI Search Visibility", underline_width=400)

        if backlinks:
            y = draw_subhead(c, y, "Backlink Profile & Domain Authority")
            if isinstance(backlinks, list):
                y, _ = draw_bullet_list(c, y, backlinks)
            else:
                y = draw_body_paragraph(c, y, backlinks)
            y -= 0.15 * inch

        if ai_vis and y - 0.5 * inch > CONTENT_BOTTOM:
            y = draw_subhead(c, y, "AI Search Visibility (AEO / LLM Citations)")
            if isinstance(ai_vis, list) and ai_vis and isinstance(ai_vis[0], list):
                y, _ = draw_simple_table(
                    c, y, ai_vis,
                    headers=["Signal", "Current state"],
                    col_widths=[200, PAGE_W - 2 * MARGIN - 200])
            else:
                y, _ = draw_bullet_list(c, y, ai_vis)

        draw_page_footer(c, page_num, audit_date)
        c.showPage()
        page_num += 1

    # ── Page: 90-Day Ranking Projections ────────────────────────────
    projections = seo.get('ranking_projections')
    if projections:
        draw_page_header(c, report_title)
        y = draw_section_title(c, CONTENT_TOP, "SEO — 90-Day Ranking Projections", underline_width=360)
        y = draw_body_paragraph(c, y,
            "Directional estimates based on typical outcomes when a business with a strong Google Business Profile "
            "ships a real website plus local SEO. Actual results depend on implementation speed and SERP competition.",
            italic=True)
        if isinstance(projections, list) and projections and isinstance(projections[0], list):
            y, _ = draw_simple_table(
                c, y - 0.1 * inch, projections,
                headers=["Target", "Current", "90-Day Projection"],
                col_widths=[250, 150, PAGE_W - 2 * MARGIN - 400])
        else:
            y, _ = draw_bullet_list(c, y, projections)
        draw_page_footer(c, page_num, audit_date)
        c.showPage()
        page_num += 1

    return page_num


def draw_score_legend(c, y):
    c.setFont("Helvetica", 8)
    legend_items = [
        ("85-100 Excellent", COLOR_EXCELLENT),
        ("70-84 Good", COLOR_GOOD),
        ("55-69 Average", COLOR_AVERAGE),
        ("40-54 Below Average", COLOR_BELOW),
        ("0-39 Critical", COLOR_CRITICAL),
    ]
    prefix = "Score interpretation: "
    c.setFillColor(MED_GRAY)
    c.drawString(MARGIN + 40, y, prefix)
    lx = MARGIN + 40 + c.stringWidth(prefix, "Helvetica", 8)
    for text, color in legend_items:
        c.setFillColor(color)
        c.drawString(lx, y, text)
        lx += c.stringWidth(text, "Helvetica", 8)
        c.setFillColor(MED_GRAY)
        c.drawString(lx, y, "  |  ")
        lx += c.stringWidth("  |  ", "Helvetica", 8)


# ── Build the PDF ────────────────────────────────────────────────────

def build_report(data, output_path):
    c = canvas.Canvas(output_path, pagesize=letter)
    c.setTitle(f"Marketing Audit Report - {data['client_name']}")
    c.setAuthor("Nova Studios NJ")

    report_type = data.get('report_type', 'MARKETING AUDIT')
    audit_date = data.get('audit_date', '')
    report_title = f"{report_type} — {data['client_name']}"

    page_num = 0  # Cover page is unnumbered

    # ═══════════════════════════════════════════════
    # PAGE 1 — COVER (full navy background)
    # ═══════════════════════════════════════════════

    # Full navy background
    c.setFillColor(NAVY)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

    # Gold accent bar at very top
    c.setFillColor(GOLD)
    c.rect(0, PAGE_H - 8, PAGE_W, 8, fill=1, stroke=0)

    # Report type label
    cover_y = PAGE_H - 2.2 * inch
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(GOLD)
    c.drawString(MARGIN, cover_y, report_type.upper())

    # Client name (large white)
    c.setFont("Helvetica-Bold", 32)
    c.setFillColor(WHITE)
    # Use Paragraph for word wrapping on long names
    name_style = ParagraphStyle('covername', fontName='Helvetica-Bold', fontSize=32,
                                leading=38, textColor=WHITE)
    name_p = Paragraph(data['client_name'], name_style)
    nw, nh = name_p.wrap(PAGE_W - 2 * MARGIN, 200)
    name_p.drawOn(c, MARGIN, cover_y - 0.3 * inch - nh)
    name_bottom = cover_y - 0.3 * inch - nh

    # Gold divider line
    c.setStrokeColor(GOLD)
    c.setLineWidth(1.5)
    div_y = name_bottom - 0.3 * inch
    c.line(MARGIN, div_y, PAGE_W - MARGIN, div_y)

    # Client info below divider
    info_y = div_y - 0.35 * inch
    c.setFont("Helvetica", 12)
    c.setFillColor(HexColor("#B0BEC5"))  # Light blue-gray on navy
    c.drawString(MARGIN, info_y, data['client_url'])
    client_address = data.get('client_address', '')
    if client_address:
        c.drawString(MARGIN, info_y - 0.25 * inch, client_address)
        info_y -= 0.25 * inch

    # Prepared by
    prep_y = info_y - 0.55 * inch
    c.setFont("Helvetica-Bold", 11)
    c.setFillColor(GOLD)
    c.drawString(MARGIN, prep_y, "Prepared by Nova Studios NJ")
    c.setFont("Helvetica", 10)
    c.setFillColor(HexColor("#B0BEC5"))
    c.drawString(MARGIN, prep_y - 0.22 * inch,
                 f"{audit_date}  |  novastudiosnj.com  |  (856) 822-0381")

    # Gold accent bar at bottom
    c.setFillColor(GOLD)
    c.rect(0, 0, PAGE_W, 8, fill=1, stroke=0)

    c.showPage()
    page_num = 1

    # ═══════════════════════════════════════════════
    # PAGE 2 — EXECUTIVE SUMMARY + GAUGE
    # ═══════════════════════════════════════════════

    draw_page_header(c, report_title)

    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(NAVY)
    c.drawString(MARGIN, CONTENT_TOP, "Executive Summary")

    # Gold underline
    c.setStrokeColor(GOLD)
    c.setLineWidth(2)
    c.line(MARGIN, CONTENT_TOP - 6, MARGIN + 200, CONTENT_TOP - 6)

    # Gauge
    gauge_cx = PAGE_W / 2
    gauge_cy = CONTENT_TOP - 1.8 * inch
    draw_gauge(c, gauge_cx, gauge_cy, 100, data['overall_score'])

    # Grade below gauge
    c.setFont("Helvetica-Bold", 18)
    _, grade_color = score_status(data['overall_score'])
    c.setFillColor(grade_color)
    c.drawCentredString(gauge_cx, gauge_cy - 80, f"Grade: {data['grade']}")
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(grade_color)
    c.drawCentredString(gauge_cx, gauge_cy - 100, data['grade_label'])

    # Executive summary text
    summary_y = gauge_cy - 130
    style = ParagraphStyle('exec', fontName='Helvetica', fontSize=10, leading=14.5,
                           textColor=BODY_TEXT, alignment=TA_JUSTIFY)
    p = Paragraph(data['executive_summary'].replace("\n\n", "<br/><br/>"), style)
    w, h = p.wrap(PAGE_W - 2 * MARGIN, 400)
    p.drawOn(c, MARGIN, summary_y - h)

    draw_page_footer(c, page_num, audit_date)
    c.showPage()
    page_num += 1

    # ═══════════════════════════════════════════════
    # PAGE — SCORE BREAKDOWN
    # ═══════════════════════════════════════════════

    draw_page_header(c, report_title)

    categories = [tuple(cat) for cat in data['categories']]

    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(NAVY)
    c.drawString(MARGIN, CONTENT_TOP, "Score Breakdown")
    c.setStrokeColor(GOLD)
    c.setLineWidth(2)
    c.line(MARGIN, CONTENT_TOP - 6, MARGIN + 170, CONTENT_TOP - 6)

    bar_y = CONTENT_TOP - 0.6 * inch
    end_y = draw_bar_chart(c, bar_y, categories)

    # Score table
    table_y = end_y - 30
    headers = ["Category", "Score", "Weight", "Status"]
    rows = []
    for name, score, weight in categories:
        status, _ = score_status(score)
        rows.append([name, f"{score}/100", f"{weight}%", status])
    rows.append(["OVERALL", f"{data['overall_score']}/100", "100%", data['grade_label']])

    col_widths = [210, 80, 70, 120]
    table_w = sum(col_widths)
    x = MARGIN
    header_h = 28
    row_h = 30

    c.setFillColor(NAVY)
    c.rect(x, table_y - header_h, table_w, header_h, fill=1, stroke=0)
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(WHITE)
    cx = x
    for i, h in enumerate(headers):
        c.drawString(cx + 8, table_y - header_h + 9, h)
        cx += col_widths[i]

    cy = table_y - header_h
    for ri, row in enumerate(rows):
        ry = cy - row_h
        is_last = ri == len(rows) - 1

        if ri % 2 == 0:
            c.setFillColor(WHITE)
        else:
            c.setFillColor(LIGHT_BG)
        if is_last:
            c.setFillColor(HexColor("#F0F4F8"))
        c.rect(x, ry, table_w, row_h, fill=1, stroke=0)

        c.setStrokeColor(LIGHT_GRAY)
        c.setLineWidth(0.5)
        c.line(x, ry, x + table_w, ry)

        cx = x
        for ci, cell in enumerate(row):
            if ci == 0:
                font = "Helvetica-Bold" if is_last else "Helvetica"
                c.setFont(font, 9)
                c.setFillColor(NAVY if is_last else BODY_TEXT)
            elif ci == 1:
                c.setFont("Helvetica-Bold", 9)
                try:
                    num = int(str(cell).split("/")[0])
                    _, sc = score_status(num)
                    c.setFillColor(sc)
                except:
                    c.setFillColor(BODY_TEXT)
            elif ci == 2:
                c.setFont("Helvetica-Bold" if is_last else "Helvetica", 9)
                c.setFillColor(NAVY if is_last else BODY_TEXT)
            elif ci == 3:
                mapping = {"Excellent": 90, "Good": 75, "Average": 60, "Below Average": 45, "Critical": 30}
                _, sc = score_status(mapping.get(cell, 50))
                c.setFont("Helvetica-Bold" if is_last else "Helvetica", 9)
                c.setFillColor(sc)
            c.drawString(cx + 8, ry + 10, str(cell))
            cx += col_widths[ci]
        cy -= row_h

    draw_score_legend(c, cy - 30)

    draw_page_footer(c, page_num, audit_date)
    c.showPage()
    page_num += 1

    # ═══════════════════════════════════════════════
    # PAGE — KEY FINDINGS
    # ═══════════════════════════════════════════════

    key_findings = [tuple(f) for f in data['key_findings']]

    draw_page_header(c, report_title)
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(NAVY)
    c.drawString(MARGIN, CONTENT_TOP, "Key Findings")
    c.setStrokeColor(GOLD)
    c.setLineWidth(2)
    c.line(MARGIN, CONTENT_TOP - 6, MARGIN + 130, CONTENT_TOP - 6)

    findings_y = CONTENT_TOP - 0.25 * inch
    end_y, processed = draw_findings_table(c, findings_y, key_findings, 0)

    draw_page_footer(c, page_num, audit_date)
    c.showPage()
    page_num += 1

    while processed < len(key_findings):
        draw_page_header(c, report_title)
        c.setFont("Helvetica-Bold", 18)
        c.setFillColor(NAVY)
        c.drawString(MARGIN, CONTENT_TOP, "Key Findings (continued)")
        findings_y = CONTENT_TOP - 0.25 * inch
        end_y, processed = draw_findings_table(c, findings_y, key_findings, processed)
        draw_page_footer(c, page_num, audit_date)
        c.showPage()
        page_num += 1

    # ═══════════════════════════════════════════════
    # PAGE — PRIORITIZED ACTION PLAN
    # ═══════════════════════════════════════════════

    draw_page_header(c, report_title)
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(NAVY)
    c.drawString(MARGIN, CONTENT_TOP, "Prioritized Action Plan")
    c.setStrokeColor(GOLD)
    c.setLineWidth(2)
    c.line(MARGIN, CONTENT_TOP - 6, MARGIN + 220, CONTENT_TOP - 6)

    c.setFont("Helvetica-Bold", 15)
    c.setFillColor(NAVY)
    c.drawString(MARGIN, CONTENT_TOP - 0.45 * inch, "Quick Wins (This Week)")

    y = CONTENT_TOP - 0.65 * inch
    y, done = draw_numbered_list(c, y, data['quick_wins'])

    med_done = 0
    if y > CONTENT_BOTTOM + 2 * inch:
        y -= 20
        c.setFont("Helvetica-Bold", 15)
        c.setFillColor(NAVY)
        c.drawString(MARGIN, y, "Medium-Term (This Month)")
        y -= 20
        y, med_done = draw_numbered_list(c, y, data['medium_term'])

    draw_page_footer(c, page_num, audit_date)
    c.showPage()
    page_num += 1

    # Continue action plan if needed
    if med_done < len(data['medium_term']) or True:
        draw_page_header(c, report_title)
        start_y = CONTENT_TOP

        if med_done < len(data['medium_term']):
            c.setFont("Helvetica-Bold", 15)
            c.setFillColor(NAVY)
            c.drawString(MARGIN, start_y, "Medium-Term (continued)")
            start_y -= 20
            start_y, _ = draw_numbered_list(c, start_y, data['medium_term'][med_done:])
            start_y -= 20

        if start_y > CONTENT_BOTTOM + 2 * inch:
            c.setFont("Helvetica-Bold", 15)
            c.setFillColor(NAVY)
            c.drawString(MARGIN, start_y, "Strategic Initiatives (This Quarter)")
            start_y -= 20
            start_y, strat_done = draw_numbered_list(c, start_y, data['strategic'])
        else:
            strat_done = 0

        draw_page_footer(c, page_num, audit_date)
        c.showPage()
        page_num += 1

        if strat_done < len(data['strategic']):
            draw_page_header(c, report_title)
            start_y = CONTENT_TOP
            c.setFont("Helvetica-Bold", 15)
            c.setFillColor(NAVY)
            c.drawString(MARGIN, start_y, "Strategic Initiatives (continued)")
            start_y -= 20
            start_y, _ = draw_numbered_list(c, start_y, data['strategic'][strat_done:])
            draw_page_footer(c, page_num, audit_date)
            c.showPage()
            page_num += 1

    # ═══════════════════════════════════════════════
    # PAGE — REVENUE IMPACT
    # ═══════════════════════════════════════════════

    draw_page_header(c, report_title)
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(NAVY)
    c.drawString(MARGIN, CONTENT_TOP, "Revenue Impact Summary")
    c.setStrokeColor(GOLD)
    c.setLineWidth(2)
    c.line(MARGIN, CONTENT_TOP - 6, MARGIN + 230, CONTENT_TOP - 6)

    rev_headers = ["Recommendation", "Est. Monthly Impact", "Confidence", "Timeline"]
    rev_col_widths = [230, 110, 75, 85]
    rev_table_w = sum(rev_col_widths)
    rx = MARGIN
    rev_header_h = 28
    rev_row_h = 36

    ty = CONTENT_TOP - 0.35 * inch

    c.setFillColor(NAVY)
    c.rect(rx, ty - rev_header_h, rev_table_w, rev_header_h, fill=1, stroke=0)
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(WHITE)
    rcx = rx
    for i, h in enumerate(rev_headers):
        c.drawString(rcx + 6, ty - rev_header_h + 9, h)
        rcx += rev_col_widths[i]

    rcy = ty - rev_header_h
    revenue_rows = [tuple(r) for r in data['revenue_rows']]
    for ri, row in enumerate(revenue_rows):
        ry = rcy - rev_row_h
        if ri % 2 == 0:
            c.setFillColor(WHITE)
        else:
            c.setFillColor(LIGHT_BG)
        c.rect(rx, ry, rev_table_w, rev_row_h, fill=1, stroke=0)
        c.setStrokeColor(LIGHT_GRAY)
        c.setLineWidth(0.5)
        c.line(rx, ry, rx + rev_table_w, ry)

        rcx = rx
        for ci, cell in enumerate(row):
            if ci == 0:
                style = ParagraphStyle('rcell', fontName='Helvetica', fontSize=8.5,
                                       leading=11, textColor=BODY_TEXT)
                p = Paragraph(str(cell), style)
                w, h = p.wrap(rev_col_widths[ci] - 12, rev_row_h - 4)
                p.drawOn(c, rcx + 6, ry + max(4, (rev_row_h - h) / 2))
            elif ci == 2:
                conf_colors = {"High": COLOR_EXCELLENT, "Medium": COLOR_AVERAGE, "Low": MED_GRAY}
                c.setFont("Helvetica-Bold", 8.5)
                c.setFillColor(conf_colors.get(cell, BODY_TEXT))
                c.drawString(rcx + 6, ry + 12, str(cell))
            else:
                c.setFont("Helvetica", 8.5)
                c.setFillColor(BODY_TEXT)
                c.drawString(rcx + 6, ry + 12, str(cell))
            rcx += rev_col_widths[ci]
        rcy -= rev_row_h

    # Total row
    total_ry = rcy - rev_row_h
    c.setFillColor(HexColor("#F0F4F8"))
    c.rect(rx, total_ry, rev_table_w, rev_row_h, fill=1, stroke=0)
    c.setStrokeColor(LIGHT_GRAY)
    c.line(rx, total_ry, rx + rev_table_w, total_ry)

    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(NAVY)
    c.drawString(rx + 6, total_ry + 12, "Total Potential")
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(COLOR_EXCELLENT)
    c.drawString(rx + rev_col_widths[0] + 6, total_ry + 12, data['revenue_total'])

    # How We Calculate These Numbers
    calc_y = total_ry - 30
    c.setFont("Helvetica-Bold", 13)
    c.setFillColor(NAVY)
    c.drawString(MARGIN, calc_y, "How We Calculate These Numbers")
    calc_y -= 8

    calc_box_x = MARGIN
    calc_box_w = PAGE_W - 2 * MARGIN

    style = ParagraphStyle('calc_body', fontName='Helvetica', fontSize=8.5,
                           leading=12, textColor=BODY_TEXT, alignment=TA_JUSTIFY)
    p = Paragraph(data['revenue_methodology'], style)
    w, h = p.wrap(calc_box_w - 24, 400)

    box_top = calc_y - 4
    box_h = h + 20
    c.setFillColor(LIGHT_BG)
    c.roundRect(calc_box_x, box_top - box_h, calc_box_w, box_h, 4, fill=1, stroke=0)
    c.setFillColor(GOLD)
    c.rect(calc_box_x, box_top - box_h, 3, box_h, fill=1, stroke=0)
    p.drawOn(c, calc_box_x + 14, box_top - box_h + 10)

    draw_page_footer(c, page_num, audit_date)
    c.showPage()
    page_num += 1

    # ═══════════════════════════════════════════════
    # PAGE — COMPETITIVE LANDSCAPE
    # ═══════════════════════════════════════════════

    if data.get('competitors'):
        draw_page_header(c, report_title)
        c.setFont("Helvetica-Bold", 22)
        c.setFillColor(NAVY)
        c.drawString(MARGIN, CONTENT_TOP, "Competitive Landscape")
        c.setStrokeColor(GOLD)
        c.setLineWidth(2)
        c.line(MARGIN, CONTENT_TOP - 6, MARGIN + 210, CONTENT_TOP - 6)

        competitors = [tuple(r) for r in data['competitors']]
        comp_headers = data.get('competitor_headers',
                               ["Factor", data['client_name'], "Competitor 1", "Competitor 2", "Competitor 3"])

        comp_y = CONTENT_TOP - 0.3 * inch
        end_y, done = draw_competitor_table(c, comp_y, competitors, comp_headers)

        if done < len(competitors):
            draw_page_footer(c, page_num, audit_date)
            c.showPage()
            page_num += 1
            draw_page_header(c, report_title)
            c.setFont("Helvetica-Bold", 18)
            c.setFillColor(NAVY)
            c.drawString(MARGIN, CONTENT_TOP, "Competitive Landscape (continued)")
            comp_y = CONTENT_TOP - 0.3 * inch
            end_y, _ = draw_competitor_table(c, comp_y, competitors[done:], comp_headers)

        draw_page_footer(c, page_num, audit_date)
        c.showPage()
        page_num += 1

    # ═══════════════════════════════════════════════
    # PAGES — SEO DEEP DIVE (optional, skipped if absent)
    # ═══════════════════════════════════════════════

    page_num = render_seo_deep_dive(c, data, report_title, audit_date, page_num)

    # ═══════════════════════════════════════════════
    # PAGE — KEYWORD OPPORTUNITY ANALYSIS
    # ═══════════════════════════════════════════════

    primary_keywords = data.get('primary_keywords')
    longtail_keywords = data.get('longtail_keywords')

    if primary_keywords or longtail_keywords:
        draw_page_header(c, report_title)
        c.setFont("Helvetica-Bold", 22)
        c.setFillColor(NAVY)
        c.drawString(MARGIN, CONTENT_TOP, "Keyword Opportunity Analysis")
        c.setStrokeColor(GOLD)
        c.setLineWidth(2)
        c.line(MARGIN, CONTENT_TOP - 6, MARGIN + 280, CONTENT_TOP - 6)

        kw_y = CONTENT_TOP - 0.35 * inch

        if primary_keywords:
            c.setFont("Helvetica-Bold", 14)
            c.setFillColor(NAVY)
            c.drawString(MARGIN, kw_y, "Primary Target Keywords")
            kw_y -= 0.2 * inch

            pk_headers = ["Keyword", "Intent", "Opportunity"]
            pk_col_widths = [220, 130, PAGE_W - 2 * MARGIN - 350]
            kw_y, pk_done = draw_keyword_table(c, kw_y, primary_keywords, pk_headers, pk_col_widths)

            draw_page_footer(c, page_num, audit_date)
            c.showPage()
            page_num += 1

            # Continue primary keywords if needed
            while pk_done < len(primary_keywords):
                draw_page_header(c, report_title)
                c.setFont("Helvetica-Bold", 18)
                c.setFillColor(NAVY)
                c.drawString(MARGIN, CONTENT_TOP, "Primary Target Keywords (continued)")
                kw_y = CONTENT_TOP - 0.25 * inch
                kw_y, pk_done = draw_keyword_table(c, kw_y, primary_keywords, pk_headers, pk_col_widths, pk_done)
                draw_page_footer(c, page_num, audit_date)
                c.showPage()
                page_num += 1

        if longtail_keywords:
            draw_page_header(c, report_title)
            c.setFont("Helvetica-Bold", 14)
            c.setFillColor(NAVY)
            c.drawString(MARGIN, CONTENT_TOP, "Long-Tail / Content Keywords")
            lt_y = CONTENT_TOP - 0.2 * inch

            lt_headers = ["Keyword", "Content Angle"]
            lt_col_widths = [230, PAGE_W - 2 * MARGIN - 230]
            lt_y, lt_done = draw_keyword_table(c, lt_y, longtail_keywords, lt_headers, lt_col_widths)

            draw_page_footer(c, page_num, audit_date)
            c.showPage()
            page_num += 1

            while lt_done < len(longtail_keywords):
                draw_page_header(c, report_title)
                c.setFont("Helvetica-Bold", 18)
                c.setFillColor(NAVY)
                c.drawString(MARGIN, CONTENT_TOP, "Long-Tail / Content Keywords (continued)")
                lt_y = CONTENT_TOP - 0.25 * inch
                lt_y, lt_done = draw_keyword_table(c, lt_y, longtail_keywords, lt_headers, lt_col_widths, lt_done)
                draw_page_footer(c, page_num, audit_date)
                c.showPage()
                page_num += 1

    # ═══════════════════════════════════════════════
    # PAGE — QUESTION & VOICE SEARCH PHRASES (optional)
    # ═══════════════════════════════════════════════

    question_phrases = data.get('question_phrases')
    if question_phrases:
        draw_page_header(c, report_title)
        c.setFont("Helvetica-Bold", 22)
        c.setFillColor(NAVY)
        c.drawString(MARGIN, CONTENT_TOP, "Question & Voice Search Phrases")
        c.setStrokeColor(GOLD)
        c.setLineWidth(2)
        c.line(MARGIN, CONTENT_TOP - 6, MARGIN + 320, CONTENT_TOP - 6)

        qp_y = CONTENT_TOP - 0.35 * inch
        intro = ("These phrases come from Google's <i>People Also Ask</i> and <i>Related Searches</i> panels, "
                 "plus voice / AI-search patterns. They represent the exact questions real prospects are typing "
                 "and speaking. Content that directly answers them earns AI Overview citations, ChatGPT and "
                 "Perplexity mentions, and featured-snippet placement.")
        qp_y = draw_body_paragraph(c, qp_y, intro, italic=True, size=9)
        qp_y -= 0.05 * inch

        qp_headers = ["Phrase", "Source / Intent", "Recommended Content"]
        qp_col_widths = [220, 140, PAGE_W - 2 * MARGIN - 360]
        qp_y, qp_done = draw_keyword_table(c, qp_y, question_phrases, qp_headers, qp_col_widths)

        draw_page_footer(c, page_num, audit_date)
        c.showPage()
        page_num += 1

        while qp_done < len(question_phrases):
            draw_page_header(c, report_title)
            c.setFont("Helvetica-Bold", 18)
            c.setFillColor(NAVY)
            c.drawString(MARGIN, CONTENT_TOP, "Question & Voice Search Phrases (continued)")
            qp_y = CONTENT_TOP - 0.25 * inch
            qp_y, qp_done = draw_keyword_table(c, qp_y, question_phrases, qp_headers, qp_col_widths, qp_done)
            draw_page_footer(c, page_num, audit_date)
            c.showPage()
            page_num += 1

    # ═══════════════════════════════════════════════
    # PAGE — METHODOLOGY
    # ═══════════════════════════════════════════════

    METHODOLOGY_ROWS = [
        ("Content & Messaging", "25%",
         "Copy quality, value proposition clarity, headline effectiveness, social proof, content depth, brand voice"),
        ("Conversion Optimization", "20%",
         "CTA effectiveness, form friction, visual hierarchy, trust signals, mobile experience, pricing page, funnel architecture"),
        ("SEO & Discoverability", "20%",
         "Title tags, meta descriptions, schema markup, internal linking, sitemap, content architecture, off-site signals"),
        ("Competitive Positioning", "15%",
         "Differentiation clarity, market category definition, pricing strategy, review presence, competitor awareness, geographic positioning"),
        ("Brand & Trust", "10%",
         "Design quality, social proof, founder/team visibility, trust signals, brand consistency, credibility signals"),
        ("Growth & Strategy", "10%",
         "Business model, pricing architecture, growth loops, retention signals, expansion revenue, off-site presence, acquisition channels"),
    ]

    draw_page_header(c, report_title)
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(NAVY)
    c.drawString(MARGIN, CONTENT_TOP, "Methodology")
    c.setStrokeColor(GOLD)
    c.setLineWidth(2)
    c.line(MARGIN, CONTENT_TOP - 6, MARGIN + 120, CONTENT_TOP - 6)

    meth_text = ("This audit evaluates six dimensions of marketing effectiveness using a weighted "
                 "scoring model. Each category is scored 0-100 based on analysis of the live website, "
                 "content quality, technical implementation, competitive landscape, and strategic positioning.")

    style = ParagraphStyle('meth', fontName='Helvetica', fontSize=10, leading=14, textColor=BODY_TEXT)
    p = Paragraph(meth_text, style)
    w, h = p.wrap(PAGE_W - 2 * MARGIN, 100)
    p.drawOn(c, MARGIN, CONTENT_TOP - 0.2 * inch - h)

    meth_y = CONTENT_TOP - 0.3 * inch - h - 10

    meth_headers = ["Category", "Weight", "What It Measures"]
    meth_col_widths = [170, 60, PAGE_W - 2 * MARGIN - 230]
    mx = MARGIN
    meth_header_h = 28
    meth_row_h = 48
    meth_table_w = sum(meth_col_widths)

    c.setFillColor(NAVY)
    c.rect(mx, meth_y - meth_header_h, meth_table_w, meth_header_h, fill=1, stroke=0)
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(WHITE)
    mcx = mx
    for i, h in enumerate(meth_headers):
        c.drawString(mcx + 8, meth_y - meth_header_h + 9, h)
        mcx += meth_col_widths[i]

    mcy = meth_y - meth_header_h
    for ri, (cat, weight, measures) in enumerate(METHODOLOGY_ROWS):
        ry = mcy - meth_row_h

        if ri % 2 == 0:
            c.setFillColor(WHITE)
        else:
            c.setFillColor(LIGHT_BG)
        c.rect(mx, ry, meth_table_w, meth_row_h, fill=1, stroke=0)
        c.setStrokeColor(LIGHT_GRAY)
        c.setLineWidth(0.5)
        c.line(mx, ry, mx + meth_table_w, ry)

        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(NAVY)
        c.drawString(mx + 8, ry + meth_row_h / 2 - 4, cat)

        c.setFont("Helvetica", 9)
        c.setFillColor(BODY_TEXT)
        c.drawString(mx + meth_col_widths[0] + 8, ry + meth_row_h / 2 - 4, weight)

        style = ParagraphStyle('mcell', fontName='Helvetica', fontSize=8.5, leading=11, textColor=BODY_TEXT)
        p = Paragraph(measures, style)
        w, h = p.wrap(meth_col_widths[2] - 16, meth_row_h - 4)
        p.drawOn(c, mx + meth_col_widths[0] + meth_col_widths[1] + 8, ry + max(4, (meth_row_h - h) / 2))

        mcy -= meth_row_h

    draw_score_legend(c, mcy - 25)

    draw_page_footer(c, page_num, audit_date)
    c.showPage()
    page_num += 1

    # ═══════════════════════════════════════════════
    # PAGE — RECOMMENDED PLAN (if provided)
    # ═══════════════════════════════════════════════

    rec_plan = data.get('recommended_plan')
    if rec_plan:
        # Light gray background page
        c.setFillColor(LIGHT_BG)
        c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

        # Gold-bordered box centered on page
        box_w = PAGE_W - 2 * inch
        box_x = inch
        box_h = 3.5 * inch
        box_y = PAGE_H / 2 - box_h / 2 + 0.5 * inch

        # Plan title text
        plan_name = rec_plan.get('name', 'Growth')
        plan_price = rec_plan.get('price', '$1,499/mo')
        title_text = f"RECOMMENDED PLAN: {plan_name.upper()} ({plan_price})"

        # Plan description — measure first
        plan_desc = rec_plan.get('description', '')
        desc_style = ParagraphStyle('plandesc', fontName='Helvetica', fontSize=12,
                                    leading=18, textColor=BODY_TEXT, alignment=TA_CENTER)
        desc_p = Paragraph(plan_desc, desc_style)
        dw, dh = desc_p.wrap(box_w - 1 * inch, 200)

        # Bottom tagline — measure first
        tagline = rec_plan.get('tagline',
                               'Month-to-month. No contracts. Founding member pricing locked in for life.')
        tag_style = ParagraphStyle('plantag', fontName='Helvetica-Bold', fontSize=11,
                                   leading=15, textColor=GOLD, alignment=TA_CENTER)
        tag_p = Paragraph(tagline, tag_style)
        tw, th = tag_p.wrap(box_w - 1 * inch, 60)

        # Dynamically size the box: title (0.6in top pad + 0.3in gap) + desc + gap + tagline + bottom pad
        needed_h = 0.9 * inch + dh + 0.4 * inch + th + 0.5 * inch
        box_h = max(box_h, needed_h)
        box_y = PAGE_H / 2 - box_h / 2 + 0.5 * inch

        # Gold border
        c.setStrokeColor(GOLD)
        c.setLineWidth(2)
        c.roundRect(box_x, box_y, box_w, box_h, 6, fill=0, stroke=1)

        # Plan title
        c.setFont("Helvetica-Bold", 16)
        c.setFillColor(NAVY)
        c.drawCentredString(PAGE_W / 2, box_y + box_h - 0.6 * inch, title_text)

        # Draw description below title
        desc_bottom = box_y + box_h - 0.9 * inch - dh
        desc_p.drawOn(c, box_x + 0.5 * inch, desc_bottom)

        # Draw tagline below description with gap
        tag_y = desc_bottom - 0.3 * inch - th
        tag_y = max(tag_y, box_y + 0.3 * inch)  # safety floor
        tag_p.drawOn(c, box_x + 0.5 * inch, tag_y)

        # Bottom attribution
        c.setStrokeColor(GOLD)
        c.setLineWidth(0.5)
        c.line(MARGIN + 1 * inch, 1.2 * inch, PAGE_W - MARGIN - 1 * inch, 1.2 * inch)

        c.setFont("Helvetica", 10)
        c.setFillColor(MED_GRAY)
        c.drawCentredString(PAGE_W / 2, 0.9 * inch,
                            f"Audit conducted by Nova Studios NJ -- {audit_date}")
        c.setFont("Helvetica", 9)
        c.setFillColor(MED_GRAY)
        c.drawCentredString(PAGE_W / 2, 0.65 * inch,
                            "novastudiosnj.com  |  (856) 822-0381")

        c.showPage()

    c.save()
    print(f"PDF saved to {output_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python build_audit_pdf.py <config.json> <output.pdf>")
        sys.exit(1)

    config_path = sys.argv[1]
    output_path = sys.argv[2]

    with open(config_path, 'r') as f:
        data = json.load(f)

    build_report(data, output_path)
