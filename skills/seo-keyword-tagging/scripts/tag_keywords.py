#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import defaultdict
from copy import copy
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import TableColumn


LABEL_ORDER = ["品牌词", "AI模型词", "功能词", "竞品词", "促销优惠词"]


def rx(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern, re.I)


PATTERNS = {
    "品牌词": [
        rx(r"\bhiggs\s*field\b"),
        rx(r"\bhiggsfield\b"),
        rx(r"\bhiggsfieldai\b"),
        rx(r"\bhiggs\s*ai\b"),
        rx(r"\bhiggs\b"),
        rx(r"\bhiggs?\s*fe?ild\b"),
        rx(r"\bhiggs?\s*fi?eld\b"),
        rx(r"\bhiggs?\s*file?d\b"),
        rx(r"\bhigsfield\b"),
        rx(r"\bhigs\s*field\b"),
        rx(r"\bhigfield\b"),
        rx(r"\bhighfield(?:\s+ai)?\b"),
        rx(r"\bhigh\s*field\b"),
        rx(r"\bhighsfield(?:\s+ai)?\b"),
        rx(r"\bhiggfield(?:\.ai|\s+ai)?\b"),
        rx(r"\bhiggfields?\b"),
        rx(r"\bheisgfeild\b"),
        rx(r"\bheghus\s*fild\b|\bhexfild\b|\bhixfoeld\b|\bfix\s*field\b|\bhiughsfiedl\b|\bhiifsfeild\b"),
        rx(r"\bhaggs\s*fuekd\b|\bxfeild\b|\biggsflied\b|\bhaixfaild\b|\bhixfiled\b|\bhidds\s*field\b"),
        rx(r"\bhisc\s*fild\b|\bhignfilt\b|\bhuddle\s*field\b|\brigs\s*field\b|\bhegs\s*field\b|\bhifsflie\b|\bhicks\s*feild\b"),
        rx(r"\bhggisfiel\b|\bfieloous\s*ai\b|\bgiggsefiled\b|\bghiggslhiggfield\b|\bfield\s*ai\b|\bhexfiled\b|\bhexfeld\b"),
        rx(r"\bhiesgfiel\b|\bhiçggsifeld\b"),
        rx(r"\bghiggs\b"),
        rx(r"\bhaggis\s*ai\b"),
        rx(r"\bhig\b"),
        rx(r"\bhicksfield\b"),
        rx(r"\bhicks\s*field\b"),
        rx(r"\bhicksville(?:\s+ai|\s+ai\s+website)?\b"),
        rx(r"\bhix\s*field\b"),
        rx(r"\bhixfil\b"),
        rx(r"\bx\s*field(?:\s+ai)?\b"),
        rx(r"\bxfields?\b"),
        rx(r"\bxfild\b"),
        rx(r"\bhex\s*field(?:\s+ai)?\b"),
        rx(r"\bhexfield(?:\s+ai)?\b"),
        rx(r"\bfreehigsfiled\b"),
        rx(r"힉스필드|힉스|히그스필드|학스필드|힐스필드|헉스필드|헥스필드|헥사필드|힉그필드"),
        rx(r"хигсфилд|хігсфілд|хиксфилд|хиксвел|хикселд|хиксвилл"),
        rx(r"هيكس فيلد|هيجس فيلد|هيجز فيلد|هيغ فيلد|هكس فيلد"),
        rx(r"היגספילד|היגספליד"),
        rx(r"ヒッグスフィールド|ヒグスフィールド|ヒックスフィールド"),
    ],
    "AI模型词": [
        rx(r"\bsora\s*2?\b|\bsora2\b"),
        rx(r"\bveo(?:\s*[23])?\b"),
        rx(r"\bkling\b|\bklingai\b|\bkilng\b|\bkling3\.0\b|\bklin\s*ai\b|\bcling\s*(?:ai|3\.0)\b|\bclind\s*3\.0\b|\bkiling\b|\bklinh\b"),
        rx(r"\bseedance|\bseedence|\bseedream\b|\bsea\s*dance\b|\bsedance\b|\bseeddance\b|\bseed\s*dance\b"),
        rx(r"\bwan(?:\s*2(?:\.[12])?)?\b"),
        rx(r"\bminimax\b|\bhailuo\b|\bhai\s*luo\b"),
        rx(r"\bflux\b"),
        rx(r"\bgpt[\s-]*image(?:[\s-]*2)?\b|\bchatgpt\s*image\b"),
        rx(r"\bnano\s*banana\b|\bnano\s*banano\b|\bnano\s*banna\b|\bnano\s*banan\b|\bnano\s*bananna\b|\bnano\s*banaa\b|\bnano\s*bannana\b|\bnano\s*bana\s*pro\b|\bnanobanan(?:a|an)?\d?\b|\bnana\s*banana\b|\bnana\s*banana\s*pro\b|\bnano\s*ai\b|\bbanana\s*(?:ai|pro|nano)\b"),
        rx(r"\bdall[\s-]?e\b|\bstable\s*diffusion\b|\bimagen\b|\bgemini\b|\bfirefly\b|\bideogram\b"),
        rx(r"\bgrok\b|\bclaude\b|\beleven\s*labs\b|\belevenlabs\b|\b11\s*labs\b|\b11labs\b|\bel+even\s*labs\b|\belven\s*labs\b|\belevan\s*labs\b|\beleven\s*lab\b|\belevenlab\b|\belevnlabs\b|\belevelabs\b"),
        rx(r"\bzephyr\b|\bgoogle\b"),
        rx(r"\bsoul(?:\s+cinema)?(?:\s*(?:id|v?2(?:\.0)?|ai))*\b|\bsoul2\.0\b"),
    ],
    "功能词": [
        rx(r"\bsupercomputer\b|\bmcp\b|\bcli\b"),
        rx(r"\bcinema\s*studio\b|\bcinema\b|\bplugins?\b|\bmarketing\s*studio\b|\bshorts\s*studio\b|\bshorts\b"),
        rx(r"\bexplainer\b|\boriginals?\b|\bcanvas\b|\bai\s*influencers?\b|\binfluencer\b"),
        rx(r"\bimage\s*to\s*video\b|\btext\s*to\s*image\b|\btext\s*to\s*video\b|\bvideo\s*to\s*video\b"),
        rx(r"\bimage\s*ai\b|\bai\s*image\b|\bai\s*images\b|\bai\s*generated\s*images\b|\bgenerate\s*ai\s*images\b|\bcreate\s*ai\s*images\b|\bia\s*image(?:nes)?\b|\bia\s*de\s*imagenes\b|\bimagenes\s*ia\b|\bmelhor\s*ia\s*para\s*gerar\s*imagens\b"),
        rx(r"\bimage\s*generator\b|\bai\s*image\s*generator\b|\bai\s*image\s*genrator\b|\bai\s*image\s*maker\b|\bbest\s*image\s*generating\s*ai\b|\bgenerador\s*de\s*imagenes\s*ia\b|\bgerador\s*de\s*imagens?\s*ia\b"),
        rx(r"\bai\s*image\s*creator\b|\bimage\s*generation(?:\s*ai)?\b|\bimage\s*creator(?:\s*ai)?\b|\bimage2\b"),
        rx(r"\bai\s*picture\s*generator\b|\bphoto\s*generator\b|\bai\s*photo\s*generator\b|\bgame\s*assets\s*ai\b|\bgenerated\s*photos\b|\bgenerate\s*high\s*resolution\s*ai\s*images\b"),
        rx(r"\bvideo\s*generation\b|\bvideo\s*generator\b|\bvedio\s*generator\b|\bai\s*video\b|\bvideo\s*ai\b|\bviede\s*ai\b|\bai\s*videos\b|\bvideos?\s*ai\b|\bai\s*영상\b|\bai\s*generator\b"),
        rx(r"\bai\s*for\s*video\b|\bai\s*for\s*video\s*creation\b|\bai\s*videocreator\b|\bai\s*videogenerator\b|\bai\s*generated\s*video\b|\bai\s*generate\s*videos\b"),
        rx(r"\bcrear\s*video\s*ia\b|\bcrear\s*videos\s*con\s*ia\b|\bvideos?\s*con\s*ia\b|\bia\s*videos?\b|\bvideos?\s*ia\b|\bvideo\s*ia\b|\bgenerar\s*videos\s*con\s*ia\b|\bias\s*para\s*generar\s*videos\b|\bia\s*para\s*hacer\s*videos\b|\bhacer\s*videos\s*con\s*ia\b|\bgerador\s*de\s*vídeo\s*ia\b|\bвидео\s*генератор\s*аи\b|\b動画作成\s*ai\b|\bai動画生成\b"),
        rx(r"\bcreate\s*video\s*with\s*ai\b|\bcreate\s*a\s*video\s*animation\s*with\s*ai\b|\bvideo\s*make\s*with\s*ai\b|\bmake\s*video\s*ai\b|\bgenerate\s*video\s*ai\b|\bgenerate\s*video\b|\bmake\s*video\b|\bgenreate\s*ai\s*short\s*videos\b"),
        rx(r"\bface\s*swap\b|\bface\s*swapper\b|\bfaceswapper\b|\bfaceswapai\b|\bswap\s*face\b|\bswapface\b|\bai\s*faceswap\b"),
        rx(r"\bface\s*change\b|\bai\s*face\s*changer\b|\bchange\s*face\s*in\s*(?:video|photo)\b|\bcharacter\s*swap\b"),
        rx(r"\bsweep\s*face\s*ai\b|\breplace\s*the\s*face\s*ai\b|\breplace\s*a\s*character\s*in\s*a\s*video\s*with\s*ai\b"),
        rx(r"\bclothes?\s*changer\b|\brelight(?:\s*ai)?\b|\bai\s*relight\b|\bcolor\s*grad(?:ing|e)?\b|\bcolorgrade\s*ai\b"),
        rx(r"\bskin\s*enhancer\b|\bupscale\s*video\b|\bvideo\s*upscaler\b|\bvideo\s*quality\s*enhancer\b|\bvideo\s*upscale\s*models\b|\bupscale\s*image\b|\bimage\s*upscaler\b|\bupscale\s*ai\b|\bupscale\b|\bai\s*stylist\b|\bmug\s*shot\s*generator\b|\bbullet\s*time\b"),
        rx(r"\bimage\s*enhancer\b|\bai\s*photo\s*editor\b|\bchange\s*video\s*background\b|\bvideo\s*changer\s*ai\b|\bai\s*edit\s*video\b|\bvideo\s*editing\s*ai\b|\bai\s*realism\b|\bai\s*vfx\b"),
        rx(r"\bexploded\s*view\b|\bearth\s*zoom(?:\s*out(?:\s*effect)?)?\b|\bzoom\s*earth\b"),
        rx(r"\bmotion\s*(?:vibe|graphics(?:\s*ai)?)\b|\bvibe\s*motion\b|\bai\s*motion\s*graphics\b"),
        rx(r"\bstoryboard(?:er)?(?:\s*generator)?\b|\bai\s*storyboard\s*prompt\s*builder\b|\bstoryboarder\s*video\s*add\s*on\b|\bstory\s*boards?\s*into\s*video\s*animations?\b"),
        rx(r"\bprompt\s*drone\s*fpv\b|\bprompt\s*generator\b|\bcinematic\s*ai\b|\bai\s*cinematic\s*film\s*videos?\b|\bsotryboard\s*cinematic\s*video\s*ai\b"),
        rx(r"\bviral\s*videos?\s*to\s*create\s*with\s*ai\b|\bautomatically\s*generate\s*an\s*instagram\s*reel\b"),
        rx(r"\bai\s*replace\s*person\s*in\s*video\b|\bchanges?\s*the\s*camera\s*angle\b"),
        rx(r"\bvideo\s*ai\s*software\b|\bai\s*tool\s*for\s*cool\s*video\s*edits\b|\bvideo\s*creation\s*ai\b|\bbest\s*ai\s*for\s*(?:making|creating)\s*videos\b|\bbest\s*ai\s*site\s*for\s*video\s*creation\b|\bbest\s*commercial\s*videos\s*ai\s*generation\b|\bai\s*platform\s*to\s*adjust\s*a\s*video\b|\bal\s*video\s*plaftorm\b|\bai\s*platform\s*for\s*longer\s*videos\b|\bbest\s*ai\s*tools?\s*for\s*video\s*editing\s*and\s*creation\b"),
        rx(r"\bbest\s*ai\s*models?\s*for\s*video\s*generating\b|\bbest\s*ai\s*model\s*for\s*loop\s*videos\b|\bai\s*videoclip\s*generator\b|\bai\s*studio\b|\bai\s*headshot\s*studio\b"),
        rx(r"\blip\s*sync\b|\blipsync\s*studio\b|\bavatar\b|\btemplates?\b|\bugc\s*ai\b|\btiktok\s*ai\b|\bmake\s*ugc\b|\bfaceless\s*reels?\b|\bfaceless\s*videos?\b"),
        rx(r"\btext\s*to\s*speech\b|\bai\s*voice(?:\s*generator)?\b|\bai\s*slideshows?\b|\bai\s*after\s*effects\b|\bai\s*agents?\s*for\s*animation\b|\bai\s*animator\b|\banimation\s*ai\b|\bai\s*animation\b|\banimazioni?\s*(?:con\s*)?(?:ai|ia)\b|\banimazione\s*video\s*ai\b|\bincrease\s*animation\b"),
        rx(r"\bclip\s*using\s*ia\b|\bvideos?\s*contenido\s*ia\b|\bai\s*generated\s*ban+ers\b|\bthumbnail\s*maker\b|\bai\s*history\s*maker\b|\bai\s*podcast\s*creator\s*videos\b|\bgood\s*vids\s*ai\b|\ball\s*in\s*one\s*ai\s*platform\b|\bmultiple\s*image\s*gen\s*sites\b|\bgenerating\s*product\s*pictures\s*with\s*ai\b|\bai\s*that\s*is\s*good\s*at\s*generating\s*images\b|\bcraeteing\s*bulk\s*consistent\s*charcater\s*images\b|\binstagram\s*motion\s*graphic\s*ad\b"),
        rx(r"\bfreeface\b|\bwhat\s*ai\s*freeface\s*does\b|\bwhat\s*ai\s*tools\b|\bai\s*to\s*earn\s*money\b"),
        rx(r"\bmonetized\s*platforms?\s*that\s*allow\s*ai\s*content\b|\bai\s*fix\s*wall\s*of\s*type\b|\bip\s*test\s*for\s*ai\b"),
        rx(r"\bai\s*series\b"),
    ],
    "竞品词": [
        rx(r"\bhey\s*gen\b|\bheygen\b"),
        rx(r"\bopen\s*art(?:\s*ai)?\b|\bopenart(?:\s*ai)?\b"),
        rx(r"\brun\s*way(?:\s*ml)?\b|\brunway(?:\s*ml|ml)?\b|\brunaway\s*ai\b"),
        rx(r"\bfal[\s._-]*ai\b|\bfal\b"),
        rx(r"\bpika\b|\bluma\b|\bdream\s*machine\b|\bkaiber\b|\bleonardo\b"),
        rx(r"\bcapcut\b|\binvideo\b|\bsynthesia\b|\bveed\b|\badobe\s*firefly\b"),
        rx(r"\bchatgpt\b|\bmidjourney\b|\bmidjourneyhiggsfield\b"),
        rx(r"\bfancy\s*ai\b|\bfancyai\b|미리캔버스|\bsohro\s*ai\b|\bcanva\s*ai\b|\bgamma\s*ai\b|\bgenspark\s*ai\b|\bnightshade\s*ai\b|\bcaptions\s*ai\b|\bmotions\s*ai\b|\baihot\b"),
        rx(r"\bking\s*ai\b|\bkilling\s*(?:ai|3(?:\.0)?)\b"),
        rx(r"\bmotion\s+vibe\b|\bvibe\s+motion\b"),
        rx(r"\barena\s*zero(?:\s*film)?\b|\bzero\s*arena\b"),
        rx(r"\bfreeface\b|\bfaceswapai\b|\binsightfaceswap\b|\bdavinci\s+resolve\s+studio\b"),
        rx(r"\bartlist(?:\s*ai|\s*io)?\b|\barlist\b|\bdescript(?:\s*ai)?\b|\bflow\s*ai\b|\bflow\b|\bvmake\b|\bkrea\s*ai\b|\bdreamina(?:\s*ai)?\b|\bcomfyui\b"),
        rx(r"\bpikzels\b|\breelzila\.studio\b|\bhedra(?:\s*ai)?\b|\bopus\s*clips?\b|\bopusclip\b|\bopus\b|\btopaz(?:\s*(?:ai|labs|gigapixel))?\b|\bremotion\b"),
        rx(r"\bpollo\s*ai\b|\bcreatify\b|\bmagnific\b|\bcantina\s*ai\b|\bapob\s*ai\b|\bmakeugc\b|\bpippit(?:\s*ai)?\b|\bkie\s*ai\b|\bvidrush\b"),
        rx(r"\bmotionfly\b|\binpaint-web\b|\bcast\s*magic\b|\bblotato\b|\bhyperframes?(?:\s*ai)?\b|\bmotion\s*array\b|\bwavespeed\s*ai\b|\bltx\s*studio\b"),
        rx(r"\blumalabs\b|\bimagesmith\s*ai\b|\benvato\s*elements\b|\breve(?:\s*(?:ai|2\.0))?\b|\bflexclip\b|\bcreatomate\b|\bdzine\b|\brive\b|\bupscayl\b"),
        rx(r"\bjitter\b|\btopview\s*ai\b|\bswishy\s*ai\b|\bbeeble\s*ai\b|\bsandcastles\s*ai\b|\bpoppy\s*ai\b|\bpoppyai\b|\bmagic\s*hour\b|\bimagineart\b|\bkive\s*ai\b"),
        rx(r"\bmeigen\b|\bheygem\b|\bhygen\b|\bheyjen\b|\bviewmax\b|\bhigh\s*gen\b|\bpalmier\s*pro\b|\bki\s*tool\b|\bomni\s*flash\b"),
    ],
    "促销优惠词": [
        rx(r"\bfree\b|\bpricing\b|\bprice\b|\bcost\b|\bcoupon\b|\bpromo\b|\bpromotion\b"),
        rx(r"\bdiscount\b|\bdeal\b|\btrial\b|\bsubscription\b|\bplans?\b|\bcredits?\b|\bunlimited\b|\boffer\b"),
    ],
}


COMPETITOR_CANDIDATES = {
    "Claude": (rx(r"\bclaude\b"), "AI模型词", "AI图像/视频生成相关搜索入口"),
    "Soul / Soul Cinema": (rx(r"\bsoul(?:\s+cinema)?(?:\s*(?:id|v?2(?:\.0)?|ai))*\b|\bsoul2\.0\b"), "AI模型词", "产品自研模型"),
    "Grok Imagine / Grok Video": (rx(r"\bgrok(?:\s+(?:imagine|video|ai\s+video|video\s+generator))?\b"), "AI模型词", "AI图像/视频生成工具或模型产品"),
    "ElevenLabs": (rx(r"\belevenlabs\b"), "AI模型词", "AI音频/视频创作工具"),
    "FancyAI": (rx(r"\bfancy\s*ai\b|\bfancyai\b"), "竞品词", "AI图像/视频工具"),
    "Arena Zero": (rx(r"\barena\s+zero(?:\s+film)?\b|\bzero\s+arena\b"), "竞品词", "疑似AI视频/影视工具"),
    "King AI / Killing AI": (rx(r"\bking\s*ai\b|\bkilling\s*(?:ai|3(?:\.0)?)\b"), "竞品词", "疑似AI图像/视频工具"),
    "Motion Vibe": (rx(r"\bmotion\s+vibe\b|\bvibe\s+motion\b"), "竞品词", "疑似AI视频/动效工具"),
    "ChatGPT": (rx(r"\bchatgpt\b"), "竞品词", "AI图像生成入口/通用AI工具"),
    "MiriCanvas": (rx(r"미리캔버스"), "竞品词", "设计/图像创作工具"),
    "FreeFace / FaceSwapAI": (rx(r"\bfreeface\b|\bfaceswapai\b"), "竞品词", "疑似AI换脸工具"),
    "CapCut": (rx(r"\bcapcut\b"), "竞品词", "视频编辑工具"),
    "Midjourney": (rx(r"\bmidjourney\b"), "竞品词", "AI图像生成工具"),
    "DaVinci Resolve Studio": (rx(r"\bdavinci\s+resolve\s+studio\b"), "竞品词", "视频编辑工具"),
    "Sohro AI": (rx(r"\bsohro\s*ai\b"), "竞品词", "AI创作工具"),
    "HeyGen": (rx(r"\bhey\s*gen\b|\bheygen\b"), "竞品词", "AI视频/数字人工具"),
    "OpenArt": (rx(r"\bopen\s*art(?:\s*ai)?\b|\bopenart(?:\s*ai)?\b"), "竞品词", "AI图像创作工具"),
    "Runway": (rx(r"\brun\s*way(?:\s*ml)?\b|\brunway(?:\s*ml|ml)?\b"), "竞品词", "AI视频生成/编辑工具"),
    "fal.ai": (rx(r"\bfal[\s._-]*ai\b|\bfal\b"), "竞品词", "AI生成基础设施/工具"),
}


def normalize(value: object) -> str:
    text = "" if value is None else str(value)
    text = unicodedata.normalize("NFKC", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower().replace("ı", "i")
    text = text.replace("／", "/").replace("｜", "|")
    text = re.sub(r"[\u2010-\u2015_]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def levenshtein(a: str, b: str) -> int:
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def is_higgsfield_variant(text: str) -> bool:
    for token in re.findall(r"[a-z0-9.]+", text):
        clean = token.replace(".", "")
        if len(clean) < 3 or len(clean) > 16:
            continue
        if clean.startswith(("higg", "higs", "higf", "highs", "hiigs", "heigs", "hegg", "hugg", "hugs")):
            return True
        if any(part in clean for part in ("field", "feild", "filed", "fild")):
            if min(levenshtein(clean, "higgsfield"), levenshtein(clean, "higsfield")) <= 3:
                return True
        if min(levenshtein(clean, "higgsfield"), levenshtein(clean, "higsfield")) <= 2:
            return True
    return False


def classify(keyword: object) -> str:
    text = normalize(keyword)
    labels = [label for label in LABEL_ORDER if any(pattern.search(text) for pattern in PATTERNS[label])]
    if "品牌词" not in labels and is_higgsfield_variant(text):
        labels.insert(0, "品牌词")
    return "、".join(labels) if labels else "其他"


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
    for name in ("Website_Keywords", "Data", "数据", "Keywords"):
        if name in wb.sheetnames:
            return wb[name]
    return max(wb.worksheets, key=lambda ws: ws.max_row * ws.max_column)


def ensure_tag_column(ws, keyword_col: int) -> int:
    target_col = keyword_col + 1
    if ws.cell(1, target_col).value == "关键词类型":
        return target_col
    ws.insert_cols(target_col)
    ws.cell(1, target_col, "关键词类型")
    copy_style(ws.cell(1, keyword_col), ws.cell(1, target_col))
    ws.column_dimensions[get_column_letter(target_col)].width = 24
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


def apply_tags(wb, sheet_name: str | None, keyword_col: int) -> dict:
    ws = find_sheet(wb, sheet_name)
    tag_col = ensure_tag_column(ws, keyword_col)
    counts = defaultdict(int)
    examples = defaultdict(list)
    for row in range(2, ws.max_row + 1):
        keyword = ws.cell(row=row, column=keyword_col).value
        tag = classify(keyword)
        cell = ws.cell(row=row, column=tag_col, value=tag)
        copy_style(ws.cell(row=row, column=keyword_col), cell)
        for label in tag.split("、"):
            counts[label] += 1
            if len(examples[label]) < 8:
                examples[label].append("" if keyword is None else str(keyword))
    update_tables(ws)
    return {"sheet": ws.title, "rows_tagged": max(ws.max_row - 1, 0), "counts": dict(counts), "examples": dict(examples)}


def create_candidate_sheet(wb, data_sheet_name: str, keyword_col: int, tag_col: int) -> None:
    name = "疑似竞品候选"
    if name in wb.sheetnames:
        del wb[name]
    ws = wb[data_sheet_name]
    out = wb.create_sheet(name)
    out["A1"] = "候选工具汇总（用于确认 AI模型词 / 竞品词）"
    out["A1"].font = Font(bold=True, size=13, color="FFFFFF")
    out["A1"].fill = PatternFill("solid", fgColor="305496")
    out.merge_cells(start_row=1, start_column=1, end_row=1, end_column=7)

    header = [ws.cell(1, col).value for col in range(1, ws.max_column + 1)]
    columns = {name: idx + 1 for idx, name in enumerate(header)}
    click_col = columns.get("Clicks")
    traffic_col = columns.get("Traffic ")
    intent_col = columns.get("Intent")
    volume_col = columns.get("Volume")

    details = []
    grouped = defaultdict(lambda: {"keywords": [], "clicks": 0, "tags": set(), "notes": set(), "result": ""})
    for r in range(2, ws.max_row + 1):
        keyword = str(ws.cell(r, keyword_col).value or "")
        text = normalize(keyword)
        for tool, (pattern, result, note) in COMPETITOR_CANDIDATES.items():
            if not pattern.search(text):
                continue
            tag = str(ws.cell(r, tag_col).value or "")
            clicks = ws.cell(r, click_col).value if click_col else None
            traffic = ws.cell(r, traffic_col).value if traffic_col else None
            intent = ws.cell(r, intent_col).value if intent_col else None
            volume = ws.cell(r, volume_col).value if volume_col else None
            details.append([tool, keyword, tag, clicks, traffic, intent, volume, note, result])
            grouped[tool]["keywords"].append(keyword)
            grouped[tool]["clicks"] += clicks if isinstance(clicks, (int, float)) else 0
            grouped[tool]["tags"].add(tag)
            grouped[tool]["notes"].add(note)
            grouped[tool]["result"] = result

    summary = []
    for tool, data in grouped.items():
        summary.append([
            tool,
            len(data["keywords"]),
            data["clicks"],
            "；".join(data["keywords"][:8]),
            "；".join(sorted(data["tags"])),
            "、".join(sorted(data["notes"])),
            data["result"],
        ])
    summary.sort(key=lambda row: (-row[2], row[0]))
    details.sort(key=lambda row: (-row[3] if isinstance(row[3], (int, float)) else 0, row[0], row[1]))

    out.append([])
    out.append(["候选工具", "命中关键词数", "合计Clicks", "代表关键词", "当前标签", "初判说明", "复核结论"])
    for row in summary:
        out.append(row)
    detail_start = out.max_row + 3
    out.cell(detail_start - 1, 1, "关键词明细").font = Font(bold=True, size=12)
    out.append(["候选工具", "关键词", "当前关键词类型", "Clicks", "Traffic", "Intent", "Volume", "初判说明", "复核结论"])
    for row in details:
        out.append(row)

    thin = Side(style="thin", color="D9E2F3")
    header_fill = PatternFill("solid", fgColor="D9EAF7")
    for row in out.iter_rows():
        for cell in row:
            if cell.value is not None:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                cell.border = Border(bottom=thin)
    for r in (3, detail_start):
        for cell in out[r]:
            if cell.value:
                cell.font = Font(bold=True)
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    widths = {"A": 24, "B": 16, "C": 14, "D": 52, "E": 28, "F": 32, "G": 18, "H": 30, "I": 18}
    for letter, width in widths.items():
        out.column_dimensions[letter].width = width
    out.freeze_panes = "A4"


def split_labels_file(input_path: Path, output_path: Path, sheet_name: str, keyword_col: int, tag_col: int) -> dict:
    source_wb = load_workbook(input_path)
    target_wb = load_workbook(input_path)
    source_ws = source_wb[sheet_name]
    target_ws = target_wb[sheet_name]

    original_rows = max(source_ws.max_row - 1, 0)
    original_cols = source_ws.max_column
    expanded = []
    tag_counts = defaultdict(int)
    multi_label_keywords = 0

    for row in range(2, source_ws.max_row + 1):
        tag_value = source_ws.cell(row=row, column=tag_col).value
        tags = [tag.strip() for tag in str(tag_value or "").split("、") if tag.strip()]
        if not tags:
            tags = ["其他"]
        if len(tags) > 1:
            multi_label_keywords += 1
        for tag in tags:
            expanded.append((row, tag))
            tag_counts[tag] += 1

    if target_ws.max_row > 1:
        target_ws.delete_rows(2, target_ws.max_row - 1)

    for out_row, (source_row, tag) in enumerate(expanded, start=2):
        if source_ws.row_dimensions[source_row].height is not None:
            target_ws.row_dimensions[out_row].height = source_ws.row_dimensions[source_row].height
        for col in range(1, original_cols + 1):
            value = tag if col == tag_col else source_ws.cell(row=source_row, column=col).value
            src = source_ws.cell(row=source_row, column=col)
            dst = target_ws.cell(row=out_row, column=col, value=value)
            copy_style(src, dst)
            dst.value = value

    update_tables(target_ws)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    target_wb.save(output_path)
    return {
        "sheet": sheet_name,
        "original_keyword_rows": original_rows,
        "expanded_rows": len(expanded),
        "multi_label_keywords": multi_label_keywords,
        "tag_counts": dict(tag_counts),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Tag SEO keyword spreadsheets with keyword type labels.")
    parser.add_argument("--input", required=True, help="Source .xlsx file")
    parser.add_argument("--output", required=True, help="Tagged .xlsx output")
    parser.add_argument("--candidate-output", help="Optional copy with 疑似竞品候选 sheet")
    parser.add_argument("--sheet", help="Worksheet name; auto-detected when omitted")
    parser.add_argument("--keyword-column", type=int, default=1, help="1-based keyword column, default 1")
    parser.add_argument("--summary-json", help="Optional JSON summary output")
    parser.add_argument("--no-candidate-sheet", action="store_true", help="Do not create competitor candidate sheet")
    parser.add_argument("--split-output", help="Optional workbook where multi-label keyword rows are split into one row per label")
    args = parser.parse_args()

    wb = load_workbook(args.input)
    summary = apply_tags(wb, args.sheet, args.keyword_column)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output)

    if args.candidate_output and not args.no_candidate_sheet:
        wb_with_candidates = load_workbook(output)
        data_sheet = summary["sheet"]
        create_candidate_sheet(wb_with_candidates, data_sheet, args.keyword_column, args.keyword_column + 1)
        candidate_output = Path(args.candidate_output)
        candidate_output.parent.mkdir(parents=True, exist_ok=True)
        wb_with_candidates.save(candidate_output)

    split_summary = None
    if args.split_output:
        split_summary = split_labels_file(output, Path(args.split_output), summary["sheet"], args.keyword_column, args.keyword_column + 1)

    if args.summary_json:
        payload = {"tagging": summary, "split": split_summary}
        Path(args.summary_json).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"tagging": summary, "split": split_summary}, ensure_ascii=False))


if __name__ == "__main__":
    main()
