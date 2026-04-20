# marketing-audit-pdf

A Claude Code skill that turns a marketing audit into a professional, client-ready PDF report — complete with a score gauge, color-coded bar charts, severity-tagged findings tables, revenue-impact tables, and competitor comparison grids.

Built and used by [Nova Studios NJ](https://novastudiosnj.com) for prospect audits. Branding is baked in; the four constants at the top of `scripts/build_audit_pdf.py` are all you need to swap to rebrand it for yourself.

## What it does

The skill is the **output layer** of a marketing audit pipeline. You (or other skills — `seo-audit`, `copywriting`, `marketing-psychology`, etc.) produce findings as JSON; this skill renders them as a multi-page branded PDF.

All visuals — the speedometer gauge, bar charts, and color-coded tables — are drawn programmatically by the bundled Python script using `reportlab`. That's the whole point: an LLM can't produce these visuals on its own, so the skill hands off to the script.

## Install

Drop the folder into your Claude Code skills directory:

```bash
git clone https://github.com/lucaslopescs/marketing-audit-pdf.git \
  ~/.claude/skills/marketing-audit-pdf
```

Install the one Python dependency:

```bash
pip install reportlab
```

Claude Code will auto-discover the skill on next launch.

## Usage

Once installed, ask Claude something like:

> Turn this audit into a PDF.

Claude reads `SKILL.md`, extracts findings from your audit into the JSON schema, saves it, and runs `scripts/build_audit_pdf.py` to produce the PDF.

See `SKILL.md` for the full JSON schema and workflow.

## Rebranding

Four constants at the top of `scripts/build_audit_pdf.py` control the brand identity:

```python
BRAND_NAME    = "Nova Studios NJ"
BRAND_COLOR   = colors.HexColor("#...")
ACCENT_COLOR  = colors.HexColor("#...")
WORDMARK_PATH = "assets/nova-wordmark.png"
```

Swap those (and replace `assets/nova-wordmark.png` with your own logo) and the reports go out in your colors.

## Repo layout

```
.
├── SKILL.md                      # Skill definition (metadata + workflow Claude follows)
├── scripts/
│   └── build_audit_pdf.py        # The PDF renderer (reportlab)
└── assets/
    └── nova-wordmark.png         # Cover-page wordmark
```

## License

MIT — see [LICENSE](LICENSE).
