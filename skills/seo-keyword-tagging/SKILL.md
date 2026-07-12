---
name: seo-keyword-tagging
description: Tag and reshape SEO keyword and landing-page spreadsheet exports for AI image/video products. Use when Codex needs to classify keyword or URL rows into 品牌词、AI模型词、功能词、竞品词、促销优惠词、其他; add/update “关键词类型” or “落地页类型”; process organic/paid keyword exports or landing-page URL exports; handle multi-label tagging; split rows into one label per row; review missed “其他”; or produce competitor-candidate review sheets for AI image/video competitors.
---

# SEO Keyword Tagging

## Overview

Use this skill to classify SEO keyword and landing-page URL exports for AI image/video products. Preserve the source workbook, insert or update a tag column next to the source column, support multi-label tags joined by `、`, optionally split multi-label rows into one-label-per-row granularity, and export reviewed workbook(s).

## Workflow

1. Identify the data sheet and source column.
   - Prefer a sheet named like `Website_Keywords`, `Data`, `数据`, or the sheet with the largest used range.
   - For landing-page exports, prefer a sheet named like `Organic_Landing_Pages`, `Paid_Landing_Pages`, `Landing_Pages`, or the sheet with URL-like first-column values.
   - Prefer a first-column header matching `Keywords`, `Keyword`, `keywords`, `关键词`; otherwise inspect the first few rows.
   - For URL exports, prefer a first-column header matching `URL`, `Landing Page`, `Landing Pages`, or `落地页`.

2. Apply baseline tags.
   - Use labels: `品牌词`, `AI模型词`, `功能词`, `竞品词`, `促销优惠词`, and `其他`.
   - Tags are multi-select. Join labels with `、`.
   - Preserve existing workbook formatting, filters, and table range where feasible.
   - Use `关键词类型` for keyword files and `落地页类型` for landing-page URL files.

3. Review `其他`.
   - Always list remaining `其他` rows after the first pass.
   - Add obvious missed terms into the existing label system instead of leaving them as `其他`.
   - Keep genuinely unrelated searches as `其他`.

4. Review competitors separately when requested or when competitor coverage looks too low.
   - Exclude confirmed big/model terms from competitor review.
   - Build a candidate review sheet with candidate tool, matching keywords, current labels, click totals, and a `复核结论` column.
   - Apply user feedback back into the main tagging rules and re-export.

5. Split to source-label granularity when requested.
   - If a keyword or URL has multiple tags such as `品牌词、功能词`, duplicate the full row into one row per tag.
   - Keep all metric columns unchanged on duplicated rows.
   - Replace the tag column with a single tag per row.
   - Confirm no `、` remains in the tag column.
   - Confirm expanded row count equals the sum of label counts.

6. Verify and deliver.
   - Inspect sample rows, label counts, table ranges, and formula-error scan.
   - Render a preview if the workbook format matters.
   - Save final `.xlsx` under the task `outputs/` directory.

## Default Tagging Rules

Read [references/tagging-rules.md](references/tagging-rules.md) when adding or adjusting terms. Keep user feedback authoritative over defaults.

Important boundary from the Higgsfield workflow:

- `Claude`, `Grok`, `ElevenLabs`, and `Soul/Soul Cinema` are `AI模型词`.
- `Sora`, `Veo`, `Kling`, `Seedance`, `WAN`, `MiniMax Hailuo`, `Flux`, `GPT Image`, and `Nano Banana` are `AI模型词`.
- `HeyGen`, `OpenArt`, `Runway`, `fal.ai`, `FancyAI`, `MiriCanvas`, `CapCut`, `Midjourney`, `DaVinci Resolve Studio`, `Sohro AI`, `Arena Zero`, `Motion Vibe`, `King AI/Killing AI`, and `FreeFace/FaceSwapAI` are `竞品词` unless the user says otherwise.
- Higgsfield and common misspellings/transliterations are `品牌词`.
- Landing-page URL tagging should classify by URL path/slug/query first. Do not mark every `higgsfield.ai` URL as `品牌词`; reserve brand tags for root, auth/account/profile, policy, community, blog, internal share, and brand-only routes. Product, generator, studio, app, feature, model, pricing, and competitor slugs should receive their content labels.

## Scripts

Use `scripts/tag_keywords.py` for deterministic keyword workbook processing.

Example:

```bash
python3 /path/to/seo-keyword-tagging/scripts/tag_keywords.py \
  --input "/path/to/source.xlsx" \
  --output "/path/to/outputs/tagged.xlsx" \
  --candidate-output "/path/to/outputs/tagged_with_review.xlsx" \
  --split-output "/path/to/outputs/tagged_keyword_label_grain.xlsx"
```

Useful options:

- `--sheet Website_Keywords`: choose the worksheet explicitly.
- `--keyword-column 1`: choose the keyword column, 1-based.
- `--no-candidate-sheet`: skip competitor review sheet.
- `--split-output path.xlsx`: create a workbook where each row has exactly one `关键词类型`.

Use `scripts/tag_landing_pages.py` for deterministic landing-page URL workbook processing.

Example:

```bash
python3 /path/to/seo-keyword-tagging/scripts/tag_landing_pages.py \
  --input "/path/to/source.xlsx" \
  --output "/path/to/outputs/landing_page_tagged.xlsx" \
  --split-output "/path/to/outputs/landing_page_label_grain.xlsx"
```

Useful options:

- `--sheet Paid_Landing_Pages`: choose the landing-page worksheet explicitly.
- `--url-column 1`: choose the URL column, 1-based.
- `--top-keyword-column "Top Keyword"`: use Top Keyword only for sparse or UUID-like URLs.
- `--tag-header 落地页类型`: override the output tag column name if needed.

If the script needs adjustment for a niche taxonomy, patch the term lists in the script and keep the rule reference aligned.
