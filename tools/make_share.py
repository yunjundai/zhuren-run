"""
產生上線用的圖：
  - img/og_preview.jpg  1200x630，分享到 LINE、FB、IG 時顯示的預覽圖
  - img/icon-180.png、icon-192.png、icon-512.png  手機「加到主畫面」的圖示

素材取自 assets/cartoon/（背景、雲、角色頭像），標題字用系統裡的思源黑體（Noto Sans CJK）。
執行：python3 tools/make_share.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "assets" / "cartoon"
OUT = ROOT / "img"
OUTLINE = (42, 10, 6)

# 一、字型：找一套粗的繁體中文字型，找不到就用 Pillow 內建字型（中文會變方塊，需要自己裝字型）
FONT_CANDIDATES = [
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 3),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 3),
    ("/System/Library/Fonts/PingFang.ttc", 0),
    ("C:/Windows/Fonts/msjhbd.ttc", 0),
]


def font(size):
    for path, index in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size, index=index)
    return ImageFont.load_default()


# 二、綜藝字：粗深色外框 ＋ 白色內框 ＋ 上下漸層
def pop_text(base, xy, text, size, top, bottom, stroke=16):
    f = font(size)
    draw = ImageDraw.Draw(base)
    x, y = xy
    draw.text((x + 6, y + 10), text, font=f, fill=OUTLINE, stroke_width=stroke, stroke_fill=OUTLINE)   # 落地陰影
    draw.text((x, y), text, font=f, fill=OUTLINE, stroke_width=stroke, stroke_fill=OUTLINE)            # 外框
    draw.text((x, y), text, font=f, fill="white", stroke_width=stroke // 2, stroke_fill="white")      # 白內框
    # 漸層填色：先畫字的遮罩，再用漸層圖填進去
    mask = Image.new("L", base.size, 0)
    ImageDraw.Draw(mask).text((x, y), text, font=f, fill=255)
    grad = Image.new("RGB", base.size)
    gd = ImageDraw.Draw(grad)
    box = mask.getbbox() or (0, 0, base.width, base.height)
    for yy in range(box[1], box[3] + 1):
        t = (yy - box[1]) / max(1, box[3] - box[1])
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        gd.line([(0, yy), (base.width, yy)], fill=c)
    base.paste(grad, (0, 0), mask)


def card(im, size, border):
    """把角色頭像放進圓角卡片。"""
    c = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bg = Image.new("RGBA", (size, size), (31, 58, 90, 255))
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], radius=size // 7, fill=255)
    c.paste(bg, (0, 0), m)
    p = im.resize((size - 20, size - 20), Image.LANCZOS)
    c.alpha_composite(p, (10, 14))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([3, 3, size - 4, size - 4], radius=size // 7, outline=OUTLINE, width=8)
    d.rounded_rectangle([10, 10, size - 11, size - 11], radius=size // 8, outline=border, width=4)
    return c


def portrait(key):
    return Image.open(ART / "chars" / key / "portrait.png").convert("RGBA")


# 三、分享預覽圖
def make_og():
    W, H = 1200, 630
    im = Image.new("RGBA", (W, H))
    sky = ImageDraw.Draw(im)
    for y in range(H):   # 天空漸層
        t = y / H
        sky.line([(0, y), (W, y)], fill=(int(47 + 140 * t), int(143 + 90 * t), int(232 + 23 * t), 255))
    clouds = Image.open(ART / "bg" / "clouds.png").convert("RGBA")
    im.alpha_composite(clouds.resize((W, int(clouds.height * W / clouds.width))), (0, 10))
    far = Image.open(ART / "bg" / "bg_far.png").convert("RGBA")
    far = far.resize((int(far.width * 380 / far.height), 380))
    im.alpha_composite(far, (W - far.width + 200, H - 380 - 60))
    # 紅色 PU 跑道斜斜穿過下方（白色分道線）
    rd = ImageDraw.Draw(im)
    rd.polygon([(520, H), (W + 40, H), (W + 40, H - 120), (600, H - 120)], fill=(201, 86, 74), outline=OUTLINE)
    for i in range(7):
        x0 = 520 + i * 115
        rd.line([(x0, H), (x0 + 80 - i * 3, H - 120)], fill=(253, 250, 242), width=5)
    # 左半邊壓暗，讓標題清楚
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(W):
        a = max(0, int(170 * (1 - x / 760)))
        sd.line([(x, 0), (x, H)], fill=(15, 10, 28, a))
    im.alpha_composite(shade)
    # 紅布條標題（運動會風格）
    d = ImageDraw.Draw(im)
    d.line([(110, 0), (130, 70)], fill=(109, 76, 47), width=5); d.line([(560, 0), (540, 70)], fill=(109, 76, 47), width=5)
    d.rectangle([66, 78, 616, 300], fill=(0, 0, 0, 90))
    d.rectangle([56, 66, 606, 288], fill=(198, 40, 40), outline=(127, 16, 16), width=5)
    for x in range(56, 606, 26):
        d.line([(x, 66), (x, 288)], fill=(214, 70, 70), width=2)
    d.text((331, 177), "竹仁跑跑", font=font(150), fill="white", anchor="mm", stroke_width=4, stroke_fill=(127, 16, 16))
    d.text((76, 330), "竹仁國小 年度運動會", font=font(44), fill=(255, 248, 225), stroke_width=8, stroke_fill=(31, 77, 43))
    d = ImageDraw.Draw(im)
    d.text((76, 500), "運動會大亂鬥！繞操場跑三圈，把怪物全部打飛！", font=font(34), fill=(255, 243, 214),
           stroke_width=6, stroke_fill=OUTLINE)
    d.text((76, 556), "★ 免費玩　★ 免下載　★ 手機電腦都能玩", font=font(28), fill=(255, 210, 63),
           stroke_width=5, stroke_fill=OUTLINE)
    # 右邊放角色頭像卡片
    for key, (x, y, s, col) in {
        "arin": (700, 40, 230, (31, 181, 181)), "xiaozhu": (945, 70, 220, (245, 208, 0)),
        "boss": (760, 300, 200, (198, 40, 40)), "minion": (980, 320, 170, (185, 165, 224)),
    }.items():
        c = card(portrait(key), s, col)
        sh = c.split()[3].filter(ImageFilter.GaussianBlur(8))
        shadow = Image.new("RGBA", c.size, (0, 0, 0, 120)); shadow.putalpha(sh.point(lambda v: v // 2))
        im.alpha_composite(shadow, (x + 8, y + 12))
        im.alpha_composite(c, (x, y))
    OUT.mkdir(exist_ok=True)
    im.convert("RGB").save(OUT / "og_preview.jpg", quality=88)


# 四、手機主畫面圖示：阿仁頭像放在湖水綠圓角底上
def make_icons():
    base = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    m = Image.new("L", (512, 512), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, 511, 511], radius=110, fill=255)
    bg = Image.new("RGBA", (512, 512))
    gd = ImageDraw.Draw(bg)
    for y in range(512):
        t = y / 511
        gd.line([(0, y), (511, y)], fill=(int(125 - 94 * t), int(240 - 59 * t), int(201 - 20 * t), 255))
    base.paste(bg, (0, 0), m)
    p = portrait("arin").resize((440, 440), Image.LANCZOS)
    base.alpha_composite(p, (36, 56))
    ImageDraw.Draw(base).rounded_rectangle([6, 6, 505, 505], radius=106, outline=OUTLINE, width=14)
    for s in (512, 192, 180):
        base.resize((s, s), Image.LANCZOS).save(OUT / f"icon-{s}.png")


if __name__ == "__main__":
    make_og()
    make_icons()
    print("已產生 img/og_preview.jpg 與 img/icon-180/192/512.png")
