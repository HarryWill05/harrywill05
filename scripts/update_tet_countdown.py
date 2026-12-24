"""Update Tết Nguyên Đán 2027 (Đinh Mùi) countdown in README.md and hero-banner.svg."""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"
HERO_SVG_PATH = ROOT / "assets" / "hero-banner.svg"

VN_TZ = timezone(timedelta(hours=7))
TET_2027 = date(2027, 2, 6)  # Mùng 1 Tết Đinh Mùi 2027 (Thứ Bảy, 06/02/2027)

WISHES = [
    "Chúc mọi người code chạy mượt ngay lần đầu, ít bug, nhiều niềm vui!",
    "An khang thịnh vượng — build xanh rờn, deploy không lỗi!",
    "Chúc năm Đinh Mùi 2027 vạn sự như ý, commit đều tay mỗi ngày!",
    "Năm mới sức khỏe dồi dào, ý tưởng tuôn trào, lì xì ngập ví!",
    "Đón xuân mới bình an, học hỏi thật nhiều và luôn giữ lửa đam mê!",
]


def build_messages(today: date) -> tuple[str, str]:
    days_left = (TET_2027 - today).days
    wish = WISHES[today.toordinal() % len(WISHES)]

    if days_left > 1:
        pill = f"★ CÒN {days_left} NGÀY TỚI TẾT · ĐINH MÙI 2027 ★"
        headline = f"🧨 Còn {days_left} ngày nữa tới Tết Nguyên Đán Đinh Mùi 2027 (06/02/2027)"
    elif days_left == 1:
        pill = "★ ĐÊM GIAO THỪA · ĐÓN XUÂN ĐINH MÙI 2027 ★"
        headline = "🎆 Đêm Giao Thừa rồi! Sẵn sàng đón Tết Nguyên Đán Đinh Mùi 2027!"
    elif days_left == 0:
        pill = "★ CHÚC MỪNG NĂM MỚI · MÙNG 1 ĐINH MÙI ★"
        headline = "🧧 Chúc Mừng Năm Mới — Mùng 1 Tết Đinh Mùi 2027!"
    elif days_left in (-1, -2):
        mung = 1 - days_left
        pill = f"★ MÙNG {mung} TẾT · AN KHANG THỊNH VƯỢNG ★"
        headline = f"🧧 Mùng {mung} Tết Đinh Mùi 2027 — An Khang Thịnh Vượng!"
    else:
        pill = "★ XUÂN ĐINH MÙI 2027 · VẠN SỰ NHƯ Ý ★"
        headline = "🌸 Xuân Đinh Mùi 2027 — Chúc một năm mới rực rỡ &amp; thành công!"

    return pill, f"<strong>{headline}</strong><br />\n  <sub><em>{wish}</em> · Cập nhật tự động: {today.strftime('%d/%m/%Y')} (GMT+7)</sub>"


def update_readme(block_content: str) -> bool:
    text = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        r"(<!-- TET_COUNTDOWN_START -->)(.*?)(<!-- TET_COUNTDOWN_END -->)",
        re.DOTALL,
    )
    new_text, count = pattern.subn(rf"\1\n  {block_content}\n  \3", text)
    if count != 1:
        raise RuntimeError("Could not find unique TET_COUNTDOWN markers in README.md")
    if new_text != text:
        README_PATH.write_text(new_text, encoding="utf-8")
        return True
    return False


def update_hero_svg(pill_text: str) -> bool:
    text = HERO_SVG_PATH.read_text(encoding="utf-8")
    pattern = re.compile(r'(<text id="tet-pill"[^>]*>)(.*?)(</text>)', re.DOTALL)
    new_text, count = pattern.subn(rf"\1{pill_text}\3", text)
    if count != 1:
        raise RuntimeError('Could not find <text id="tet-pill"> in hero-banner.svg')
    if new_text != text:
        HERO_SVG_PATH.write_text(new_text, encoding="utf-8")
        return True
    return False


def main() -> None:
    today = datetime.now(VN_TZ).date()
    pill, block = build_messages(today)
    r_changed = update_readme(block)
    s_changed = update_hero_svg(pill)
    print(f"Date (GMT+7): {today.isoformat()} | pill: {pill}")
    print(f"Updated README.md={r_changed}, hero-banner.svg={s_changed}")


if __name__ == "__main__":
    main()
