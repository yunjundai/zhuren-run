"""
把 assets/cartoon/ 底下所有 PNG 轉成同名的 WebP（保留透明背景）。

遊戲會先載入 .webp，載不到才退回 .png。
所以每次重新產生美術素材之後，都要再執行一次：

    python3 tools/make_webp.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "cartoon"

# 不需要轉換的檔案：檢查用的總覽圖只給人看，遊戲不會載入
SKIP = {"chars_contact.png", "world_contact.png", "chars_back_check.png", "run_cycle_check.png"}


def main():
    total_png = total_webp = 0
    for png in sorted(SRC.rglob("*.png")):
        if png.name in SKIP:
            continue
        webp = png.with_suffix(".webp")
        with Image.open(png) as im:
            im = im.convert("RGBA")
            # quality 88：卡通平塗色塊肉眼看不出差異；method 6：壓得最小
            im.save(webp, "WEBP", quality=88, method=6, alpha_quality=95)
        total_png += png.stat().st_size
        total_webp += webp.stat().st_size
    print(f"PNG 共 {total_png / 1e6:.2f} MB → WebP 共 {total_webp / 1e6:.2f} MB"
          f"（剩 {total_webp / max(1, total_png):.0%}）")


if __name__ == "__main__":
    main()
