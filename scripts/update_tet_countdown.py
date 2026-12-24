"""Update Tết Nguyên Đán 2027 (Đinh Mùi) countdown inside hero-banner.svg and countdown-strip.svg."""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
HERO_SVG_PATH = ROOT / "assets" / "hero-banner.svg"
STRIP_SVG_PATH = ROOT / "assets" / "countdown-strip.svg"

VN_TZ = timezone(timedelta(hours=7))
LUNAR_YEAR_START = date(2026, 2, 17)  # Mùng 1 Tết Bính Ngọ 2026
TET_2027 = date(2027, 2, 6)           # Mùng 1 Tết Đinh Mùi 2027 (Thứ Bảy, 06/02/2027)
TRACK_MAX_WIDTH = 756                 # Pixel EXP bar width inside countdown-strip.svg
TRACK_X_START = 84

WISHES = [
    "♥ Chúc code chạy mượt ngay lần đầu, ít bug, nhiều niềm vui!",
    "♥ An khang thịnh vượng — build xanh rờn, deploy không lỗi!",
    "♥ Xuân Đinh Mùi 2027: sức khỏe dồi dào, ý tưởng tuôn trào!",
    "♥ Chúc một năm mới commit đều tay, học thật nhiều điều hay!",
    "♥ Năm mới bình an, giữ vững đam mê và nhận thật nhiều lì xì!",
]


def replace_text_by_id(svg: str, element_id: str, new_content: str) -> str:
    pattern = re.compile(rf'(<text id="{re.escape(element_id)}"[^>]*>)(.*?)(</text>)', re.DOTALL)
    updated, count = pattern.subn(lambda m: f"{m.group(1)}{new_content}{m.group(3)}", svg)
    if count != 1:
        raise RuntimeError(f'Could not find unique <text id="{element_id}">')
    return updated


def replace_attr_by_id(svg: str, tag: str, element_id: str, attr: str, value: str) -> str:
    pattern = re.compile(
        rf'(<{tag} id="{re.escape(element_id)}"[^>]*\b{re.escape(attr)}=")([^"]*)(")',
        re.DOTALL,
    )
    updated, count = pattern.subn(lambda m: f"{m.group(1)}{value}{m.group(3)}", svg)
    if count != 1:
        raise RuntimeError(f'Could not find {attr} on <{tag} id="{element_id}">')
    return updated


def build_state(today: date) -> dict[str, str]:
    days_left = (TET_2027 - today).days
    total_days = (TET_2027 - LUNAR_YEAR_START).days
    elapsed = max(0, min(total_days, (today - LUNAR_YEAR_START).days))
    pct = round(elapsed / total_days * 100)
    bar_w = max(12, round(elapsed / total_days * TRACK_MAX_WIDTH))
    dot_x = max(TRACK_X_START, TRACK_X_START + bar_w - 4)
    wish = WISHES[today.toordinal() % len(WISHES)]

    if days_left > 1:
        pill = f"★ CÒN {days_left} NGÀY TỚI TẾT · ĐINH MÙI 2027 ★"
        num = str(days_left)
        unit = "NGÀY NỮA"
        title = "QUEST: ĐÓN TẾT NGUYÊN ĐÁN ĐINH MÙI 2027 (06/02/2027)"
        pct_label = f"{pct}%"
    elif days_left == 1:
        pill = "★ ĐÊM GIAO THỪA · ĐÓN XUÂN ĐINH MÙI ★"
        num = "01"
        unit = "ĐÊM NAY"
        title = "QUEST: ĐÊM GIAO THỪA — SẴN SÀNG ĐÓN TẾT 2027!"
        pct_label = "99%"
        bar_w = TRACK_MAX_WIDTH - 4
        dot_x = TRACK_X_START + bar_w - 4
    elif days_left == 0:
        pill = "★ CHÚC MỪNG NĂM MỚI · MÙNG 1 TẾT ★"
        num = "M1"
        unit = "TẾT 2027"
        title = "COMPLETE: MÙNG 1 TẾT ĐINH MÙI 2027 — CHÚC MỪNG NĂM MỚI!"
        pct_label = "100%"
        bar_w = TRACK_MAX_WIDTH
        dot_x = TRACK_X_START + bar_w - 4
    elif days_left in (-1, -2):
        mung = 1 - days_left
        pill = f"★ MÙNG {mung} TẾT · AN KHANG THỊNH VƯỢNG ★"
        num = f"M{mung}"
        unit = "TẾT 2027"
        title = f"EVENT: MÙNG {mung} TẾT ĐINH MÙI 2027 — AN KHANG THỊNH VƯỢNG!"
        pct_label = "MAX"
        bar_w = TRACK_MAX_WIDTH
        dot_x = TRACK_X_START + bar_w - 4
    else:
        pill = "★ XUÂN ĐINH MÙI 2027 · VẠN SỰ NHƯ Ý ★"
        num = "27"
        unit = "ĐINH MÙI"
        title = "SEASON: XUÂN ĐINH MÙI 2027 — VẠN SỰ NHƯ Ý!"
        pct_label = "2027"
        bar_w = TRACK_MAX_WIDTH
        dot_x = TRACK_X_START + bar_w - 4

    return {
        "pill": pill,
        "num": num,
        "unit": unit,
        "title": title,
        "pct_label": pct_label,
        "bar_w": str(bar_w),
        "dot_x": str(dot_x),
        "wish": wish,
        "date_label": f"cập nhật {today.strftime('%d/%m/%Y')} · GMT+7",
    }


def main() -> None:
    today = datetime.now(VN_TZ).date()
    state = build_state(today)

    hero_old = HERO_SVG_PATH.read_text(encoding="utf-8")
    hero_new = replace_text_by_id(hero_old, "tet-pill", state["pill"])
    hero_changed = hero_new != hero_old
    if hero_changed:
        HERO_SVG_PATH.write_text(hero_new, encoding="utf-8")

    strip_old = STRIP_SVG_PATH.read_text(encoding="utf-8")
    strip_new = strip_old
    strip_new = replace_text_by_id(strip_new, "countdown-num", state["num"])
    strip_new = replace_text_by_id(strip_new, "countdown-unit", state["unit"])
    strip_new = replace_text_by_id(strip_new, "countdown-title", state["title"])
    strip_new = replace_text_by_id(strip_new, "countdown-pct", state["pct_label"])
    strip_new = replace_attr_by_id(strip_new, "rect", "countdown-bar", "width", state["bar_w"])
    strip_new = replace_attr_by_id(strip_new, "rect", "countdown-bar-hi", "width", state["bar_w"])
    strip_new = replace_attr_by_id(strip_new, "rect", "countdown-dot", "x", state["dot_x"])
    strip_new = replace_text_by_id(strip_new, "countdown-wish", state["wish"])
    strip_new = replace_text_by_id(strip_new, "countdown-date", state["date_label"])
    strip_changed = strip_new != strip_old
    if strip_changed:
        STRIP_SVG_PATH.write_text(strip_new, encoding="utf-8")

    print(f"Date (GMT+7): {today.isoformat()} | {state['pill']} | {state['pct_label']}")
    print(f"Updated hero-banner.svg={hero_changed}, countdown-strip.svg={strip_changed}")


if __name__ == "__main__":
    main()
