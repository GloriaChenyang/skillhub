# Tagging Rules

## Labels

- `品牌词`: the target brand/product name, domains, transliterations, and misspellings.
- `AI模型词`: named AI models or model-like product engines.
- `功能词`: generic capability, workflow, or studio feature queries.
- `竞品词`: external AI image/video generation, editing, design, or creator tools/products.
- `促销优惠词`: price, free, plan, coupon, promo, trial, credit, discount, and subscription intent.
- `其他`: unrelated or unclassifiable queries after review.

## Baseline Model Terms

Treat these as `AI模型词`: Sora, Veo, Kling/KlingAI, Seedance/Seedence/Seed Dance, WAN, MiniMax, Hailuo, Flux, GPT Image, Nano Banana/Nano Banano and common misspellings, Claude, Grok/Grok Imagine/Grok Video, ElevenLabs/Eleven Labs/11Labs and common misspellings, Soul/Soul Cinema/Soul ID/Soul v2.

Model boundary:

- User-confirmed model terms override competitor heuristics: `Claude`, `Grok`, `ElevenLabs`, and `Soul/Soul Cinema` are `AI模型词`.
- `Soul`, `Soul Cinema`, `Soul ID`, and `Soul v2` are product-owned/self-developed model terms, not competitors.
- If a row contains both a model and a feature intent, keep both labels, for example `AI模型词、功能词`.

## Baseline Competitor Terms

Treat these as `竞品词`: HeyGen and misspellings, OpenArt, Runway/RunwayML, fal.ai/fal ai, FancyAI, MiriCanvas, CapCut, Midjourney, DaVinci Resolve Studio, Sohro AI, Arena Zero, Motion Vibe, King AI/Killing AI, FreeFace/FaceSwapAI, Pika, Luma/LumaLabs, Leonardo, InVideo, Synthesia, VEED, Adobe Firefly, Artlist, Descript, Flow, VMake, Krea, Dreamina, Canva AI, Gamma AI, Genspark, ComfyUI, Hedra, OpusClip, Topaz, Remotion, Pollo, Creatify, Magnific, Cantina, Apob, MakeUGC, Pippit, Kie, Vidrush, Motionfly, Inpaint Web, Castmagic, Blotato, Hyperframes, Motion Array, Wavespeed, LTX Studio, ImageSmith, Envato Elements, Reve, FlexClip, Creatomate, Dzine, Rive, Upscayl, Jitter, Topview, Swishy, Beeble, Sandcastles, PoppyAI, Magic Hour, ImagineArt, Kive AI.

Competitor boundary:

- When reviewing AI video/image generation and editing tools, filter all named external tools except confirmed model terms into `竞品词`.
- Re-check obvious competitor terms even if missed in a first pass: HeyGen, OpenArt, Runway, fal.ai/fal ai.
- Do not label generic capability phrases as competitors unless a named external product/tool appears.
- In keyword sheets, `Flow` can be a competitor when it appears as an external product/tool. In landing-page URL sheets, `/flow` under the target domain is an internal feature route and should be `功能词`, not `竞品词`.

## Baseline Feature Terms

Treat generic capability terms as `功能词`: MCP, CLI, Supercomputer, Cinema Studio, Plugins, Marketing Studio, Shorts Studio, Explainer, Originals, Canvas, AI Influencer, face swap, relight, image generator, video generator, text to image, image to video, video to video, AI video, AI image, AI motion graphics, storyboard/storyboarder, lipsync, avatar, UGC AI, TikTok AI, AI voice/text-to-speech, image/video upscale, video editing, AI animation, AI VFX, faceless reels/videos, AI studio/headshot studio, multilingual video/image generation queries such as Spanish/Portuguese `ia video`, `generar videos con ia`, and `imagenes ia`.

## Promo Terms

Treat these as `促销优惠词`: free, pricing, price, cost, coupon, promo, promotion, discount, deal, trial, subscription, plan, credit, unlimited, offer.

## Review Guidance

- If a keyword contains a target brand and a model or feature, keep both labels.
- If a keyword contains a competitor and a feature or promo term, keep all applicable labels.
- Do not mark generic feature queries as competitor words unless they contain a named external tool/product.
- Candidate competitor sheets should include uncertain product-like terms instead of silently labeling them.
- For paid and organic exports, use the same taxonomy and only adapt the source column (`Keywords` vs `URL`) and output header (`关键词类型` vs `落地页类型`).

## Landing-Page URL Guidance

When tagging landing-page exports:

- Classify from URL host, path, slug, and query first. Use `Top Keyword` only for generic, sparse, or UUID-like URL paths.
- Add `落地页类型` immediately to the right of the `URL` column.
- Do not treat every target-domain URL as `品牌词`. Root/domain pages are brand, but product pages should be classified by path content.
- Brand/internal routes include root, profile, auth, account, settings, chat intro, community, blog index, assets/library/collection, legal/policy pages, email/newsletter, onboarding, project submission, internal share links, and user profile paths.
- Feature routes include apps, flow, skills, games, generate, animate, edit, mixed media, recast studio, camera controls, moodboard, effects, keyframes, cursor, contests, creative challenge, social connectors, enterprise, earn, gift, manus, commercial faces, API keys, dashboard, voice cloning/changer, speak, VFX, AI video/image, canvas, character, audio, storyboard, mcp, upscale, and studio/product pages.
- Promo routes include pricing, promo, team plan, subscription, usage, unlimited, paid partnerships, earn, and gift.
- Model slugs include Sora, Veo, Kling, Seedance, WAN, MiniMax/Hailuo, Flux, GPT Image, Nano Banana, Claude, Grok, ElevenLabs, and Soul/Soul Cinema.
- Competitor slugs follow the competitor list, but internal target-domain feature routes with ambiguous names should stay feature unless the URL clearly references an external product.

## Source-Label Granularity

When the user asks for keyword granularity, landing-page granularity, long-format data, or one label per row:

- Split `关键词类型` or `落地页类型` on `、`.
- Duplicate the full source row once per tag.
- Keep metrics such as Clicks, Traffic, Volume, CPC, URL, and SERP Features unchanged in each duplicated row.
- Replace the tag column with the single tag for that row.
- Validate that no tag cell still contains `、`.
- Report original source row count, expanded row count, multi-label row count, and per-label counts.
