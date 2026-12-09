"""重建竹仁跑跑的道具、投射物、特效與背景。"""
import io
import json
import math
from pathlib import Path
import random
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/cartoon"
INK = "#2a0a06"
CREAM = "#fff1cf"
WHITE = "#fffaf0"
GREEN = "#55bb5b"
GOLD = "#ffdd41"
BLUE = "#43cfff"


# 一、SVG 基本筆畫。預設圓角收筆，色塊陰影與亮面各自獨立。
def path(d, fill, width=0, stroke=INK):
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" '
            'stroke-linejoin="round" stroke-linecap="round"/>')


def ellipse(x, y, rx, ry, fill, width=0):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" '
            f'stroke="{INK}" stroke-width="{width}"/>')


def rect(x, y, w, h, fill, width=0, radius=0):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{INK}" stroke-width="{width}"/>')


def group(content, transform):
    return f'<g transform="{transform}">{content}</g>'


def sign(x, y, label, size):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" '
            'font-family="Noto Sans CJK TC, WenQuanYi Zen Hei, sans-serif" '
            f'font-weight="900" letter-spacing="3" fill="#24564a">{label}</text>')


def shape(points, fill, width=0):
    d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in points) + " Z"
    return path(d, fill, width)


def star(x, y, outer, inner, count, angle, fill, width=0):
    points = []
    for index in range(count * 2):
        a = angle + index * math.pi / count
        r = outer if index % 2 == 0 else inner
        points.append((x + math.cos(a) * r, y + math.sin(a) * r))
    return shape(points, fill, width)


# 二、場邊道具。底座的投影也保留在透明畫布內。
def hurdle(_):
    art = ellipse(110, 138, 98, 8, "#45231538")
    for x in (26, 181):
        art += group(
            path("M-13 129 L-2 119 H22 L31 132 Q31 138 23 138 H-11Z", "#7e95aa", 5)
            + path("M-1 124 L2 44 H16 L16 127Z", CREAM, 5)
            + path("M8 121 L10 49 H15 V125Z", "#bda790"), f"translate({x} 0)")
    art += rect(9, 25, 202, 40, "#f34b46", 6, 7)
    for x in (22, 88, 154):
        art += path(f"M{x} 28 h30 l-10 34 h-30Z", WHITE)
    art += path("M13 53 Q104 58 207 51 V60 Q207 63 202 62 H18 Q13 62 13 58Z", "#72251942")
    return art + path("M18 34 Q66 31 105 34 M139 34 H198", "none", 3, "#fff3cc")


def cone(_):
    return (ellipse(45, 101, 41, 6, "#45231538")
            + path("M9 85 H81 L86 98 Q85 103 78 104 H12 Q5 103 4 98Z", "#f87929", 4)
            + path("M7 97 Q43 100 83 96 L81 101 H12Z", "#bf4824")
            + path("M18 87 L38 12 Q44 3 52 12 L72 87 Q45 96 18 87Z", "#ff8b32", 4)
            + path("M28 53 Q45 57 62 52 L67 70 Q45 77 23 70Z", WHITE)
            + path("M49 14 L70 86 Q61 90 48 90 Q59 69 49 14Z", "#89351a42")
            + path("M41 18 L34 44", "none", 3, "#ffd386"))


TREE_CROWNS = (
    ("M32 200 Q8 171 37 138 Q22 100 66 83 Q72 45 113 50 Q143 21 174 54 Q214 44 222 88 Q254 107 233 144 Q260 182 226 207 Q202 233 162 215 Q120 242 89 220 Q50 233 32 200Z",
     "M32 170 Q57 197 93 188 Q122 215 159 190 Q204 211 239 169 Q249 214 204 221 Q185 226 163 213 Q118 240 88 217 Q47 231 32 199Z",
     "#78d94b", "#51a644", "#d3fa85"),
    ("M25 194 Q7 170 31 146 Q27 115 61 104 Q48 63 88 49 Q101 10 141 20 Q181 18 188 65 Q223 68 218 108 Q254 114 236 156 Q256 188 226 210 Q194 233 160 213 Q119 240 81 219 Q42 229 25 194Z",
     "M24 168 Q53 196 89 186 Q113 211 159 188 Q205 211 241 165 Q247 195 224 207 Q191 229 158 210 Q118 236 81 215 Q37 226 25 192Z",
     "#3fc488", "#2a9569", "#a2efd0"),
    ("M19 188 Q3 154 31 137 Q16 101 54 88 Q83 50 125 74 Q151 42 185 68 Q225 62 226 101 Q260 113 246 149 Q269 185 234 208 Q204 230 166 211 Q129 242 89 223 Q42 238 19 188Z",
     "M16 157 Q51 194 92 185 Q126 215 166 185 Q209 208 249 158 Q260 189 231 205 Q201 228 165 208 Q126 238 89 220 Q41 235 20 187Z",
     "#acd749", "#79a53b", "#ebf691"),
)


def tree(index):
    crown, shadow, base, shade, light = TREE_CROWNS[index]
    return (ellipse(130, 326, 88, 9, "#45231532")
            + path("M86 321 Q108 304 111 268 L112 207 L76 171 L88 159 L128 193 "
                   "L159 155 L173 165 L149 217 Q141 291 175 321 Q132 335 86 321Z", "#bb7645", 6)
            + path("M135 222 Q134 301 169 321 Q148 329 131 326 Q112 282 135 222Z", "#895339")
            + path("M121 242 Q123 278 112 298", "none", 4, "#ebaa66")
            + path(crown, base, 6) + path(shadow, shade)
            + path("M56 122 Q68 104 89 104 M100 85 Q118 68 139 70", "none", 7, light)
            + path("M151 127 Q170 109 191 119 M65 155 Q83 143 101 154", "none", 3, shade))


def bamboo(_):
    art = ellipse(101, 367, 68, 8, "#45231535")
    for x, y, angle, color in ((56, 69, -10, "#8ad24b"), (109, 32, 5, "#bdde52"),
                               (154, 76, 9, "#64b94f"), (78, 113, -4, "#93d84b"),
                               (134, 122, 3, "#a7d74b")):
        length = 364 - y
        stalk = rect(-9, 0, 18, length, color, 4, 6)
        stalk += path(f"M3 4 H7 V{length - 5} H3Z", "#4a943d")
        for node in range(38, length - 10, 53):
            stalk += path(f"M-10 {node} q9 5 20 0", "none", 3)
        art += group(stalk, f"translate({x} {y}) rotate({angle} 0 {length})")
    art += path("M31 92 Q39 91 52 105 M104 71 L113 77 M159 80 L148 101 "
                "M51 160 L56 154 M70 232 L78 223 M144 236 L138 244 M104 77 L84 57",
                "none", 3, "#437543")
    leaf = (path("M0 0 Q22 -32 55 -25 Q34 -5 0 0Z", "#4dc76d", 3)
            + path("M5 -2 Q30 -10 50 -23 Q29 -10 5 -2Z", "#b2ed76"))
    for x, y, angle, scale in ((33, 91, -14, -.55), (56, 154, 4, 1), (113, 77, -19, 1),
                                (105, 122, 9, -1), (144, 174, -5, 0.9), (78, 223, 2, -1),
                                (138, 244, 9, 1), (84, 274, 13, -0.8),
                                (148, 101, -18, 0.8), (104, 55, -9, -.57)):
        art += group(leaf, f"translate({x} {y}) rotate({angle}) scale({scale} 1)")
    return art + path("M48 361 Q68 348 82 361 Q105 345 125 361 Q144 348 158 364", "none", 5, "#3d8b50")


def bleachers(_):
    rng = random.Random(19)
    art = (ellipse(260, 246, 239, 9, "#45231538")
           + path("M51 73 H469 L508 222 Q500 244 465 245 H55 Q19 244 12 225Z", "#a7b7c7", 6)
           + path("M13 225 Q258 237 507 221 L493 241 Q252 251 28 241Z", "#788b9f"))
    colors = ("#f76057", "#fac742", "#259cd8", "#a574e4", "#37bf9b", "#fa8e44")
    for row, (y, count, left) in enumerate(((71, 12, 62), (121, 13, 51), (171, 14, 40))):
        art += path(f"M{left-9} {y+24} H{529-left} L{535-left} {y+47} H{left-15}Z", "#dbe4e9", 3)
        for seat in range(count):
            x = left + 17 + seat * (486 - 2 * left) / (count - 1)
            color = colors[(seat + 2 * row) % len(colors)]
            skin = rng.choice(("#f7bb88", "#d99266", "#a76043", "#ffdaad"))
            hand = rng.choice((7, 13, 22))
            silhouette = (path(f"M-7 17 L-15 {hand} M7 17 L16 5", "none", 5)
                          + path(f"M-7 17 L-15 {hand} M7 17 L16 5", "none", 2, skin)
                          + path("M-11 33 Q-10 11 0 11 Q10 11 11 33Z", color, 2.5)
                          + ellipse(0, 5, 8, 9, skin, 2.5)
                          + path("M-7 3 Q-4 -8 5 -3 Q9 -1 8 3 Q1 0 -7 3Z", "#422226"))
            art += group(silhouette, f"translate({x} {y - rng.randint(0, 9)})")
    return art + path("M22 218 Q262 225 498 215 L502 226 Q260 240 18 228Z", "#f1efdc", 5)


def flag(frame):
    cloth = ("M42 25 Q59 16 75 31 L43 63Z" if frame == 0
             else "M42 25 Q53 30 75 22 Q64 45 43 59Z")
    stripe = ("M55 24 Q66 23 75 31 L61 44 Q53 39 50 39Z" if frame == 0
              else "M56 27 Q64 26 74 23 Q69 34 60 43 L50 40Z")
    return (ellipse(40, 208, 32, 7, "#45231538")
            + path("M17 207 L24 194 H56 L64 207 Q41 216 17 207Z", "#828fa5", 4)
            + path("M39 197 L40 17", "none", 8)
            + path("M39 195 L40 18", "none", 3, "#f6d489")
            + path(cloth, "#ff6272", 4) + path(stripe, GOLD)
            + path("M44 42 Q48 44 55 46 L44 55Z", "#b83e68")
            + ellipse(40, 15, 6, 7, GOLD, 3))


def stage(_):
    art = (ellipse(300, 348, 282, 9, "#45231538")
           + rect(61, 113, 478, 198, CREAM, 7, 8)
           + path("M506 116 H535 V311 H63 V276 H506Z", "#d4bb98")
           + rect(152, 127, 296, 137, "#ffe8b7", 4, 9)
           + rect(174, 140, 252, 105, "#fff9dc", 3, 13)
           + sign(300, 225, "竹仁", 79))
    for x in (96, 489):
        art += rect(x - 11, 124, 22, 178, "#fff8db", 4, 4)
        art += rect(x + 2, 128, 6, 170, "#ddc59a")
    art += (path("M36 112 L95 48 Q112 38 137 40 H469 Q489 39 505 50 L565 112 "
                 "Q544 135 493 133 H109 Q63 133 36 112Z", "#49b477", 7)
            + path("M40 112 Q279 116 560 112 Q541 130 493 130 H109 Q61 130 40 112Z", "#286e50")
            + path("M92 63 Q296 55 509 63", "none", 5, "#94eb9c"))
    for x in range(121, 497, 44):
        art += path(f"M{x} 66 l{(x-300)//15} 35", "none", 3, "#347e56")
    return (art + path("M49 295 H551 L568 320 H32Z", "#f2ca9e", 6)
            + path("M32 320 H568 L582 344 H18Z", "#ddaf83", 6)
            + path("M37 323 H562 M63 299 H537", "none", 4, "#fff1ce")
            + path("M254 276 h92", "none", 4, "#b39c77"))


# 三、投射物。重點放在縮小後仍辨識得出的輪廓。
def shoot(frame):
    top = (path("M16 82 Q21 54 49 9 Q73 43 83 81 Q52 100 16 82Z", "#efc35b", 4)
           + path("M49 14 Q64 61 60 88 Q74 87 80 80 Q72 47 49 14Z", "#c18c3a")
           + path("M25 61 Q45 68 70 45 Q75 56 77 65 Q54 86 21 76Z", "#80c75a", 3)
           + path("M36 42 Q51 45 59 32 L53 22 Q47 32 41 33Z", "#85c857", 2.5)
           + path("M31 70 Q42 72 55 65 M43 48 L39 55", "none", 3, "#fff0a5"))
    art = ellipse(48, 85, 41, 8, "#795040", 3)
    pose = "translate(12 44) scale(.75 .5)" if frame == 0 else "translate(0 -3)"
    art += group(top, pose)
    return art + path("M9 85 l7 -5 l9 6 l13 -3 l13 7 l16 -5 l9 1 l10 -4", "none", 3, "#e2a263")


def shuttle(_):
    return (path("M24 57 L29 24 Q33 11 43 20 Q48 7 58 14 Q66 5 73 15 "
                 "Q81 12 85 21 Q88 31 81 38 L50 69Z", WHITE, 4)
            + path("M30 53 Q58 42 83 25 Q85 31 79 37 L49 66Z", "#bacbdb")
            + path("M33 55 L43 20 M42 60 L58 15 M48 61 L73 16", "none", 2.5, "#765870")
            + path("M24 55 Q39 55 52 68 L39 83 Q25 92 15 81 Q6 71 24 55Z", "#ffc45d", 4)
            + path("M10 72 Q22 78 39 76 L37 82 Q22 89 13 78Z", "#d48c42")
            + path("M18 65 Q22 61 27 61", "none", 3, "#fff2bc"))


def bag(_):
    return (path("M35 22 Q31 7 49 8 Q66 7 64 24", "none", 6)
            + path("M25 25 Q14 28 10 64 Q11 82 26 83 M72 24 Q88 28 88 67 Q86 80 76 82", "none", 5)
            + path("M22 76 L23 40 Q20 18 49 17 Q74 18 77 39 L81 75 Q81 89 67 89 H34 Q19 88 22 76Z", "#a45cfa", 4)
            + path("M69 31 Q76 38 77 62 L79 76 Q80 85 67 87 H33 Q62 77 69 31Z", "#7841bf")
            + rect(31, 52, 39, 28, "#ff8c54", 3.5, 8)
            + path("M35 61 H65 M59 61 v7", "none", 2.5)
            + path("M30 38 Q35 26 49 26", "none", 4, "#e6b2ff")
            + star(49, 41, 8, 4, 5, -math.pi/2, GOLD))


def balloon(_):
    return (path("M53 20 L50 10 Q54 3 62 9 L62 23 Q80 32 81 56 "
                 "Q83 84 54 88 Q23 89 16 66 Q8 40 33 27Z", "#41caff", 4)
            + path("M21 66 Q60 80 77 48 Q88 84 54 86 Q27 88 21 66Z", "#238fdd")
            + path("M25 48 Q32 36 44 35 M24 56 l-1 3", "none", 5, "#c1faff")
            + path("M49 18 Q55 14 62 20", "none", 3))


def pepper(_):
    return (path("M44 28 Q53 19 46 10 Q50 4 57 9 Q65 17 58 30Z", "#82bf51", 4)
            + path("M45 30 Q15 19 12 46 Q9 70 21 82 Q38 91 47 83 "
                   "Q61 93 74 80 Q86 67 84 45 Q82 17 56 27Z", "#51d556", 4)
            + path("M17 57 Q29 77 45 68 Q62 83 80 57 Q79 77 68 83 Q56 90 47 81 Q24 95 17 71Z", "#2ca048")
            + path("M36 33 Q26 48 30 65 M60 33 Q70 51 64 66", "none", 3, "#258344")
            + path("M22 51 Q22 41 27 37 M52 39 Q56 45 55 50", "none", 4, "#b6f47b"))


def carrot(_):
    return (path("M65 33 Q61 24 65 11 Q69 8 73 16 L74 25 Q79 8 86 12 "
                 "Q91 16 81 29 Q93 23 94 30 Q90 37 77 39Z", "#67d765", 3.5)
            + path("M9 84 Q13 72 42 36 Q55 17 70 28 Q84 37 77 48 "
                   "Q65 69 12 89 Q7 91 9 84Z", "#ff9136", 4)
            + path("M13 85 Q53 61 71 32 Q83 39 74 48 Q60 67 13 87Z", "#cf5728")
            + path("M46 33 q5 0 9 5 M29 55 q5 1 8 5 M53 58 q-1 -5 -5 -7", "none", 2.5)
            + path("M34 53 L47 39", "none", 3, "#ffd973"))


def zzz(_):
    return (ellipse(43, 53, 32, 33, "#d6caff", 4)
            + path("M16 58 Q37 80 69 62 Q61 84 42 84 Q22 83 16 58Z", "#ab9aee")
            + path("M20 44 Q25 32 36 30", "none", 5, "#fff9ff")
            + path("M32 45 H54 L34 65 H56", "none", 5, "#654aa8")
            + ellipse(78, 19, 10, 10, "#ded2ff", 3)
            + path("M74 16 H81 L75 22 H81", "none", 1.7, "#654aa8")
            + ellipse(84, 71, 5, 5, "#e9dfff", 2))


def spark(_):
    return (star(48, 48, 43, 30, 9, .16, "#ffb22c", 4)
            + ellipse(48, 48, 27, 27, GOLD, 3)
            + path("M48 22 L31 51 H46 L40 75 L66 42 H50 L56 22Z", "#fffbd1", 2.5)
            + path("M26 41 Q29 32 36 29", "none", 3, "#fffbd1"))


# 四、特效循序擴散。末格留下分散的碎光、塵粒或水珠。
def hit(frame):
    art = ""
    if frame < 3:
        art += star(96, 96, (52, 79, 66)[frame], (25, 34, 24)[frame],
                    9, -.24 + .21 * frame, "#ff913b", 6)
        art += star(96, 96, (40, 60, 47)[frame], (19, 26, 20)[frame],
                    8, -.42 + .24 * frame, "#ffdf4a")
        art += star(96, 96, (32, 46, 34)[frame], (13, 19, 13)[frame], 6, .2, "#fffbe6")
    for index in range(7):
        angle = index * math.tau / 7 + .2
        x = 96 + (53 + frame * 10) * math.cos(angle)
        y = 96 + (53 + frame * 10) * math.sin(angle)
        art += star(x, y, (10, 9, 8, 5)[frame], 3, 4, angle, GOLD, 2)
    return art


def dust(frame):
    art = ellipse(64, 101, 26 + frame * 8, 7, "#8d594b32")
    scale = (0.67, 0.9, 1, 0.63)[frame]
    puff = (path("M18 90 Q6 77 22 68 Q12 51 35 47 Q41 28 59 44 Q79 25 89 52 "
                 "Q112 48 109 69 Q128 82 109 96 Q89 105 76 94 Q58 109 45 96 Q21 105 18 90Z", "#f6d2a4", 4.5)
            + path("M16 80 Q31 94 49 81 Q67 98 82 82 Q103 92 116 76 Q125 91 107 96 "
                   "Q91 105 76 92 Q60 107 45 94 Q26 105 18 89Z", "#cfa481")
            + path("M30 63 Q36 54 46 57 M55 51 Q63 47 71 53", "none", 3, "#fff0ce"))
    if frame < 3:
        art += group(puff, f"translate({64*(1-scale)} {99*(1-scale)-frame*4}) scale({scale})")
    else:
        art += group(puff, "translate(22 54) scale(.45)")
        art += group(puff, "translate(70 55) scale(.39)")
    for x, y in ((12, 72), (48, 33), (106, 42), (117, 86)):
        art += ellipse(x, y + (2-frame)*7, 3 + (frame % 2), 3, "#e5ba92", 2)
    return art


def splash(frame):
    width = (34, 53, 66, 70)[frame]
    art = ellipse(80, 127, width, 12 - frame, "#31bffa", 4)
    art += ellipse(80, 125, width * .66, 5, "#acf5ff")
    if frame < 3:
        crown = (path("M21 113 Q35 100 33 60 Q45 68 55 92 Q66 83 69 29 Q84 34 89 82 "
                      "Q103 91 124 54 Q136 77 113 115 Q88 133 21 113Z", "#41ccff", 5)
                 + path("M24 111 Q57 106 69 94 Q94 120 129 75 Q120 108 111 114 Q80 129 24 111Z", "#248ed8")
                 + path("M46 96 Q53 103 60 98 M76 58 L78 74 M110 92 L119 79", "none", 4, "#d6fbff"))
        sx, sy = ((.62, .56), (.88, 1), (1, .73))[frame]
        art += group(crown, f"translate({80*(1-sx)} {121*(1-sy)}) scale({sx} {sy})")
    for index, (x, y, angle) in enumerate(((26, 66, -28), (52, 40, -20), (108, 35, 24), (134, 66, 32))):
        x = 80 + (x - 80) * (.63 + frame * .17)
        y += (14, 0, -14, 16)[frame]
        drop = path("M0 -9 Q-9 1 -6 6 Q0 12 6 6 Q9 1 0 -9Z", BLUE, 2.5)
        art += group(drop, f"translate({x} {y}) rotate({angle}) scale({1-.08*index})")
    return art


def ring(_):
    return (f'<ellipse cx="128" cy="66" rx="117" ry="39" fill="none" stroke="{INK}" stroke-width="12"/>'
            '<ellipse cx="128" cy="66" rx="117" ry="39" fill="none" stroke="#ffab43" stroke-width="7"/>'
            '<ellipse cx="128" cy="66" rx="101" ry="30" fill="none" stroke="#ffdd6b" stroke-width="3"/>'
            + path("M20 52 Q36 38 62 33 M143 29 Q194 31 219 47 M167 100 Q195 96 212 87", "none", 4, "#fff7bb")
            + path("M6 89 L18 86 M232 40 L248 36 M216 105 L232 110", "none", 4, "#e28e3b"))


def bolt(frame):
    art = ""
    for index in range(7):
        angle = .22 + frame * .29 + index * math.tau / 7
        points = []
        for step, (offset, radius) in enumerate(((-.36, 90), (-.18, 112), (-.09, 94),
                                                 (.08, 109), (.12, 91), (.34, 106))):
            r = radius + (5 if (index + step + frame) % 3 == 0 else 0)
            points.append((128 + math.cos(angle + offset) * r, 128 + math.sin(angle + offset) * r))
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
        art += path(d, "none", 11) + path(d, "none", 7, GOLD) + path(d, "none", 2.5, "#fffabd")
        x, y = 128 + math.cos(angle) * 68, 128 + math.sin(angle) * 68
        art += star(x, y, 9 if index % 2 else 12, 3, 4, angle, "#fff7a4", 2)
    return art


# 五、遠景。校舍從矮翼樓向中間抬高，兩側以能平移接合的草坡收邊。
def window(x, y, w, h):
    return (rect(x, y, w, h, "#70ceef", 4, 4)
            + path(f"M{x+3} {y+4} h{w-6} l-{h-8} {h-8} h-{w-h+2}Z", "#b4eff9")
            + path(f"M{x+w/2} {y+2} v{h-4} M{x+2} {y+h/2} h{w-4}", "none", 2.5, "#2b6381")
            + path(f"M{x-3} {y+h+3} h{w+6}", "none", 4, "#ad936c"))


def school_wing(x, y, w, h, bays):
    art = rect(x, y, w, h, "#fff0ce", 6, 4)
    art += rect(x + w - 26, y + 4, 21, h - 8, "#d9be9c")
    for level in (y + 36, y + 111):
        for bay in range(bays):
            step = (w - 42) / bays
            art += window(x + 21 + step * bay, level, round(step - 17), 45)
        art += path(f"M{x+6} {level+55} H{x+w-7}", "none", 4, "#d4b998")
    roof = f"M{x-18} {y+5} L{x+14} {y-32} H{x+w-13} L{x+w+18} {y+5}Z"
    art += path(roof, "#4aa987", 6)
    art += path(f"M{x-15} {y+4} H{x+w+15} V{y+17} H{x-15}Z", "#307964", 4)
    art += path(f"M{x+20} {y-23} H{x+w-20}", "none", 4, "#a3e8ac")
    return art


def far(_):
    art = (path("M-10 362 H8 C72 362 121 314 205 327 Q292 340 350 315 "
                "Q460 280 592 327 Q711 363 826 324 Q945 293 1061 328 Q1176 354 1263 322 "
                "C1382 288 1468 362 1528 362 H1546 V522 H-10Z", "#a7dc73")
           + school_wing(264, 219, 448, 192, 6)
           + school_wing(846, 202, 428, 209, 6)
           + rect(616, 126, 306, 296, "#fff1cf", 7, 5)
           + rect(885, 130, 32, 285, "#d8be9c")
           + path("M593 126 L647 83 Q769 69 888 83 L944 126Z", "#459f79", 7)
           + path("M594 126 H943 V142 H594Z", "#2f765d", 5)
           + path("M650 93 Q763 81 884 93", "none", 5, "#a9e8a5")
           + rect(648, 155, 241, 63, "#fbe3a6", 4, 9)
           + sign(769, 200, "竹仁國小", 46))
    for x in (647, 816):
        for y in (238, 311):
            art += window(x, y, 70, 45)
    art += (rect(731, 295, 75, 116, "#5bb5ce", 5, 5)
            + path("M734 306 H804 M768 308 V407", "none", 4, "#337491")
            + path("M710 290 L735 270 H803 L827 290Z", "#83c283", 5)
            + path("M719 409 H819 L835 422 H705Z", "#cfaf8a", 4))
    for x, y, size, index in ((52, 319, .45, 1), (166, 281, .52, 0), (304, 324, .33, 2),
                              (452, 349, .24, 1), (522, 316, .34, 0), (914, 328, .29, 2),
                              (1076, 316, .39, 0), (1236, 273, .55, 1), (1383, 311, .47, 2)):
        art += group(tree(index), f"translate({x} {y}) scale({size})")
    for x, y, size in ((109, 318, .34), (343, 277, .51), (411, 318, .4),
                        (1178, 292, .48), (1340, 289, .5), (1453, 327, .35)):
        art += group(bamboo(0), f"translate({x} {y}) scale({size})")
    art += (path("M-12 452 H14 C87 452 110 420 189 440 Q242 451 313 427 Q368 412 427 447 "
                 "Q515 463 586 434 Q652 417 723 443 Q787 456 853 439 Q942 416 1009 445 "
                 "Q1075 456 1141 436 Q1217 407 1281 439 Q1349 457 1404 435 "
                 "C1466 423 1477 452 1522 452 H1548 V524 H-12Z", "#68ba61", 5, "#376c47")
            + path("M-10 490 H14 Q105 488 183 480 Q251 476 326 490 Q403 504 510 484 "
                   "Q610 462 731 486 Q818 505 944 481 Q1058 462 1151 487 Q1213 501 1317 478 "
                   "Q1400 468 1488 487 Q1507 490 1522 490 H1546 V523 H-10Z", "#499c58"))
    for x, y in ((46, 473), (215, 485), (284, 460), (461, 467), (610, 467), (674, 478),
                  (867, 479), (1040, 476), (1158, 471), (1285, 471), (1435, 468)):
        art += path(f"M{x} {y} q5 -9 10 -11 M{x+9} {y+1} q6 -8 12 -8", "none", 3, "#a9dc78")
    return art


def clouds(_):
    cloud = (path("M8 74 Q7 47 39 49 Q43 22 72 23 Q97 1 124 24 Q148 19 161 43 "
                  "Q184 38 194 53 Q205 57 226 57 H284 Q311 57 322 71 "
                  "Q333 93 300 96 H52 Q9 98 8 74Z", WHITE, 5)
             + path("M12 76 Q35 88 61 77 Q91 90 120 79 Q148 88 173 80 "
                    "Q202 89 232 83 H319 Q314 92 299 93 H54 Q21 94 12 76Z", "#d0e6f3")
             + path("M45 57 Q52 36 73 37 M91 31 Q106 22 118 33", "none", 4, "#ffffff"))
    art = ""
    # 平移一個圖塊寬度複製跨界的雲，接縫穿過水平雲底及平頂色塊。
    for x, y, scale in ((-247, 27, 1), (777, 27, 1), (115, 119, .64),
                        (350, 34, 1.03), (647, 136, .76)):
        art += group(cloud, f"translate({x} {y}) scale({scale})")
    return art


# 六、匯出橫向圖集、離線預覽與含每格的檢查圖。
# 單格與多格的 w/h 都記錄單格尺寸，PNG 寬度另外乘格數。
SPECS = {
    "props": {
        "hurdle": (220, 150, 1, 1, hurdle, 144),
        "cone": (90, 110, 1, 1, cone, 105),
        "tree1": (260, 340, 1, 1, lambda _: tree(0), 330),
        "tree2": (260, 340, 1, 1, lambda _: tree(1), 330),
        "tree3": (260, 340, 1, 1, lambda _: tree(2), 330),
        "bamboo": (200, 380, 1, 1, bamboo, 369),
        "bleachers": (520, 260, 1, 1, bleachers, 248),
        "flag": (80, 220, 2, 4, flag, 214),
        "stage": (600, 360, 1, 1, stage, 348),
    },
    "proj": {
        "shoot": (96, 96, 2, 7, shoot), "shuttle": (96, 96, 1, 1, shuttle),
        "bag": (96, 96, 1, 1, bag), "balloon": (96, 96, 1, 1, balloon),
        "pepper": (96, 96, 1, 1, pepper), "carrot": (96, 96, 1, 1, carrot),
        "zzz": (96, 96, 1, 1, zzz), "spark": (96, 96, 1, 1, spark),
    },
    "fx": {
        "hit": (192, 192, 4, 16, hit), "dust": (128, 128, 4, 12, dust),
        "splash": (160, 160, 4, 14, splash), "ring": (256, 128, 1, 1, ring),
        "bolt": (256, 256, 2, 10, bolt),
    },
    "bg": {"far": (1536, 512, 1, 1, far), "clouds": (1024, 256, 1, 1, clouds)},
}

PREVIEW = """<!doctype html>
<html lang="zh-Hant">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>竹仁跑跑素材預覽</title>
<style>
body{margin:2rem auto;padding:0 1rem;max-width:1100px;background:#182b36;color:#f7f3de;font:1rem system-ui,sans-serif}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:1rem}
figure{margin:0;border:1px solid #4c6572;border-radius:12px;overflow:hidden;background:#223844}
.viewport{height:170px;display:grid;place-items:center;background:repeating-conic-gradient(#dce5dc 0% 25%,#f4f6ee 0% 50%) 0 0/24px 24px}
canvas{max-width:100%;max-height:100%;object-fit:contain}
figcaption{padding:.65rem}
</style>
<h1>竹仁跑跑素材預覽</h1>
<button type="button" id="toggle">暫停動畫</button>
<main></main>
<script src="atlas_world.js"></script>
<script>
const titles = {props:"道具", proj:"投射物", fx:"特效", bg:"背景"};
const sprites = [];
const toggle = document.querySelector("#toggle");
let paused = false;
let elapsed = 0;
let previous;
toggle.onclick = () => {
  paused = !paused;
  toggle.textContent = paused ? "播放動畫" : "暫停動畫";
};
for (const [category, entries] of Object.entries(window.ATLAS_WORLD)) {
  const heading = document.createElement("h2");
  heading.textContent = titles[category];
  const section = document.createElement("section");
  document.querySelector("main").append(heading, section);
  for (const [name, spec] of Object.entries(entries)) {
    const figure = document.createElement("figure");
    const viewport = document.createElement("div");
    viewport.className = "viewport";
    const canvas = document.createElement("canvas");
    const caption = document.createElement("figcaption");
    canvas.width = spec.frameW ?? spec.w;
    canvas.height = spec.frameH ?? spec.h;
    caption.textContent = spec.frames > 1 ? name + " · " + spec.frames + " 格 / " + spec.fps + " fps" : name;
    viewport.append(canvas);
    figure.append(viewport, caption);
    section.append(figure);
    const image = new Image();
    image.onload = () => sprites.push({ image, canvas, spec, ctx: canvas.getContext("2d"), drawn: -1 });
    image.onerror = () => { caption.textContent += "（載入失敗）"; };
    image.src = "../../" + spec.src;
  }
}
function animate(now) {
  if (!paused && previous !== undefined) elapsed += now - previous;
  previous = now;
  for (const sprite of sprites) {
    const {image, canvas, spec, ctx} = sprite;
    const frame = Math.floor(elapsed * spec.fps / 1000) % spec.frames;
    if (sprite.drawn === frame) continue;
    const {width, height} = canvas;
    ctx.clearRect(0, 0, width, height);
    ctx.drawImage(image, frame * width, 0, width, height, 0, 0, width, height);
    sprite.drawn = frame;
  }
  requestAnimationFrame(animate);
}
requestAnimationFrame(animate);
</script>
</html>
"""


def rasterize(w, h, art):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{art}</svg>'
    png = subprocess.run(["rsvg-convert"], input=svg.encode(), check=True, stdout=subprocess.PIPE)
    with Image.open(io.BytesIO(png.stdout)) as image:
        return image.convert("RGBA")


def contact_sheet(categories):
    width, tile_w, tile_h, columns = 1120, 134, 126, 8
    height = 66 + sum(42 + tile_h * math.ceil(len(entries)/columns)
                      for entries in categories.values())
    page = Image.new("RGBA", (width, height), "#182b36")
    draw = ImageDraw.Draw(page)
    draw.text((24, 18), "ZHUREN RUN  /  WORLD SPRITES", fill="#fff4d5", font=ImageFont.load_default(size=23))
    y = 62
    label = ImageFont.load_default(size=13)
    for category, entries in categories.items():
        draw.text((24, y), category.upper(), fill="#a9e8ba", font=ImageFont.load_default(size=17))
        y += 29
        for index, (name, frame) in enumerate(entries):
            left = 24 + index % columns * tile_w
            top = y + index // columns * tile_h
            for row in range(8):
                for col in range(10):
                    x, yy = left + col * 12, top + row * 12
                    color = "#dce5dc" if (row + col) % 2 else "#f4f6ee"
                    draw.rectangle((x, yy, x + 11, yy + 11), fill=color)
            frame.thumbnail((116, 92), Image.Resampling.LANCZOS)
            page.alpha_composite(frame, (left + (120-frame.width)//2, top + (96-frame.height)//2))
            draw.text((left, top + 100), name, fill="#fff4d5", font=label)
        y += 13 + tile_h * math.ceil(len(entries)/columns)
    page.convert("RGB").save(OUT / "world_contact.png")


def main():
    atlas, contact = {}, {}
    for category, entries in SPECS.items():
        folder = OUT / category
        folder.mkdir(parents=True, exist_ok=True)
        atlas[category], contact[category] = {}, []
        for name, (w, h, count, fps, draw, *anchor) in entries.items():
            filename = "bg_far.png" if category == "bg" and name == "far" else f"{name}.png"
            sheet = Image.new("RGBA", (w * count, h))
            for index in range(count):
                frame = rasterize(w, h, draw(index))
                sheet.paste(frame, (w * index, 0))
                label = name if count == 1 else f"{name} {index+1}/{count}"
                contact[category].append((label, frame))
            sheet.save(folder / filename)
            src = (folder / filename).relative_to(ROOT).as_posix()
            entry = dict(src=src, w=w, h=h, frames=count, fps=fps)
            if count > 1 or category == "fx":
                entry.update(frameW=w, frameH=h)
            if anchor:
                entry.update(anchorX=w // 2, anchorY=anchor[0])
            atlas[category][name] = entry
    (OUT / "atlas_world.js").write_text(
        "window.ATLAS_WORLD = " + json.dumps(atlas, indent=2, ensure_ascii=False) + ";\n", encoding="utf-8")
    (OUT / "world_preview.html").write_text(PREVIEW, encoding="utf-8")
    contact_sheet(contact)


if __name__ == "__main__":
    main()
