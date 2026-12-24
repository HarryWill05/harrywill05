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
TRACK_MAX_WIDTH = 796                 # SVG progress track width in px
TRACK_X_START = 132

WISHES = [
    "“Chúc năm mới bình an, mã sạch không bug, vạn sự hanh thông.”",
    "“An khang thịnh vượng — build xanh rờn, deploy không lỗi.”",
    "“Xuân Đinh Mùi 2027: sức khỏe dồi dào, ý tưởng tuôn trào.”",
    "“Cầu chúc một năm commit đều tay, học nhiều điều hay.”",
    "“Đón năm mới rạng rỡ, giữ vững đam mê và thật nhiều may mắn.”",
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
    dot_x = TRACK_X_START + bar_w
    wish = WISHES[today.toordinal() % len(WISHES)]

    if days_left > 1:
        pill = f"Còn {days_left} ngày đến Giao thừa · Đinh Mùi 2027"
        num = str(days_left)
        unit = "NGÀY NỮA"
        title = "Hành trình đón Tết Nguyên Đán Đinh Mùi 2027"
        pct_label = f"{pct}% năm cũ"
    elif days_left == 1:
        pill = "Đêm Giao thừa · Đón Xuân Đinh Mùi 2027"
        num = "01"
        unit = "ĐÊM NAY"
        title = "Đêm Giao thừa — sẵn sàng đón Xuân Đinh Mùi 2027"
        pct_label = "99% năm cũ"
        bar_w = TRACK_MAX_WIDTH - 4
        dot_x = TRACK_X_START + bar_w
    elif days_left == 0:
        pill = "Chúc Mừng Năm Mới · Mùng 1 Đinh Mùi"
        num = "M1"
        unit = "TẾT 2027"
        title = "Chúc Mừng Năm Mới — Mùng 1 Tết Đinh Mùi 2027"
        pct_label = "100% xuân về"
        bar_w = TRACK_MAX_WIDTH
        dot_x = TRACK_X_START + bar_w
    elif days_left in (-1, -2):
        mung = 1 - days_left
        pill = f"Mùng {mung} Tết · An Khang Thịnh Vượng"
        num = f"M{mung}"
        unit = "TẾT 2027"
        title = f"Mùng {mung} Tết Đinh Mùi 2027 — An Khang Thịnh Vượng"
        pct_label = "Xuân Đinh Mùi"
        bar_w = TRACK_MAX_WIDTH
        dot_x = TRACK_X_START + bar_w
    else:
        pill = "Xuân Đinh Mùi 2027 · Vạn Sự Như Ý"
        num = "27"
        unit = "ĐINH MÙI"
        title = "Xuân Đinh Mùi 2027 — Một năm mới rực rỡ &amp; thành công"
        pct_label = "2027"
        bar_w = TRACK_MAX_WIDTH
        dot_x = TRACK_X_START + bar_w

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
    strip_new = replace_attr_by_id(strip_new, "circle", "countdown-dot", "cx", state["dot_x"])
    strip_new = replace_text_by_id(strip_new, "countdown-wish", state["wish"])
    strip_new = replace_text_by_id(strip_new, "countdown-date", state["date_label"])
    strip_changed = strip_new != strip_old
    if strip_changed:
        STRIP_SVG_PATH.write_text(strip_new, encoding="utf-8")

    print(f"Date (GMT+7): {today.isoformat()} | {state['pill']} | {state['pct_label']}")
    print(f"Updated hero-banner.svg={hero_changed}, countdown-strip.svg={strip_changed}")


if __name__ == "__main__":
    main()
