---
name: aily-aiimage-daily-report
description: Generate Chinese AI image/video competitor daily reports with source verification, covering image generation, video generation, short-drama/comic tools, AI agents, and technical trends. Use when the user asks for AI影像日报、AI影像竞品日报、竞品动态汇总、每日AI影像新闻、or a dated daily report for AI image/video products. Produces local report content only; do not write to Feishu/Lark or any external document.
---

# AI影像竞品日报

## Workflow

1. Determine the report date and weekday from the user's request. If no date is given, use the current local date.
2. Search current sources for the requested date range. For "today" or "daily" reports, browse the web and prefer the most recent official sources.
3. Collect candidate items across the five sections below. Prioritize concrete launches, model updates, product features, pricing/access changes, funding/business moves, regulatory changes, papers, datasets, and benchmark-relevant releases.
4. Verify every included item with a source URL. Prefer official announcements; use reputable media only when official sources are unavailable or when the item is market/business reporting.
5. Write the report in Chinese using the required structure. Keep each news item concise but substantive: title, 3-5 sentence analysis, and source.
6. Save or return the result as local content only. Do not call Feishu/Lark APIs, do not use `lark-cli`, and do not insert into external documents.

## Source Priority

Use sources in this order:

1. Official product, company, lab, app store, model card, paper, or regulatory announcement.
2. Reputable technology/business media with editorial standards, such as 量子位、机器之心、雷峰网、36氪、极客公园、智东西、新浪科技、网易科技、腾讯科技、澎湃新闻、第一财经、界面新闻、科创板日报、东方财富网.
3. Technical community sources for validation and trend discovery, such as arXiv, Hugging Face, GitHub Trending, Papers with Code, Civitai, and official open-source repositories.

Avoid these sources:

- 今日头条
- 百家号
- Unsourced reposts, SEO farms, and anonymous aggregation pages

When using a non-official source, write "据XX报道" or make the attribution clear in the source label.

## Search Scope

Check these categories as relevant. Do not force every product into the report; select the strongest, most current items.

### Image Generation

- 即梦AI / Jimeng
- 字节 Seedance and related ByteDance image/video models
- 海螺AI / MiniMax
- Google AI Studio and Google image/video model updates
- 阿里云百炼、通义万相、Wan
- 百度文心一格
- Midjourney
- Stable Diffusion ecosystem, Hugging Face, Civitai
- WHEE / 美图

### Video Generation

- 可灵AI / Kling
- 即梦AI / Jimeng
- Pika
- Luma AI
- Runway
- Opus AI
- 生数科技 VIDU

### Short Drama And Comic Tools

- LibTV
- DramaWave / 昆仑万维
- 泡漫
- VIDU and Jimeng short-drama workflows
- Relevant regulatory or platform updates for AI short drama/comic production

### AI Agents

- 豆包
- 通义千问
- 腾讯元宝 / WorkBuddy
- Claude
- ChatGPT / OpenAI
- Google Gemini
- Coze, ChatGLM, QoderWork, Skywork, and related agent-building tools

### Technical Trends

- Video diffusion, image generation, multimodal editing, 3D/animation, inference acceleration, creator tooling, watermarking/provenance, safety, benchmarks, and relevant AI hardware/platform updates.

## Report Structure

Use this section order:

```markdown
# AI影像竞品日报 | YYYY年M月D日（周X）

## 今日要点
- **产品名** 要点内容。
- **产品名** 要点内容。
- **产品名** 要点内容。
- **产品名** 要点内容。
- **产品名** 要点内容。
- **产品名** 要点内容。

## 一、图像生成竞品动态
### 1. 产品名 核心事件
正文3-5句，说明发生了什么、为什么重要、对AI影像/创作工具竞争格局的影响。
来源：[媒体或官方-标题](URL)

## 二、视频生成竞品动态
...

## 三、短剧漫剧竞品动态
...

## 四、AI Agent竞品动态
...

## 五、技术趋势
...

---
*数据来源：来源列表。数据截至YYYY年M月D日H:M。*
```

Default target volume:

- 今日要点: 6 bullets.
- Each of the five sections: 1-3 items depending on source quality and news density.
- If a section has no meaningful verified update, write "今日暂无值得纳入的高可信更新。" Do not pad with weak items.

## Optional HTML/XML Fragment

If the user asks for rich-text or HTML output, generate a clean fragment without any Feishu-specific tags or write commands:

```xml
<h1>AI影像竞品日报 | YYYY年M月D日（周X）</h1>
<h2>今日要点</h2>
<ul>
  <li><b>产品名</b> 要点内容。</li>
</ul>
<h2>一、图像生成竞品动态</h2>
<p><b>1. 产品名 核心事件</b></p>
<p>正文3-5句。</p>
<p>来源：<a href="URL">媒体或官方-标题</a></p>
<hr/>
<p><em>数据来源：来源列表。数据截至YYYY年M月D日H:M。</em></p>
```

Rules for HTML/XML fragments:

- Use `<h1>`, `<h2>`, `<ul>`, `<li>`, `<p>`, `<b>`, `<a href="">`, `<hr/>`, and `<em>` only.
- Do not include Markdown bold or Markdown links inside HTML/XML.
- Do not include `<textrun>`, `<textruns>`, Feishu block IDs, document tokens, or API commands.
- Escape literal `&`, `<`, and `>` in text content when needed.

## Quality Checks

Before finalizing:

- Confirm the date and weekday are correct.
- Confirm every news item has a working source URL.
- Confirm official sources are preferred over media rewrites.
- Confirm 今日要点 reflects the most important included items.
- Confirm product ownership and naming are correct.
- Remove duplicate stories across sections unless the same event has clearly different implications.
- Distinguish facts from inference. If drawing a competitive implication, phrase it as analysis.

## Product Ownership Reference

| Product | Company |
| --- | --- |
| Seedance / 即梦AI | 字节跳动 |
| KlingAI / 可灵 | 快手 |
| 通义万相 / Wan | 阿里巴巴 |
| 海螺AI | MiniMax |
| WHEE / 美图秀秀 | 美图公司 |
| LibTV | liblib |
| 天工 Skywork / DramaWave | 昆仑万维 |
| QoderWork / MuleRun / 悟空 | 阿里巴巴 |
| 小米 MiMo | 小米 |
| 地瓜机器人 / Hetudr | 地瓜机器人 |

When a product name is ambiguous, verify ownership from an official page or reputable company profile before including it.
