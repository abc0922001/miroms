import glob
import html
import json
import os
import re
import statistics
from datetime import datetime, timedelta, timezone
from functools import lru_cache

try:
    from zoneinfo import ZoneInfo
    tz_tw = ZoneInfo("Asia/Taipei")
except Exception:
    tz_tw = timezone(timedelta(hours=8))

now_tw = datetime.now(tz_tw)
gen_time = now_tw.strftime("%Y-%m-%d %H:%M")

devices_dir = os.path.join("api", "v3", "devices")
images_dir = "images"
output_file = "tw.html"

BRAND_ORDER = {"Xiaomi": 0, "REDMI": 1, "POCO": 2}

_PREFIX_VER_RE = re.compile(r"^(OS|V)(\d+(?:\.\d+)*)", re.IGNORECASE)
_ANY_NUMS_RE = re.compile(r"(\d+(?:\.\d+)*)")


def _trim_zeros(nums):
    lst = list(nums)
    while len(lst) > 1 and lst[-1] == 0:
        lst.pop()
    return tuple(lst) if lst else (0,)


@lru_cache(maxsize=2048)
def parse_rom_version_key(ver_str: str, os_field: str = "") -> tuple:
    """
    Return (gen_rank, primary_nums, build_nums) for cross-generation comparison.
    gen_rank: 2 for HyperOS (OS*), 1 for MIUI (V* or MIUI os_field), 0 for other/Stock.
    Ensures HyperOS always ranks strictly above MIUI.
    """
    v = (ver_str or "").strip()
    os_f = (os_field or "").strip()
    m = _PREFIX_VER_RE.match(v)
    if m:
        prefix = m.group(1).upper()
        gen_rank = 2 if prefix == "OS" else 1
        nums = _trim_zeros(int(x) for x in m.group(2).split(".") if x.isdigit())
        return (gen_rank, nums, ())

    m_os = _PREFIX_VER_RE.match(os_f)
    if m_os:
        prefix = m_os.group(1).upper()
        gen_rank = 2 if prefix == "OS" else 1
        os_nums = _trim_zeros(int(x) for x in m_os.group(2).split(".") if x.isdigit())
    else:
        gen_rank = 0
        os_nums = ()

    m_num = _ANY_NUMS_RE.search(v)
    build_nums = _trim_zeros(int(x) for x in m_num.group(1).split(".") if x.isdigit()) if m_num else ()
    return (gen_rank, os_nums, build_nums)


def is_hyperos_rom(ver_str: str, os_field: str = "", bigver: str = "") -> bool:
    return (
        (ver_str or "").upper().startswith("OS")
        or (os_field or "").upper().startswith("OS")
        or "hyperos" in (bigver or "").lower()
    )


def format_bigver_label(rom: dict) -> str:
    bigver = (rom.get("bigver") or "").strip()
    if bigver:
        return bigver
    os_f = (rom.get("os") or "").strip().upper()
    if os_f.startswith("OS"):
        return f"HyperOS {os_f[2:]}" if len(os_f) > 2 else "HyperOS"
    if os_f.startswith("V"):
        return f"MIUI {os_f[1:]}" if len(os_f) > 1 else "MIUI"
    return "MIUI" if not is_hyperos_rom(rom.get("ver", ""), os_f, "") else "HyperOS"


def normalize_brand_token(token: str) -> str:
    t = token.strip().strip('"')
    low = t.lower()
    if low == "xiaomi":
        return "Xiaomi"
    if low == "redmi":
        return "REDMI"
    if low == "poco":
        return "POCO"
    return t


def extract_brands(top_brand, branch_brand) -> list:
    found = set()
    for source in (top_brand, branch_brand):
        if isinstance(source, list):
            items = source
        elif isinstance(source, str):
            items = source.split(",")
        else:
            items = []
        for raw in items:
            for part in str(raw).split(","):
                norm = normalize_brand_token(part)
                if norm:
                    found.add(norm)
    if not found:
        return ["Xiaomi"]
    return sorted(found, key=lambda b: (BRAND_ORDER.get(b, 99), b))


REGION_EXACT_MAPPING = {
    "中国大陆正式版": "中國",
    "正式版": "中國",
    "中国香港地区正式版": "香港",
    "中国香港正式版": "香港",
    "欧洲EEA正式版": "歐洲 EEA",
    "中国台湾地区正式版": "台灣版",
    "国际正式版": "國際版",
}

REGION_REPLACEMENTS = [
    ("中国大陆", "中國"),
    ("中国香港地区", "香港"),
    ("中国", "中國"),
    ("地区", ""),
    ("欧洲EEA", "歐洲 EEA"),
    ("欧洲", "歐洲"),
    ("俄罗斯", "俄羅斯"),
    ("印度尼西亚", "印尼"),
    ("马来西亚", "馬來西亞"),
    ("新加坡", "新加坡"),
    ("日本", "日本"),
    ("韩国", "韓國"),
    ("泰国", "泰國"),
    ("土耳其", "土耳其"),
    ("危地马拉", "瓜地馬拉"),
    ("拉丁美洲", "拉丁美洲"),
    ("墨西哥", "墨西哥"),
    ("智利", "智利"),
    ("南非", "南非"),
    ("秘鲁", "秘魯"),
    ("国际", "國際"),
    ("演示机系统", "演示機系統"),
    ("演示机", "演示機"),
    ("系统", "系統"),
    ("电信运营商定制版", "電信商客製"),
    ("运营商定制版", "電信商客製"),
    ("运营商", "電信商"),
    ("定制版", "客製"),
    ("定制", "客製"),
    ("电信", "電信"),
    ("电讯", "電訊"),
    ("政企标准版", "政企標準版"),
    ("政企标准", "政企標準"),
    ("政企", "政企"),
    ("企业版", "企業版"),
    ("企业", "企業"),
    ("体验增强版", "體驗增強版"),
    ("体验增强", "體驗增強"),
    ("体验版", "體驗版"),
    ("体验", "體驗"),
    ("开发者预览版", "開發者預覽版"),
    ("开发者", "開發者"),
    ("开发版", "開發版"),
    ("开发", "開發"),
    ("预览版", "預覽版"),
    ("预览", "預覽"),
    ("每日构建", "每日建置"),
    ("标准", "標準"),
    ("联通", "聯通"),
    ("安卓", "Android "),
    ("原生", "原生 "),
]


def get_region_label(branch_name_zh: str) -> str:
    name = (branch_name_zh or "").replace("小米澎湃 OS ", "").strip()
    if name in REGION_EXACT_MAPPING:
        return REGION_EXACT_MAPPING[name]
    if name == "开发版":
        return "開發版"
    if name == "Beta":
        return "Beta"

    out = name
    for sc, tc in REGION_REPLACEMENTS:
        out = out.replace(sc, tc)
    out = re.sub(r"\s+", " ", out).strip()
    if out.endswith("正式版") and len(out) > 3:
        out = out[:-3].strip()
    return out or branch_name_zh


DEVICE_NAME_MAPPING = {
    "红米": "紅米",
    "联通": "聯通",
    "电信": "電信",
    "国际": "國際",
    "电竞": "電競",
    "极速": "極速",
    "游戏": "遊戲",
    "增强": "增強",
    "纪念": "紀念",
    "天玑": "天璣",
    "钛金属": "鈦金屬",
    "卫星通讯": "衛星通訊",
    "后排": "後排",
    "移动": "移動",
    "控制屏": "控制螢幕",
    "智能座舱": "智慧座艙",
    "标准": "標準",
    "长焦": "長焦",
    "闪充": "閃充",
    "冠军": "冠軍",
    "骁龙": "驍龍",
    "探索版": "探索版",
    "哈利·波特版": "哈利波特版",
}


def get_device_name(name_zh: str) -> str:
    text = name_zh or "Unknown Device"
    for sc, tc in DEVICE_NAME_MAPPING.items():
        text = text.replace(sc, tc)
    return text


def parse_history_dates(history_list):
    dates = []
    for item in history_list:
        rel = item.get("release", "")
        if not rel:
            continue
        try:
            dates.append(datetime.strptime(rel, "%Y-%m-%d"))
        except ValueError:
            pass
    dates.sort(reverse=True)
    return dates


def get_abandoned_threshold(history_list) -> int:
    dates = parse_history_dates(history_list)
    if len(dates) < 2:
        return 0
    intervals = [
        (dates[i] - dates[i + 1]).days
        for i in range(len(dates) - 1)
        if (dates[i] - dates[i + 1]).days >= 0
    ]
    if not intervals:
        return 0
    median_val = statistics.median(intervals)
    mad = statistics.median([abs(x - median_val) for x in intervals])
    mad_adj = max(mad, 1)
    thresh_mad = 3 * 1.4826 * mad_adj + median_val
    max_val = max(intervals)
    thresh_max = 2 * max_val if max_val > 0 else float("inf")
    return int(min(thresh_mad, thresh_max))


def resolve_device_image(device_key: str, codename: str) -> str:
    candidates = [
        f"{device_key}.png",
        f"{codename}.png",
        f"{device_key}.svg",
        f"{codename}.svg",
    ]
    for filename in candidates:
        full_path = os.path.join(images_dir, filename)
        if os.path.isfile(full_path):
            return filename
    return ""


def normalize_roms(roms_raw) -> list:
    items = []
    if isinstance(roms_raw, list):
        iterable = roms_raw
    elif isinstance(roms_raw, dict):
        iterable = roms_raw.values()
    else:
        iterable = []

    for r in iterable:
        if not isinstance(r, dict):
            continue
        ver = (r.get("miui") or r.get("os") or "").strip()
        if not ver:
            continue
        items.append(
            {
                "ver": ver,
                "os": (r.get("os") or "").strip(),
                "bigver": (r.get("bigver") or "").strip(),
                "android": (r.get("android") or "").strip(),
                "aspatch": (r.get("aspatch") or "").strip(),
                "release": (r.get("release") or "").strip(),
            }
        )
    return items


print("::group::Initialize V3 TW Focus Generator")
print(f"Working directory: {os.getcwd()}")
print(f"Input directory: {devices_dir}")
print(f"Output file: {output_file}")
print("::endgroup::")

devices_map = {}
all_brands = set()
json_files = sorted(glob.glob(os.path.join(devices_dir, "*.json")))
print(f"Found {len(json_files)} V3 device files. Processing...")

for file_path in json_files:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        device_key = data.get("device") or os.path.splitext(os.path.basename(file_path))[0]
        codename = data.get("codename") or device_key
        name_obj = data.get("name") or {}
        device_name = get_device_name(name_obj.get("zh") or name_obj.get("en") or device_key)
        device_name_en = (name_obj.get("en") or "").strip()
        top_brands = data.get("brand")

        entry = {
            "key": device_key,
            "code": codename,
            "name": device_name,
            "name_en": device_name_en,
            "brands": extract_brands(top_brands, None),
            "tw": None,
            "global": None,
            "others": [],
        }

        for branch in data.get("branches", []):
            tags = branch.get("tags") or {}
            btag = tags.get("branch", "")
            region = branch.get("region", "")
            branch_name_zh = (branch.get("name") or {}).get("zh", "")

            if btag == "CNTP" or (region == "tw" and tags.get("btag") == "F"):
                target_type = "tw"
                entry["brands"] = extract_brands(top_brands, branch.get("brand"))
            elif btag == "GBOO":
                target_type = "global"
            else:
                target_type = "other"

            rom_list = normalize_roms(branch.get("roms", []))
            if not rom_list:
                continue

            latest_rom = max(
                rom_list,
                key=lambda r: (
                    parse_rom_version_key(r["ver"], r["os"]),
                    r["release"],
                ),
            )
            history_sorted = sorted(
                rom_list,
                key=lambda r: (
                    1 if r["release"] else 0,
                    r["release"],
                    parse_rom_version_key(r["ver"], r["os"]),
                ),
                reverse=True,
            )

            info_obj = {
                "latest": latest_rom,
                "history": history_sorted,
            }

            if target_type == "tw":
                entry["tw"] = info_obj
            elif target_type == "global":
                entry["global"] = info_obj
            else:
                info_obj["label"] = get_region_label(branch_name_zh)
                entry["others"].append(info_obj)

        if entry["tw"]:
            devices_map[device_key] = entry

    except Exception as exc:
        print(f"Error processing {file_path}: {exc}")

final_list = []
for entry in devices_map.values():
    tw_latest = entry["tw"]["latest"]
    tw_history = entry["tw"]["history"]
    sys_type = (
        "hyperos"
        if is_hyperos_rom(tw_latest["ver"], tw_latest["os"], tw_latest["bigver"])
        else "miui"
    )
    has_miui = any(
        not is_hyperos_rom(r["ver"], r["os"], r["bigver"]) for r in tw_history
    )
    entry["system"] = sys_type
    entry["cross_gen"] = sys_type == "hyperos" and has_miui

    if entry["others"]:
        entry["others"].sort(
            key=lambda x: (
                x["latest"]["release"],
                parse_rom_version_key(x["latest"]["ver"], x["latest"]["os"]),
            ),
            reverse=True,
        )

    final_list.append(entry)
    for b in entry["brands"]:
        all_brands.add(b)

final_list.sort(
    key=lambda d: (
        d["tw"]["latest"]["release"],
        parse_rom_version_key(d["tw"]["latest"]["ver"], d["tw"]["latest"]["os"]),
    ),
    reverse=True,
)

sorted_brands = sorted(all_brands, key=lambda b: (BRAND_ORDER.get(b, 99), b))
brand_options_list = ['<option value="all">所有品牌</option>']
for brand in sorted_brands:
    esc_brand = html.escape(brand, quote=True)
    brand_options_list.append(f'<option value="{esc_brand}">{esc_brand}</option>')
brand_options = "".join(brand_options_list)


def count_within_days(devices: list, days: int) -> int:
    count = 0
    for d in devices:
        rel = d["tw"]["latest"]["release"]
        if not rel:
            continue
        try:
            dt = datetime.strptime(rel, "%Y-%m-%d").replace(tzinfo=tz_tw)
            if 0 <= (now_tw - dt).days <= days:
                count += 1
        except ValueError:
            pass
    return count


total_devices = len(final_list)
hyperos_devices = [d for d in final_list if d["system"] == "hyperos"]
miui_devices = [d for d in final_list if d["system"] == "miui"]
hyperos_count = len(hyperos_devices)
miui_count = len(miui_devices)

# Default view is HyperOS
default_7d = count_within_days(hyperos_devices, 7)
default_30d = count_within_days(hyperos_devices, 30)
default_brand_count = len({b for d in hyperos_devices for b in d["brands"]})

print(
    f"Collected {total_devices} TW devices "
    f"(HyperOS: {hyperos_count}, MIUI: {miui_count}, "
    f"Cross-gen: {sum(1 for d in final_list if d['cross_gen'])})."
)

_panel_counter = 0
rom_history_store = {}


def _next_panel_id() -> str:
    global _panel_counter
    _panel_counter += 1
    return f"p{ _panel_counter }"


def register_history(history_list: list) -> str:
    pid = _next_panel_id()
    rom_history_store[pid] = [
        [r["ver"], r["release"], r["android"], r["aspatch"]]
        for r in history_list
    ]
    return pid


def generate_card_html(info, region_label: str, region_type: str, tw_latest=None) -> str:
    if not info:
        if region_type == "global":
            return (
                '<div class="flex items-center justify-center p-4 rounded-xl border border-dashed border-slate-200 dark:border-slate-700 bg-slate-50/50 dark:bg-slate-800/50 min-h-[6.5rem]">'
                '<span class="text-xs text-slate-500 dark:text-slate-400 font-medium italic">無國際版資料</span>'
                "</div>"
            )
        return ""

    latest = info["latest"]
    ver_str = latest["ver"]
    panel_id = register_history(info["history"])
    esc_label = html.escape(region_label, quote=True)
    esc_ver = html.escape(ver_str)
    bigver_text = html.escape(format_bigver_label(latest))
    android_str = latest["android"]
    meta_line = (
        f"{bigver_text} · Android {html.escape(android_str)}"
        if android_str
        else bigver_text
    )

    ver_status_tag = ""
    if region_type != "tw" and tw_latest:
        tw_key = parse_rom_version_key(tw_latest["ver"], tw_latest["os"])
        curr_key = parse_rom_version_key(ver_str, latest["os"])
        if tw_key < curr_key:
            ver_status_tag = (
                '<span class="text-[0.625rem] font-bold px-2 py-0.5 rounded-full '
                'text-emerald-800 bg-emerald-100 border border-emerald-200 shadow-sm '
                'dark:text-emerald-300 dark:bg-emerald-950/60 dark:border-emerald-800">領先</span>'
            )
        elif tw_key > curr_key:
            ver_status_tag = (
                '<span class="text-[0.625rem] font-bold px-2 py-0.5 rounded-full '
                'text-rose-800 bg-rose-100 border border-rose-200 shadow-sm '
                'dark:text-rose-300 dark:bg-rose-950/60 dark:border-rose-800">落後</span>'
            )
        else:
            ver_status_tag = (
                '<span class="text-[0.625rem] font-bold px-2 py-0.5 rounded-full '
                'text-slate-700 bg-slate-100 border border-slate-200 '
                'dark:text-slate-200 dark:bg-slate-700 dark:border-slate-600">同步</span>'
            )

    styles = {
        "tw": (
            "bg-gradient-to-br from-blue-50 to-white dark:from-blue-950/40 dark:to-slate-800",
            "border-blue-200 dark:border-blue-800/50",
            "bg-blue-100 dark:bg-blue-900/60",
            "text-blue-800 dark:text-blue-300",
            "hover:border-blue-300 dark:hover:border-blue-700",
            "group/tw",
        ),
        "global": (
            "bg-white dark:bg-slate-800",
            "border-slate-200 dark:border-slate-700",
            "bg-slate-100 dark:bg-slate-700",
            "text-slate-700 dark:text-slate-200",
            "hover:border-slate-300 dark:hover:border-slate-600",
            "group/gl",
        ),
        "other": (
            "bg-purple-50/30 dark:bg-purple-950/20",
            "border-purple-200 dark:border-purple-800/40",
            "bg-purple-100 dark:bg-purple-900/60",
            "text-purple-800 dark:text-purple-300",
            "hover:border-purple-300 dark:hover:border-purple-700",
            "group/ot",
        ),
    }
    bg_color, border_color, badge_bg, badge_text, hover_border, group_class = styles[region_type]

    ago_html = ""
    rel_display = html.escape(latest["release"]) if latest["release"] else "—"
    if latest["release"]:
        try:
            dt = datetime.strptime(latest["release"], "%Y-%m-%d").replace(tzinfo=tz_tw)
            days = (now_tw - dt).days
            ago_html = f'<div class="text-[0.625rem] text-slate-600 dark:text-slate-300 font-medium mt-1 tabular-nums">({days} 天前)</div>'
        except ValueError:
            pass

    aspatch_display = html.escape(latest["aspatch"]) if latest["aspatch"] else "—"

    return (
        f'<div class="{group_class} relative">'
        f'<button type="button" data-history-toggle aria-expanded="false" aria-controls="{panel_id}" '
        f'class="w-full text-left cursor-pointer flex flex-col p-4 rounded-xl {bg_color} border {border_color} {hover_border} transition-all duration-200 shadow-sm hover:shadow-md dark:shadow-none dark:hover:shadow-lg dark:hover:shadow-black/10 relative select-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 dark:focus-visible:ring-blue-400">'
        f'<div class="flex items-center justify-between w-full mb-2">'
        f'<span class="inline-flex items-center px-2 py-0.5 rounded text-[0.625rem] font-bold uppercase tracking-wide {badge_bg} {badge_text}">{esc_label}</span>'
        f"{ver_status_tag}"
        f"</div>"
        f'<div class="flex items-end justify-between w-full gap-2">'
        f"<div>"
        f'<div class="text-sm font-mono tabular-nums text-slate-900 dark:text-slate-100 font-bold tracking-tight">{esc_ver}</div>'
        f'<div class="text-[0.625rem] text-slate-600 dark:text-slate-300 font-medium mt-0.5">{meta_line}</div>'
        f'<div class="text-[0.625rem] text-slate-600 dark:text-slate-300 font-medium mt-0.5">安全性更新：{aspatch_display}</div>'
        f"</div>"
        f'<div class="flex flex-col items-end flex-shrink-0">'
        f'<div class="flex items-center gap-1.5">'
        f'<div class="text-xs font-semibold tabular-nums text-slate-700 dark:text-slate-200">{rel_display}</div>'
        f'<svg class="w-3.5 h-3.5 text-slate-500 dark:text-slate-400 transition-transform duration-200 arrow-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M19 9l-7 7-7-7"/></svg>'
        f"</div>"
        f"{ago_html}"
        f"</div>"
        f"</div>"
        f"</button>"
        f'<div id="{panel_id}" hidden class="mt-3 border-t border-slate-200 dark:border-slate-700 pt-3 animate-fade-in" data-region-label="{esc_label}"></div>'
        f"</div>"
    )


html_parts = [f"""<!DOCTYPE html>
<html lang="zh-TW" class="scroll-smooth">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>小米 HyperOS / MIUI 台灣版更新追蹤 | Xiaomi ROM Tracker</title>
    <meta name="description" content="追蹤小米 HyperOS 與 MIUI 台灣版最新 ROM 更新，涵蓋 Xiaomi、REDMI、POCO 等 {total_devices} 款機型的版本記錄、更新間隔與全球版本比較。">
    <meta name="keywords" content="HyperOS, MIUI, 小米, Xiaomi, REDMI, POCO, 台灣, ROM, 更新, OTA, firmware">

    <!-- Open Graph -->
    <meta property="og:type" content="website">
    <meta property="og:title" content="小米 HyperOS / MIUI 台灣版更新追蹤">
    <meta property="og:description" content="追蹤 {total_devices} 款小米機型的 HyperOS 與 MIUI 台灣版 ROM 更新狀態。">
    <meta property="og:url" content="https://abc0922001.github.io/miroms/tw.html">
    <meta property="og:site_name" content="Xiaomi ROM Tracker">
    <meta property="og:locale" content="zh_TW">

    <!-- Twitter Card -->
    <meta name="twitter:card" content="summary">
    <meta name="twitter:title" content="小米 HyperOS / MIUI 台灣版更新追蹤">
    <meta name="twitter:description" content="追蹤 {total_devices} 款小米機型的 HyperOS 與 MIUI 台灣版 ROM 更新狀態。">

    <link rel="canonical" href="https://abc0922001.github.io/miroms/tw.html">
    <meta name="color-scheme" content="light dark">
    <script>
        (function() {{
            try {{
                var stored = localStorage.getItem('color-scheme');
                if (!stored) {{
                    var legacy = localStorage.getItem('theme');
                    if (legacy === 'light' || legacy === 'dark') {{
                        stored = legacy;
                        localStorage.setItem('color-scheme', legacy);
                    }}
                }}
                var meta = document.querySelector('meta[name="color-scheme"]');
                if (stored === 'light' || stored === 'dark') {{
                    if (meta) meta.content = stored;
                    document.documentElement.classList.toggle('dark', stored === 'dark');
                }} else {{
                    if (meta) meta.content = 'light dark';
                    document.documentElement.classList.toggle('dark', window.matchMedia('(prefers-color-scheme: dark)').matches);
                }}
            }} catch (e) {{}}
        }})();
    </script>
    <meta name="text-scale" content="scale">
    <meta name="theme-color" content="#ff6900" media="(prefers-color-scheme: light)">
    <meta name="theme-color" content="#0f172a" media="(prefers-color-scheme: dark)">

    <!-- Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap">

    <!-- Compiled Tailwind CSS -->
    <link rel="stylesheet" href="assets/css/tw.css">

    <!-- JSON-LD Structured Data -->
    <script type="application/ld+json">
    {{
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": "Xiaomi ROM Tracker — 台灣版 HyperOS & MIUI 更新追蹤",
        "url": "https://abc0922001.github.io/miroms/tw.html",
        "description": "追蹤小米 HyperOS 與 MIUI 台灣版 ROM 更新，涵蓋 {total_devices} 款機型。",
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "Web",
        "inLanguage": "zh-TW",
        "dateModified": "{now_tw.strftime('%Y-%m-%d')}",
        "offers": {{
            "@type": "Offer",
            "price": "0",
            "priceCurrency": "TWD"
        }}
    }}
    </script>
</head>
<body class="bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200 antialiased min-h-screen pb-20 selection:bg-orange-100 selection:text-orange-900 dark:selection:bg-orange-900/40 dark:selection:text-orange-200 transition-colors duration-300">
    <a href="#content" class="sr-only focus:not-sr-only focus:fixed focus:top-4 focus:left-4 focus:z-[60] focus:px-4 focus:py-3 focus:bg-white dark:focus:bg-slate-800 focus:text-blue-700 dark:focus:text-blue-300 focus:ring-2 focus:ring-blue-500 rounded-lg shadow-lg">跳至主要內容</a>

    <header class="sticky top-0 z-50 glass-header transition-all duration-300">
        <div class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div class="flex items-center gap-3">
                    <div class="h-10 w-10 bg-gradient-to-br from-orange-500 to-red-500 rounded-xl flex items-center justify-center text-white font-bold shadow-lg shadow-orange-500/20 flex-shrink-0" aria-hidden="true">
                        <svg class="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>
                    </div>
                    <div>
                        <h1 class="text-xl font-bold text-slate-900 dark:text-white tracking-tight leading-none">Xiaomi ROM <span class="text-mi-orange">Tracker</span></h1>
                        <p class="text-xs text-slate-600 dark:text-slate-300 mt-1 font-medium tabular-nums">
                            台灣版 HyperOS &amp; MIUI 更新追蹤 · <time datetime="{now_tw.strftime('%Y-%m-%dT%H:%M+08:00')}">{gen_time}</time> (UTC+8)
                        </p>
                    </div>
                </div>

                <div class="flex items-center gap-2 self-end sm:self-auto">
                    <button type="button" id="themeToggle" aria-label="切換深色或淺色主題"
                        class="min-h-[44px] min-w-[44px] flex items-center justify-center p-2.5 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 transition-colors border border-slate-200 dark:border-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 dark:focus-visible:ring-blue-400">
                        <svg id="themeIconSun" class="w-5 h-5 hidden" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"/></svg>
                        <svg id="themeIconMoon" class="w-5 h-5 hidden" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/></svg>
                    </button>
                </div>
            </div>

            <search class="mt-4 block" aria-label="機型與系統篩選">
                <form id="filterForm" method="GET" action="" class="space-y-3">
                    <div class="flex flex-wrap items-center justify-between gap-2">
                        <fieldset class="sys-segment" aria-label="系統版本篩選">
                            <legend class="sr-only">系統版本篩選</legend>
                            <label class="sys-segment-option is-selected">
                                <input type="radio" name="sys" value="hyperos" class="sr-only" checked>
                                <span class="sys-dot" aria-hidden="true"></span>
                                <span>HyperOS</span>
                                <span class="sys-count tabular-nums">({hyperos_count})</span>
                            </label>
                            <label class="sys-segment-option">
                                <input type="radio" name="sys" value="all" class="sr-only">
                                <span class="sys-dot" aria-hidden="true"></span>
                                <span>全部（HyperOS + MIUI）</span>
                                <span class="sys-count tabular-nums">({total_devices})</span>
                            </label>
                            <label class="sys-segment-option">
                                <input type="radio" name="sys" value="miui" class="sr-only">
                                <span class="sys-dot" aria-hidden="true"></span>
                                <span>MIUI</span>
                                <span class="sys-count tabular-nums">({miui_count})</span>
                            </label>
                        </fieldset>
                    </div>

                    <div class="flex flex-col sm:flex-row gap-2 w-full">
                        <div class="relative flex-grow sm:max-w-sm group">
                            <label for="searchInput" class="sr-only">搜尋機型名稱、代號或版本</label>
                            <input type="search" id="searchInput" name="q" enterkeyhint="search" autocorrect="off" autocapitalize="none" spellcheck="false"
                                class="w-full min-h-[44px] bg-slate-100 dark:bg-slate-800/80 hover:bg-slate-200/60 dark:hover:bg-slate-800 focus:bg-white dark:focus:bg-slate-800 text-slate-800 dark:text-slate-100 py-2.5 pl-10 pr-4 rounded-xl text-sm font-medium focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 dark:focus-visible:ring-blue-400 focus:border-blue-500 dark:focus:border-blue-400 transition-all border border-slate-200 dark:border-slate-700 focus:shadow-sm placeholder-slate-500 dark:placeholder-slate-400"
                                placeholder="搜尋機型名稱、代號或版本...">
                            <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500 dark:text-slate-400 group-focus-within:text-blue-600 dark:group-focus-within:text-blue-400 transition-colors" aria-hidden="true">
                                <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path></svg>
                            </div>
                        </div>

                        <div class="flex flex-wrap gap-2">
                            <label for="brandFilter" class="sr-only">品牌篩選</label>
                            <select id="brandFilter" name="brand" class="min-h-[44px] bg-white dark:bg-slate-800 hover:bg-slate-50 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 py-2.5 px-4 pr-8 rounded-xl text-sm font-semibold focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 dark:focus-visible:ring-blue-400 border border-slate-300 dark:border-slate-600 cursor-pointer transition-all shadow-sm">
                                {brand_options}
                            </select>

                            <label for="daysFilter" class="sr-only">時間範圍篩選</label>
                            <select id="daysFilter" name="days" class="min-h-[44px] bg-white dark:bg-slate-800 hover:bg-slate-50 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 py-2.5 px-4 pr-8 rounded-xl text-sm font-semibold focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 dark:focus-visible:ring-blue-400 border border-slate-300 dark:border-slate-600 cursor-pointer transition-all shadow-sm">
                                <option value="7">7 天</option>
                                <option value="14">14 天</option>
                                <option value="30" selected>30 天</option>
                                <option value="60">60 天</option>
                                <option value="90">90 天</option>
                                <option value="365">1 年</option>
                            </select>

                            <label for="recentFilter" class="min-h-[44px] inline-flex items-center gap-2 cursor-pointer bg-white dark:bg-slate-800 hover:bg-slate-50 dark:hover:bg-slate-700 px-4 py-2.5 rounded-xl text-sm font-semibold transition-all select-none border border-slate-300 dark:border-slate-600 shadow-sm active:scale-95">
                                <input type="checkbox" id="recentFilter" name="recent" value="1" class="filter-checkbox">
                                <span class="text-slate-800 dark:text-slate-100">最近更新</span>
                            </label>
                        </div>
                    </div>
                </form>
            </search>
        </div>
    </header>

    <!-- Stats Bar -->
    <div id="statsBar" class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 mt-6">
        <div class="grid grid-cols-2 sm:grid-cols-4 gap-3" role="region" aria-label="統計摘要">
            <div class="bg-white dark:bg-slate-800 rounded-2xl p-4 ring-1 ring-slate-200 dark:ring-slate-700/50 shadow-sm">
                <div id="statTotal" class="text-2xl font-bold tabular-nums text-slate-900 dark:text-white">{hyperos_count}</div>
                <div class="text-xs text-slate-600 dark:text-slate-300 font-medium mt-0.5">符合機型</div>
            </div>
            <div class="bg-white dark:bg-slate-800 rounded-2xl p-4 ring-1 ring-slate-200 dark:ring-slate-700/50 shadow-sm">
                <div id="stat7d" class="text-2xl font-bold tabular-nums text-emerald-700 dark:text-emerald-400">{default_7d}</div>
                <div class="text-xs text-slate-600 dark:text-slate-300 font-medium mt-0.5">7 天內更新</div>
            </div>
            <div class="bg-white dark:bg-slate-800 rounded-2xl p-4 ring-1 ring-slate-200 dark:ring-slate-700/50 shadow-sm">
                <div id="stat30d" class="text-2xl font-bold tabular-nums text-blue-700 dark:text-blue-400">{default_30d}</div>
                <div class="text-xs text-slate-600 dark:text-slate-300 font-medium mt-0.5">30 天內更新</div>
            </div>
            <div class="bg-white dark:bg-slate-800 rounded-2xl p-4 ring-1 ring-slate-200 dark:ring-slate-700/50 shadow-sm">
                <div id="statBrands" class="text-2xl font-bold tabular-nums text-mi-orange">{default_brand_count}</div>
                <div class="text-xs text-slate-600 dark:text-slate-300 font-medium mt-0.5">品牌數</div>
            </div>
        </div>
    </div>

    <!-- Live region for filter results -->
    <div id="filterStatus" class="sr-only" aria-live="polite" aria-atomic="true"></div>

    <main class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 mt-6 space-y-6" id="content" tabindex="-1">"""]

hyperos_visible_idx = 0

for device in final_list:
    tw = device["tw"]["latest"]
    tw_ver = tw["ver"]
    tw_date = tw["release"]
    tw_history = device["tw"]["history"]
    sys_type = device["system"]
    is_cross_gen = device["cross_gen"]
    is_default_visible = sys_type == "hyperos"

    image_filename = resolve_device_image(device["key"], device["code"])
    if is_default_visible:
        if hyperos_visible_idx < 2:
            img_loading_attr = 'fetchpriority="high"'
        elif hyperos_visible_idx < 4:
            img_loading_attr = ""
        else:
            img_loading_attr = 'loading="lazy"'
        hyperos_visible_idx += 1
    else:
        img_loading_attr = 'loading="lazy"'

    esc_name = html.escape(device["name"], quote=True)
    esc_code = html.escape(device["code"], quote=True)

    if image_filename:
        esc_img = html.escape(image_filename, quote=True)
        loading_part = f" {img_loading_attr}" if img_loading_attr else ""
        device_visual_html = (
            f'<img src="images/{esc_img}" alt="{esc_name} 機身圖" '
            f'width="64" height="80"{loading_part} decoding="async" '
            f'class="h-20 w-16 object-contain flex-shrink-0">'
        )
    else:
        device_visual_html = (
            f'<div class="h-16 w-16 rounded-2xl bg-gradient-to-br from-slate-100 to-slate-200 '
            f'dark:from-slate-700 dark:to-slate-600 flex items-center justify-center text-slate-800 '
            f'dark:text-slate-200 font-bold text-xl flex-shrink-0 shadow-inner" aria-hidden="true">'
            f'{html.escape(device["name"][0])}</div>'
        )

    ago_html = ""
    if tw_date:
        try:
            tw_dt = datetime.strptime(tw_date, "%Y-%m-%d").replace(tzinfo=tz_tw)
            days_ago = (now_tw - tw_dt).days
            threshold_days = get_abandoned_threshold(tw_history)
            is_abandoned = threshold_days > 0 and days_ago > threshold_days

            if is_abandoned:
                ago_html = (
                    f'<span class="text-xs font-medium px-2 py-0.5 rounded mt-1 text-white bg-slate-700 dark:bg-slate-700" '
                    f'aria-label="疑似棄更，已 {days_ago} 天未更新">疑似棄更 ({days_ago} 天)</span>'
                )
            else:
                status_text = f"已過 {days_ago} 天"
                if threshold_days > 0:
                    status_text += f" / 棄更門檻 {threshold_days} 天"
                if days_ago > 90:
                    ago_color = "text-orange-800 bg-orange-100 dark:text-orange-300 dark:bg-orange-950/60"
                elif days_ago > 30:
                    ago_color = "text-slate-700 bg-slate-100 dark:text-slate-200 dark:bg-slate-700"
                else:
                    ago_color = "text-emerald-800 bg-emerald-100 dark:text-emerald-300 dark:bg-emerald-950/60"
                ago_html = f'<span class="text-xs font-medium px-2 py-0.5 rounded mt-1 {ago_color}">{status_text}</span>'
        except ValueError:
            pass

    brand_badges_html = "".join(
        f'<span class="text-[0.6875rem] font-bold text-slate-700 dark:text-slate-200 bg-slate-100 dark:bg-slate-700/80 px-2 py-1 rounded-lg border border-slate-200 dark:border-slate-600 uppercase tracking-wide">{html.escape(b)}</span>'
        for b in device["brands"]
    )

    if sys_type == "hyperos":
        sys_badge_html = (
            '<span class="text-[0.6875rem] font-bold text-orange-800 dark:text-orange-300 '
            'bg-orange-100 dark:bg-orange-950/60 px-2 py-1 rounded-lg border border-orange-200 '
            'dark:border-orange-800/60 tracking-wide" data-sys-badge="hyperos">HyperOS</span>'
        )
        if is_cross_gen:
            sys_badge_html += (
                '<span class="text-[0.6875rem] font-semibold text-amber-800 dark:text-amber-300 '
                'bg-amber-50 dark:bg-amber-950/50 px-2 py-1 rounded-lg border border-amber-200 '
                'dark:border-amber-800/50">跨代（含 MIUI）</span>'
            )
    else:
        sys_badge_html = (
            '<span class="text-[0.6875rem] font-bold text-indigo-800 dark:text-indigo-300 '
            'bg-indigo-100 dark:bg-indigo-950/60 px-2 py-1 rounded-lg border border-indigo-200 '
            'dark:border-indigo-800/60 tracking-wide" data-sys-badge="miui">MIUI</span>'
        )

    tw_card = generate_card_html(device["tw"], "台灣版", "tw")
    gl_card = generate_card_html(device["global"], "國際版", "global", tw)
    others_cards = (
        "".join(
            generate_card_html(other, other["label"], "other", tw)
            for other in device["others"]
        )
        if device["others"]
        else ""
    )

    search_tokens = " ".join(
        t for t in (device["name"], device["name_en"], device["code"], device["key"], tw_ver) if t
    ).lower()
    esc_search = html.escape(search_tokens, quote=True)
    esc_brands = html.escape(",".join(device["brands"]), quote=True)
    esc_date = html.escape(tw_date, quote=True)
    hidden_attr = "" if is_default_visible else " hidden"
    cross_gen_attr = ' data-cross-gen="true"' if is_cross_gen else ""
    date_display = html.escape(tw_date) if tw_date else "—"
    time_html = (
        f'<time datetime="{esc_date}" class="text-sm font-bold tabular-nums text-slate-800 dark:text-slate-100 bg-slate-100 dark:bg-slate-700/80 px-2.5 py-1 rounded-lg border border-slate-200 dark:border-slate-600 font-mono">{date_display}</time>'
        if tw_date
        else '<span class="text-sm font-bold text-slate-800 dark:text-slate-100 bg-slate-100 dark:bg-slate-700/80 px-2.5 py-1 rounded-lg border border-slate-200 dark:border-slate-600 font-mono">—</span>'
    )

    html_parts.append(
        f'<article class="device-card bg-white dark:bg-slate-800 rounded-3xl p-6 shadow-sm ring-1 ring-slate-200/80 dark:ring-slate-700/50 hover:shadow-xl dark:hover:shadow-lg dark:hover:shadow-black/20 hover:ring-slate-300 dark:hover:ring-slate-600/50 transition-all duration-300 transform hover:-translate-y-1"{hidden_attr} '
        f'data-system="{sys_type}"{cross_gen_attr} data-brands="{esc_brands}" data-date="{esc_date}" data-search="{esc_search}" aria-label="{esc_name} 更新資訊">'
        f'<div class="flex flex-col sm:flex-row sm:items-start justify-between gap-4 mb-2">'
        f'<div class="flex items-start gap-4">'
        f"{device_visual_html}"
        f"<div>"
        f'<h2 class="text-xl font-bold text-slate-900 dark:text-white leading-tight device-title tracking-tight">{esc_name}</h2>'
        f'<div class="flex flex-wrap items-center gap-1.5 mt-1.5">'
        f'<span class="text-[0.6875rem] font-mono font-medium text-slate-700 dark:text-slate-200 bg-slate-100 dark:bg-slate-700/80 px-2 py-1 rounded-lg border border-slate-200 dark:border-slate-600 device-code">{esc_code}</span>'
        f"{brand_badges_html}"
        f"{sys_badge_html}"
        f"</div>"
        f"</div>"
        f"</div>"
        f'<div class="flex flex-col items-end flex-shrink-0">'
        f'<div class="flex items-center gap-2">'
        f'<span class="text-xs font-bold text-slate-600 dark:text-slate-300 uppercase tracking-wider">更新於</span>'
        f"{time_html}"
        f"</div>"
        f"{ago_html}"
        f"</div>"
        f"</div>"
        f'<div class="grid grid-cols-1 lg:grid-cols-2 gap-4 mt-6">'
        f"{tw_card}{gl_card}{others_cards}"
        f"</div>"
        f"</article>"
    )

history_json_str = json.dumps(rom_history_store, ensure_ascii=False, separators=(",", ":"))

html_parts.append(f"""
    </main>

    <!-- Empty state -->
    <div id="emptyState" hidden class="max-w-5xl mx-auto px-4 py-20 text-center">
        <svg class="mx-auto h-16 w-16 text-slate-400 dark:text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
        </svg>
        <h2 class="mt-4 text-lg font-semibold text-slate-800 dark:text-slate-200">找不到符合的機型</h2>
        <p class="mt-2 text-sm text-slate-600 dark:text-slate-300">請嘗試調整系統別、搜尋條件或篩選設定</p>
    </div>

    <!-- Back to top button -->
    <button type="button" id="backToTop" class="back-to-top" aria-label="回到頂部">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 15l7-7 7 7"/></svg>
    </button>

    <footer class="mt-20 border-t border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900">
        <div class="max-w-5xl mx-auto px-4 py-12 text-center">
            <p class="text-slate-600 dark:text-slate-300 text-sm font-medium">由 GitHub Actions 自動生成（V3 全量資料）</p>
            <p id="footerSummary" class="text-slate-500 dark:text-slate-400 text-xs mt-2">目前顯示 {hyperos_count} 款機型（全庫共收錄 {total_devices} 款：HyperOS {hyperos_count} 款、MIUI {miui_count} 款）</p>
        </div>
    </footer>

    <!-- ROM History Data -->
    <script id="romHistoryData" type="application/json">{history_json_str}</script>

    <script>
        /* === Theme Toggle (Two-State Override Model) === */
        (function() {{
            const htmlEl = document.documentElement;
            const toggle = document.getElementById('themeToggle');
            const iconSun = document.getElementById('themeIconSun');
            const iconMoon = document.getElementById('themeIconMoon');
            const metaColorScheme = document.querySelector('meta[name="color-scheme"]');
            const darkQuery = window.matchMedia('(prefers-color-scheme: dark)');

            function getStoredScheme() {{
                try {{
                    const v = localStorage.getItem('color-scheme');
                    return (v === 'light' || v === 'dark') ? v : null;
                }} catch (e) {{
                    return null;
                }}
            }}

            function getResolvedScheme() {{
                const stored = getStoredScheme();
                if (stored) return stored;
                return darkQuery.matches ? 'dark' : 'light';
            }}

            function syncThemeUI() {{
                const stored = getStoredScheme();
                const isDark = getResolvedScheme() === 'dark';
                htmlEl.classList.toggle('dark', isDark);
                if (iconSun) iconSun.classList.toggle('hidden', !isDark);
                if (iconMoon) iconMoon.classList.toggle('hidden', isDark);
                if (metaColorScheme) {{
                    metaColorScheme.content = stored || 'light dark';
                }}
            }}

            syncThemeUI();

            // Follow system preference when not pinned; never delete stored override here
            darkQuery.addEventListener('change', () => {{
                if (!getStoredScheme()) {{
                    syncThemeUI();
                }}
            }});

            window.addEventListener('storage', (e) => {{
                if (e.key === 'color-scheme') {{
                    syncThemeUI();
                }}
            }});

            if (toggle) {{
                toggle.addEventListener('click', () => {{
                    const current = getResolvedScheme();
                    const target = current === 'dark' ? 'light' : 'dark';
                    const systemScheme = darkQuery.matches ? 'dark' : 'light';
                    try {{
                        if (target === systemScheme) {{
                            localStorage.removeItem('color-scheme');
                            localStorage.removeItem('theme');
                        }} else {{
                            localStorage.setItem('color-scheme', target);
                        }}
                    }} catch (e) {{}}
                    const isDark = target === 'dark';
                    htmlEl.classList.toggle('dark', isDark);
                    if (iconSun) iconSun.classList.toggle('hidden', !isDark);
                    if (iconMoon) iconMoon.classList.toggle('hidden', isDark);
                    if (metaColorScheme) {{
                        metaColorScheme.content = target === systemScheme ? 'light dark' : target;
                    }}
                }});
            }}
        }})();

        /* === Location-Agnostic Calendar Date Utilities === */
        function parsePlainDateMs(dateStr) {{
            const parts = String(dateStr || '').split('-');
            if (parts.length !== 3) return NaN;
            const y = Number(parts[0]), m = Number(parts[1]), d = Number(parts[2]);
            if (!Number.isInteger(y) || !Number.isInteger(m) || !Number.isInteger(d)) return NaN;
            return Date.UTC(y, m - 1, d);
        }}

        function diffCalendarDays(laterDateStr, earlierDateStr) {{
            if (!laterDateStr || !earlierDateStr) return NaN;
            if (typeof Temporal !== 'undefined' && Temporal.PlainDate) {{
                try {{
                    const later = Temporal.PlainDate.from(laterDateStr);
                    const earlier = Temporal.PlainDate.from(earlierDateStr);
                    return later.since(earlier, {{ largestUnit: 'day' }}).days;
                }} catch (e) {{}}
            }}
            const laterMs = parsePlainDateMs(laterDateStr);
            const earlierMs = parsePlainDateMs(earlierDateStr);
            if (Number.isNaN(laterMs) || Number.isNaN(earlierMs)) return NaN;
            return Math.round((laterMs - earlierMs) / 86400000);
        }}

        function getTodayTaipeiStr() {{
            if (typeof Temporal !== 'undefined' && Temporal.Now) {{
                try {{
                    return Temporal.Now.plainDateISO('Asia/Taipei').toString();
                }} catch (e) {{}}
            }}
            return new Intl.DateTimeFormat('en-CA', {{
                timeZone: 'Asia/Taipei',
                year: 'numeric',
                month: '2-digit',
                day: '2-digit'
            }}).format(new Date());
        }}

        /* === On-Demand History Table Rendering via DOM APIs === */
        let romHistoryCache = null;
        function getRomHistory(panelId) {{
            if (!romHistoryCache) {{
                const dataEl = document.getElementById('romHistoryData');
                if (dataEl) {{
                    try {{
                        romHistoryCache = JSON.parse(dataEl.textContent);
                    }} catch (e) {{
                        romHistoryCache = {{}};
                    }}
                }} else {{
                    romHistoryCache = {{}};
                }}
            }}
            return romHistoryCache[panelId] || null;
        }}

        function createCell(className, textContent) {{
            const td = document.createElement('td');
            td.className = className;
            td.textContent = textContent;
            return td;
        }}

        function renderHistoryTable(container, romList) {{
            if (!romList || !romList.length) return;
            const regionLabel = container.dataset.regionLabel || '版本';
            const capId = `${{container.id}}-cap`;

            const wrapper = document.createElement('div');
            wrapper.className = 'history-table-wrapper focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 rounded-lg';
            wrapper.tabIndex = 0;
            wrapper.setAttribute('role', 'region');
            wrapper.setAttribute('aria-labelledby', capId);

            const table = document.createElement('table');
            table.className = 'w-full text-xs text-left whitespace-nowrap tabular-nums';

            const caption = document.createElement('caption');
            caption.id = capId;
            caption.className = 'sr-only';
            caption.textContent = `${{regionLabel}} 歷史版本紀錄`;
            table.appendChild(caption);

            const thead = document.createElement('thead');
            thead.className = 'text-slate-600 dark:text-slate-300 font-semibold border-b border-slate-200 dark:border-slate-700';
            const headRow = document.createElement('tr');
            const headers = [
                ['版本', 'py-2 pl-2 bg-white dark:bg-slate-800'],
                ['日期', 'py-2 bg-white dark:bg-slate-800'],
                ['間隔', 'py-2 text-center bg-white dark:bg-slate-800'],
                ['Android', 'py-2 text-right bg-white dark:bg-slate-800'],
                ['安全性更新', 'py-2 text-right pr-2 bg-white dark:bg-slate-800'],
            ];
            for (const [label, cls] of headers) {{
                const th = document.createElement('th');
                th.scope = 'col';
                th.className = cls;
                th.textContent = label;
                headRow.appendChild(th);
            }}
            thead.appendChild(headRow);
            table.appendChild(thead);

            const tbody = document.createElement('tbody');
            tbody.className = 'divide-y divide-slate-100 dark:divide-slate-700/50';

            for (let i = 0; i < romList.length; i++) {{
                const [ver, release, android, aspatch] = romList[i];
                const tr = document.createElement('tr');
                tr.className = 'hover:bg-slate-50 dark:hover:bg-slate-700/50 transition-colors';

                tr.appendChild(createCell('py-2.5 pl-2 font-mono text-slate-800 dark:text-slate-200 font-medium', ver));
                tr.appendChild(createCell('py-2.5 text-slate-600 dark:text-slate-300 tabular-nums', release || '—'));

                const intervalTd = document.createElement('td');
                intervalTd.className = 'py-2.5 text-center';
                const badge = document.createElement('span');
                if (i < romList.length - 1) {{
                    const diffDays = diffCalendarDays(release, romList[i + 1][1]);
                    if (!Number.isNaN(diffDays) && diffDays >= 0) {{
                        let colorClass = 'bg-slate-100 text-slate-700 dark:bg-slate-700/80 dark:text-slate-200';
                        if (diffDays > 90) colorClass = 'bg-amber-100 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300';
                        else if (diffDays < 30) colorClass = 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300';
                        badge.className = `px-2 py-0.5 rounded-full text-[0.625rem] font-medium tabular-nums ${{colorClass}}`;
                        badge.textContent = `${{diffDays}} 天`;
                    }} else {{
                        badge.className = 'text-slate-500 dark:text-slate-400 font-medium';
                        badge.textContent = '—';
                    }}
                }} else {{
                    badge.className = 'text-[0.625rem] font-medium text-blue-800 bg-blue-100 dark:text-blue-300 dark:bg-blue-950/60 px-2 py-0.5 rounded-full';
                    badge.textContent = '首版';
                }}
                intervalTd.appendChild(badge);
                tr.appendChild(intervalTd);

                tr.appendChild(createCell('py-2.5 text-right text-slate-600 dark:text-slate-300 tabular-nums', android || '—'));
                tr.appendChild(createCell('py-2.5 text-right pr-2 text-slate-600 dark:text-slate-300 tabular-nums', aspatch || '—'));
                tbody.appendChild(tr);
            }}

            table.appendChild(tbody);
            wrapper.appendChild(table);
            container.replaceChildren(wrapper);
            container.dataset.rendered = 'true';
        }}

        /* === History Toggle (Event Delegation) === */
        function toggleHistory(button) {{
            const panelId = button.getAttribute('aria-controls');
            const historyDiv = panelId ? document.getElementById(panelId) : button.nextElementSibling;
            if (!historyDiv) return;

            if (historyDiv.dataset.rendered !== 'true') {{
                const roms = getRomHistory(historyDiv.id);
                if (roms) {{
                    renderHistoryTable(historyDiv, roms);
                }}
            }}
            const willOpen = historyDiv.hidden;
            historyDiv.hidden = !willOpen;
            button.setAttribute('aria-expanded', String(willOpen));
        }}

        const mainContent = document.getElementById('content');
        mainContent.addEventListener('click', (e) => {{
            const btn = e.target.closest('[data-history-toggle]');
            if (btn) {{
                toggleHistory(btn);
            }}
        }});

        /* === Filtering, Stats Sync & URL Sync === */
        const filterForm = document.getElementById('filterForm');
        const searchInput = document.getElementById('searchInput');
        const brandFilter = document.getElementById('brandFilter');
        const recentFilter = document.getElementById('recentFilter');
        const daysFilter = document.getElementById('daysFilter');
        const sysRadios = Array.from(document.querySelectorAll('input[name="sys"]'));
        const emptyState = document.getElementById('emptyState');
        const filterStatus = document.getElementById('filterStatus');
        const statTotal = document.getElementById('statTotal');
        const stat7d = document.getElementById('stat7d');
        const stat30d = document.getElementById('stat30d');
        const statBrands = document.getElementById('statBrands');
        const footerSummary = document.getElementById('footerSummary');
        const allCards = Array.from(document.querySelectorAll('.device-card'));
        const TOTAL_ALL = {total_devices};
        const TOTAL_HYPEROS = {hyperos_count};
        const TOTAL_MIUI = {miui_count};

        function getSelectedSys() {{
            const checked = sysRadios.find((r) => r.checked);
            return checked ? checked.value : 'hyperos';
        }}

        function syncSysRadioClasses() {{
            for (const radio of sysRadios) {{
                const label = radio.closest('.sys-segment-option');
                if (label) {{
                    label.classList.toggle('is-selected', radio.checked);
                }}
            }}
        }}

        function syncUrlParams(sysVal, queryText, brandVal, isRecent, daysVal) {{
            try {{
                const params = new URLSearchParams();
                if (sysVal !== 'hyperos') params.set('sys', sysVal);
                if (queryText) params.set('q', queryText);
                if (brandVal !== 'all') params.set('brand', brandVal);
                if (isRecent) params.set('days', String(daysVal));
                const qs = params.toString();
                const nextUrl = qs ? `${{window.location.pathname}}?${{qs}}` : window.location.pathname;
                window.history.replaceState(null, '', nextUrl);
            }} catch (e) {{}}
        }}

        function applyFilters(options) {{
            const announce = !options || options.announce !== false;
            const updateUrl = !options || options.updateUrl !== false;

            const selectedSys = getSelectedSys();
            const rawQuery = searchInput.value.trim();
            const searchText = rawQuery.toLowerCase();
            const selectedBrand = brandFilter.value;
            const isRecent = recentFilter.checked;
            const recentDaysThreshold = parseInt(daysFilter.value, 10) || 30;
            const todayStr = getTodayTaipeiStr();

            let visibleCount = 0;
            let count7d = 0;
            let count30d = 0;
            const visibleBrands = new Set();

            for (const card of allCards) {{
                const cardSys = card.dataset.system || 'hyperos';
                const cardBrands = (card.dataset.brands || '').split(',').filter(Boolean);
                const dateStr = card.dataset.date || '';
                const searchIndex = card.dataset.search || '';

                const matchSys = selectedSys === 'all' || cardSys === selectedSys;
                const matchText = !searchText || searchIndex.includes(searchText);
                const matchBrand = selectedBrand === 'all' || cardBrands.includes(selectedBrand);

                const daysDiff = dateStr ? diffCalendarDays(todayStr, dateStr) : NaN;
                let matchRecent = true;
                if (isRecent) {{
                    matchRecent = !Number.isNaN(daysDiff) && daysDiff >= 0 && daysDiff <= recentDaysThreshold;
                }}

                const matched = matchSys && matchText && matchBrand && matchRecent;
                card.hidden = !matched;

                if (matched) {{
                    visibleCount++;
                    if (!Number.isNaN(daysDiff) && daysDiff >= 0) {{
                        if (daysDiff <= 7) count7d++;
                        if (daysDiff <= 30) count30d++;
                    }}
                    for (const b of cardBrands) {{
                        visibleBrands.add(b);
                    }}
                }}
            }}

            if (emptyState) emptyState.hidden = visibleCount > 0;
            if (statTotal) statTotal.textContent = String(visibleCount);
            if (stat7d) stat7d.textContent = String(count7d);
            if (stat30d) stat30d.textContent = String(count30d);
            if (statBrands) statBrands.textContent = String(visibleBrands.size);
            if (footerSummary) {{
                footerSummary.textContent = `目前顯示 ${{visibleCount}} 款機型（全庫共收錄 ${{TOTAL_ALL}} 款：HyperOS ${{TOTAL_HYPEROS}} 款、MIUI ${{TOTAL_MIUI}} 款）`;
            }}

            if (announce && filterStatus) {{
                filterStatus.textContent = `顯示 ${{visibleCount}} / ${{TOTAL_ALL}} 款機型`;
            }}
            if (updateUrl) {{
                syncUrlParams(selectedSys, rawQuery, selectedBrand, isRecent, recentDaysThreshold);
            }}
        }}

        function filterContent(options) {{
            if (typeof window.requestAnimationFrame === 'function') {{
                window.requestAnimationFrame(() => applyFilters(options));
            }} else {{
                applyFilters(options);
            }}
        }}

        if (filterForm) {{
            filterForm.addEventListener('submit', (e) => {{
                e.preventDefault();
                filterContent();
            }});
        }}

        let searchTimer = null;
        searchInput.addEventListener('input', (e) => {{
            if (e.isComposing) return;
            clearTimeout(searchTimer);
            searchTimer = setTimeout(() => filterContent(), 250);
        }});
        searchInput.addEventListener('compositionend', () => {{
            clearTimeout(searchTimer);
            searchTimer = setTimeout(() => filterContent(), 250);
        }});

        for (const radio of sysRadios) {{
            radio.addEventListener('change', () => {{
                syncSysRadioClasses();
                filterContent();
            }});
        }}

        brandFilter.addEventListener('change', () => filterContent());
        recentFilter.addEventListener('change', () => filterContent());
        daysFilter.addEventListener('change', () => {{
            if (recentFilter.checked) filterContent();
        }});

        /* === URL Params Initialization === */
        (function initFromUrl() {{
            try {{
                const urlParams = new URLSearchParams(window.location.search);
                let hasOverrides = false;

                const sysParam = (urlParams.get('sys') || urlParams.get('system') || urlParams.get('os') || '').toLowerCase().trim();
                if (sysParam === 'hyperos' || sysParam === 'all' || sysParam === 'miui') {{
                    for (const radio of sysRadios) {{
                        radio.checked = radio.value === sysParam;
                    }}
                    syncSysRadioClasses();
                    if (sysParam !== 'hyperos') hasOverrides = true;
                }}

                const query = urlParams.get('q');
                if (query) {{
                    searchInput.value = query;
                    hasOverrides = true;
                }}

                const brandParam = urlParams.get('brand');
                if (brandParam) {{
                    const match = Array.from(brandFilter.options).find(
                        (opt) => opt.value.toLowerCase() === brandParam.toLowerCase()
                    );
                    if (match) {{
                        brandFilter.value = match.value;
                        hasOverrides = true;
                    }}
                }}

                const daysParam = urlParams.get('days');
                if (daysParam) {{
                    const days = parseInt(daysParam, 10);
                    if (!Number.isNaN(days) && days > 0) {{
                        const matchDays = Array.from(daysFilter.options).find(
                            (opt) => opt.value === String(days)
                        );
                        if (matchDays) {{
                            daysFilter.value = String(days);
                        }} else {{
                            const newOption = document.createElement('option');
                            newOption.value = String(days);
                            newOption.textContent = `${{days}} 天`;
                            daysFilter.appendChild(newOption);
                            daysFilter.value = String(days);
                        }}
                        recentFilter.checked = true;
                        hasOverrides = true;
                    }}
                }}

                if (hasOverrides) {{
                    applyFilters({{ announce: false, updateUrl: false }});
                }}
            }} catch (e) {{}}
        }})();

        /* === Back to Top via IntersectionObserver === */
        const backToTop = document.getElementById('backToTop');
        const statsBar = document.getElementById('statsBar');
        if (backToTop && statsBar && 'IntersectionObserver' in window) {{
            const observer = new IntersectionObserver((entries) => {{
                for (const entry of entries) {{
                    const scrolledPast = !entry.isIntersecting && entry.boundingClientRect.top < 0;
                    backToTop.classList.toggle('visible', scrolledPast);
                }}
            }}, {{ threshold: 0 }});
            observer.observe(statsBar);
        }}

        if (backToTop) {{
            backToTop.addEventListener('click', () => {{
                const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
                window.scrollTo({{ top: 0, behavior: prefersReducedMotion ? 'auto' : 'smooth' }});
            }});
        }}
    </script>
</body>
</html>
""")

with open(output_file, "w", encoding="utf-8") as f:
    f.write("".join(html_parts))

print(f"[OK] Generated {output_file} with {total_devices} devices (HyperOS: {hyperos_count}, MIUI: {miui_count})")
