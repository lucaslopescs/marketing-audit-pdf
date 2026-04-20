---
name: marketing-audit-pdf
description: "Generate a professional, Nova Studios NJ-branded marketing audit PDF report with score gauges, bar charts, color-coded tables, and data visualizations. Use this skill whenever the user wants to turn a marketing audit into a PDF, generate an audit report, create a client-ready audit document, or says anything like 'make the audit a PDF,' 'generate the report,' 'create the PDF,' 'audit PDF,' 'branded report,' or 'client report.' Also use when a marketing audit markdown file exists and needs to be formatted as a deliverable. This skill handles PDF generation only — the audit content should already exist."
---

# Marketing Audit PDF Generator

This skill produces a professional, multi-page PDF report with visual data — a speedometer gauge, color-coded bar charts, severity-coded findings tables, revenue impact tables, and competitor comparison grids. All of these visuals are rendered by a bundled Python script (`build_audit_pdf.py`) that uses the `reportlab` library.

**The visuals cannot be produced any other way.** Do not attempt to generate the PDF with a different method — the gauge graphic, bar chart, and color-coded tables are drawn programmatically by the bundled script. Using any other approach (e.g., writing HTML-to-PDF, using fpdf, or building a PDF from scratch) will produce a plain-text document with none of the visual elements that make this report client-ready.

---

## Data Sources — Marketing Skills Integration

This skill is the **output layer**. The audit data that feeds into the PDF should come from running the relevant marketing skills first. Use these skills to gather and analyze data before generating the PDF:

| Skill | What it provides for the audit |
|-------|-------------------------------|
| **seo-audit** | SEO & Discoverability category scores, technical findings, keyword gaps, on-page issues |
| **copywriting** | Content & Messaging category scores, headline effectiveness, CTA analysis, value prop clarity |
| **ai-seo** | AI search visibility findings, LLM citation gaps, AEO recommendations |
| **marketing-psychology** | Conversion Optimization insights, behavioral friction analysis, persuasion gaps |
| **cold-email** | Outbound strategy assessment for Growth & Strategy scoring |
| **frontend-design** | Brand & Trust category scores, design quality assessment, UX issues |
| **web-design-guidelines** | Accessibility findings, UI compliance issues, mobile experience scoring |

### Typical workflow

1. **Run `seo-audit`** on the client's site → produces SEO findings, scores, and recommendations
2. **Run `copywriting`** review → evaluates messaging, headlines, CTAs, value proposition
3. **Use `marketing-psychology`** → identifies conversion friction and behavioral gaps
4. **Use `web-design-guidelines`** or **`frontend-design`** → assesses design quality and trust signals
5. **Compile** all findings into the JSON config format below
6. **Run this skill** → generates the branded PDF report

You don't need to run every skill for every audit — use whichever are relevant to the client's situation. The JSON schema is flexible enough to accommodate findings from any combination.

---

## Workflow

The entire PDF generation process is: (1) extract audit data into JSON, (2) save the JSON file, (3) run the script. That's it.

### Step 1: Find the script

The script lives inside this skill's directory. To find it, locate the skill folder and look for `scripts/build_audit_pdf.py`. A reliable way:

```bash
SKILL_DIR=$(find / -path "*/skills/marketing-audit-pdf/scripts/build_audit_pdf.py" -type f 2>/dev/null | head -1 | xargs dirname | xargs dirname)
SCRIPT="$SKILL_DIR/scripts/build_audit_pdf.py"
```

Or, if you know the vault/workspace path, the script is at:
```
<vault>/.claude/skills/marketing-audit-pdf/scripts/build_audit_pdf.py
```

### Step 2: Extract audit data into JSON

Read the client's marketing audit (from skill outputs, markdown files in `wiki/clients/`, or uploaded documents) and build a JSON object with this exact shape:

```json
{
  "client_name": "Business Name",
  "client_url": "https://example.com",
  "client_address": "123 Main St, Town, NJ 08000",
  "audit_date": "Month DD, YYYY",
  "report_type": "MARKETING AUDIT",
  "overall_score": 56,
  "grade": "D+",
  "grade_label": "Average",
  "executive_summary": "Two to three paragraphs separated by \\n\\n...",
  "categories": [
    ["Content & Messaging", 62, 25],
    ["Conversion Optimization", 62, 20],
    ["SEO & Discoverability", 62, 20],
    ["Competitive Positioning", 52, 15],
    ["Brand & Trust", 34, 10],
    ["Growth & Strategy", 41, 10]
  ],
  "key_findings": [
    ["Critical", "Description of the finding..."],
    ["High", "Another finding..."],
    ["Medium", "..."],
    ["Low", "..."]
  ],
  "quick_wins": [
    "First quick win action item with full detail.",
    "Second quick win..."
  ],
  "medium_term": [
    "First medium-term recommendation...",
    "Second..."
  ],
  "strategic": [
    "First strategic initiative...",
    "Second..."
  ],
  "revenue_rows": [
    ["Recommendation name", "$X-$Y", "High", "Timeline"],
    ["Another recommendation", "$X-$Y", "Medium", "Timeline"]
  ],
  "revenue_total": "$X-$Y/mo",
  "revenue_methodology": "Explanation with <br/><br/> for paragraph breaks and <b>bold</b> for emphasis.",
  "competitors": [
    ["Type", "Client value", "Comp 1 value", "Comp 2 value", "Comp 3 value"],
    ["Location", "...", "...", "...", "..."],
    ["Pricing", "...", "...", "...", "..."]
  ],
  "competitor_headers": ["Factor", "Client Name", "Competitor 1", "Competitor 2", "Competitor 3"],
  "recommended_plan": {
    "name": "Growth",
    "price": "$1,499/mo",
    "description": "What the plan includes — tailored to the client's biggest gaps.",
    "tagline": "Month-to-month. No contracts. Founding member pricing locked in for life."
  },
  "seo_deep_dive": {
    "whats_working": [
      ["HTTPS", "<b>OK:</b> Valid cert, forced redirect"],
      ["GBP rating", "<b>Good:</b> 4.8★, claimed"]
    ],
    "crawlability": [
      ["robots.txt", "Present, no blocks", "OK"],
      ["sitemap.xml", "404 at /sitemap.xml — create and submit", "Missing"]
    ],
    "technical": [
      ["Core Web Vitals (LCP)", "<b>OK:</b> 2.1s on mobile"],
      ["Schema markup", "<b>Critical:</b> No LocalBusiness schema present"]
    ],
    "on_page": [
      ["Title tags", "'Home | ACME'", "Duplicate across 4 pages — rewrite with unique keyword + geo"],
      ["Meta description", "Missing", "Write a 150-char description per page with CTA"]
    ],
    "content_depth": [
      "Homepage word count under <b>300 words</b> — thin content signal to Google.",
      "No service pages exist for the 3 primary offerings."
    ],
    "local_seo": {
      "gbp": [
        ["GBP claimed", "OK", "Verified owner"],
        ["Phone", "Critical", "Missing — add immediately"]
      ],
      "nap": [
        ["Website", "ACME LLC", "123 Main St, Cherry Hill NJ", "856-555-0100", "9-5 M-F"],
        ["GBP", "ACME LLC", "123 Main St, Cherry Hill NJ", "856-555-0100", "9-5 M-F"]
      ],
      "directories": [
        ["Yelp", "Yes", "Claimed, 4.7★"],
        ["BBB", "No", "Not registered — create"]
      ],
      "reviews_summary": "47 reviews, 4.8★ average. Last review posted 3 months ago. <b>No owner responses</b> on any review in the past 6 months."
    },
    "backlinks": "Domain Authority 12. 23 referring domains, 9 of which are low-quality directory listings. <b>Zero editorial backlinks</b> from local news, chamber of commerce, or industry publications.",
    "ai_visibility": [
      ["ChatGPT citations", "<b>Missing:</b> Competitor X cited instead"],
      ["Perplexity citations", "<b>Partial:</b> Listed but not first result"]
    ],
    "ranking_projections": [
      ["plumber cherry hill nj", "Not ranking", "30d: Page 4 → 60d: Page 2 → <b>90d: Page 1 (pos 6-8)</b>"],
      ["emergency plumber NJ", "Page 7", "30d: Page 3 → 60d: Page 1 (8-10) → <b>90d: Top 5</b>"]
    ]
  },
  "primary_keywords": [
    ["plumber cherry hill nj", "Head / local high-intent", "HIGH — Real service page + schema could land top 10"],
    ["emergency plumber NJ", "Head / intent", "MEDIUM — Competitive but service page opens the lane"]
  ],
  "longtail_keywords": [
    ["how much does a water heater install cost NJ", "Pricing FAQ blog + service page pricing table"],
    ["best plumber in cherry hill for old houses", "Positioning blog targeting the older-home niche"]
  ],
  "question_phrases": [
    ["How much does a plumber cost in NJ?", "People Also Ask — pricing", "Pricing FAQ + cost calculator with NJ averages and ACME ranges"],
    ["Do plumbers work on weekends in Cherry Hill?", "Voice / operational", "Availability page — weekend hours + emergency CTA"]
  ]
}
```

**Required fields:** All fields except `competitors`, `competitor_headers`, `client_address`, `report_type`, `recommended_plan`, `seo_deep_dive`, `primary_keywords`, `longtail_keywords`, and `question_phrases`.

**Optional fields:**
- `client_address` — displayed on cover page below the URL
- `report_type` — defaults to `"MARKETING AUDIT"` if omitted. Use `"SEO AUDIT"`, `"CONVERSION AUDIT"`, etc. for specialized reports
- `recommended_plan` — if provided, renders a dedicated closing page with the plan recommendation in a gold-bordered box. Omit to skip this page.
- `seo_deep_dive` — if provided, renders 7-8 additional SEO-focused pages between Competitive Landscape and Keyword Analysis. Each sub-block is independently optional. **IMPORTANT — no header rows in the data arrays.** The script injects headers automatically. Exact column counts per sub-block:
  - `whats_working` — 2 cols: `[Signal, Detail]`. Embed status inline in the detail text (e.g., `<b>Good:</b> ...`).
  - `crawlability` — 3 cols: `[Check, Result, Severity]`. The Severity column is color-coded (use `OK | Good | Medium | High | Critical | Missing`).
  - `technical` — 2 cols: `[Area, Finding]`. Embed severity inline (e.g., `<b>Critical:</b> ...`).
  - `on_page` — 3 cols: `[Element, Current value, Issue]`.
  - `content_depth` — list of strings (bullet list). Inline `<b>bold</b>` supported.
  - `local_seo.gbp` — 3 cols: `[Field, Status, Action]`. Status column is color-coded.
  - `local_seo.nap` — 5 cols: `[Source, Name, Address, Phone, Hours]`.
  - `local_seo.directories` — 3 cols: `[Directory, Listed, Action]`. Listed column is color-coded (`Yes | No | Partial`).
  - `local_seo.reviews_summary` — string. Inline `<b>bold</b>` supported.
  - `backlinks` — string or list of strings.
  - `ai_visibility` — 2 cols: `[Signal, Current state]`.
  - `ranking_projections` — 3 cols: `[Target, Current, 90-Day Projection]`. Put the 30/60/90d timeline inside the projection cell as prose.
- `primary_keywords` — if provided, renders a dedicated "Primary Target Keywords" page (auto-paginates at ~18 rows/page). 3 cols per row: `[Keyword, Intent, Opportunity]`. The Opportunity column is color-coded if it starts with `HIGH | MEDIUM | LOW`. Typical length: 12-20 rows.
- `longtail_keywords` — if provided, renders a dedicated "Long-Tail / Content Keywords" page (auto-paginates). 2 cols per row: `[Keyword, Content Angle]`. Typical length: 15-25 rows.
- `question_phrases` — if provided, renders a dedicated "Question & Voice Search Phrases" page (auto-paginates). 3 cols per row: `[Phrase, Source / Intent, Recommended Content]`. Source this from SerpAPI's People Also Ask + Related Searches panels plus AI/voice-search patterns. Typical length: 10-20 rows.

### Step 3: Save JSON and run the script

```bash
# Install the dependency (only needed once)
pip install reportlab --break-system-packages -q

# Save the JSON config
cat > /tmp/audit_config.json << 'JSONEOF'
{ ... your JSON data ... }
JSONEOF

# Generate the PDF
python3 "$SCRIPT" /tmp/audit_config.json /path/to/output.pdf
```

The script prints `PDF saved to <path>` on success.

### Step 4: Verify

Read the generated PDF to confirm it rendered correctly. Check that the cover page elements don't overlap and that all pages are present.

---

## What the script produces

A 9-10 page branded PDF with this structure:

1. **Cover Page** — Full navy background with gold accent bars. Report type label in gold, large white client name, gold divider, client URL/address, "Prepared by Nova Studios NJ" attribution with date and contact info.
2. **Executive Summary** — Speedometer gauge showing overall score, grade/status label, full executive summary text. Navy header bar with report title, branded footer.
3. **Score Breakdown** — Horizontal color-coded bar chart + detailed table with scores, weights, status labels, and score legend.
4. **Key Findings** — Severity-coded table (Critical = red, High = orange, Medium = yellow, Low = blue). Auto-paginates if findings overflow.
5. **Prioritized Action Plan** — Quick Wins, Medium-Term, Strategic Initiatives as numbered lists. Spans multiple pages as needed.
6. **Revenue Impact Summary** — Recommendation table with estimated monthly impact, confidence levels, timelines, total row, and "How We Calculate These Numbers" methodology box with gold accent bar.
7. **Competitive Landscape** — Comparison grid of client vs. 3 local competitors.
8. **Methodology** — Explains the 6-category weighted scoring model with weight table.
9. **Recommended Plan** *(optional)* — Light gray background, gold-bordered centered box with plan name/price, description, tagline, and bottom attribution.

Every content page has a navy header bar (report title left, "Nova Studios NJ" in gold right) and a branded footer (attribution left, page number right). The cover page is unnumbered.

---

## Scoring rules

The script assigns grades and colors automatically based on score:

| Score | Grade | Status | Color |
|-------|-------|--------|-------|
| 85-100 | A | Excellent | Green |
| 70-84 | B | Good | Blue |
| 55-69 | C/D+ | Average | Yellow |
| 40-54 | D | Below Average | Orange |
| 0-39 | F | Critical | Red |

The `overall_score` should be the weighted average: `(cat1_score × cat1_weight/100) + (cat2_score × cat2_weight/100) + ...`

## Standard category weights

| Category | Weight | Data sources |
|----------|--------|-------------|
| Content & Messaging | 25% | `copywriting` skill output |
| Conversion Optimization | 20% | `marketing-psychology` skill output |
| SEO & Discoverability | 20% | `seo-audit` skill output |
| Competitive Positioning | 15% | Competitor research (Firecrawl, manual) |
| Brand & Trust | 10% | `frontend-design` / `web-design-guidelines` output |
| Growth & Strategy | 10% | `cold-email` / overall strategic assessment |

## Writing the revenue methodology

The "How We Calculate These Numbers" box builds client trust. Cover:
1. **Baseline assumptions** — estimated traffic, average transaction value, data sources
2. **Conversion math** — a worked example (e.g., "removing 2 friction steps recovers X% of prospects...")
3. **Confidence levels** — define High/Medium/Low concretely
4. **Caveats** — conservative estimates, results compound over 30-90 days

Format as a single string with `<br/><br/>` for paragraph breaks and `<b>text</b>` for bold.

## Competitor research

Competitors should be local and direct — same geographic market, same customer type. Include 3 competitors. Standard comparison factors: Type, Location, Distance, Pricing, Website, Google Reviews, Online Booking, Differentiator.

## Recommended plan

When including a recommended plan, tailor the `description` to the client's specific gaps identified in the audit. Reference the Nova Studios NJ pricing tiers:
- **Starter** — $799/mo
- **Growth** — $1,499/mo
- **Studio Pro** — $2,499/mo

## Branding (hardcoded in script)

- **Colors**: Navy (#1E2A3A), Gold (#C5A55A), standard score colors
- **Typography**: Helvetica family (built into reportlab)
- **Cover**: Full navy background with gold accent bars top and bottom
- **Header**: Navy bar with report title (left) and "Nova Studios NJ" in gold (right), gold accent line below
- **Footer**: Gold line above, "Prepared by Nova Studios NJ | date | novastudiosnj.com" (left), page number (right)
