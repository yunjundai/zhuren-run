#!/usr/bin/env python3
"""逐像素生成《竹仁跑跑》的原始尺寸素材與使用文件。"""

# 一、全域調色盤。每個字元對應一個固定 RGBA 色票。
PALETTE = {
    ".": ("透明", "#00000000"),
    "K": ("墨黑輪廓", "#192231"),
    "H": ("黑髮", "#282735"),
    "h": ("髮絲高光", "#424055"),
    "S": ("暖膚色", "#F7BC91"),
    "s": ("膚色陰影", "#D98D70"),
    "B": ("腮紅", "#F49B89"),
    "W": ("粉筆白", "#FFF8ED"),
    "w": ("白布陰影", "#DBE4E9"),
    "T": ("湖水綠", "#1FB5B5"),
    "t": ("湖水綠陰影", "#17777E"),
    "Y": ("金黃色", "#F5D000"),
    "y": ("金黃色陰影", "#C89424"),
    "R": ("校徽紅", "#D74751"),
    "G": ("竹葉綠", "#408757"),
    "g": ("草綠", "#6BA061"),
    "v": ("嫩芽綠", "#8DB76A"),
    "V": ("竹影綠", "#355E54"),
    "p": ("PU 暗紅", "#9C484F"),
    "P": ("PU 磚紅", "#B95555"),
    "q": ("PU 珊瑚紅", "#CC6660"),
    "Q": ("PU 淺紅", "#DD8070"),
    "A": ("晴空藍", "#74B6E1"),
    "a": ("天青", "#95CCE8"),
    "c": ("淡天青", "#B6DDEC"),
    "C": ("霧藍", "#D7EBEF"),
    "L": ("校舍灰藍", "#638696"),
    "l": ("遠景霧灰", "#85A8AD"),
    "D": ("沙塵", "#D6AF91C0"),
    "d": ("淡沙塵", "#F3D5AC68"),
    "U": ("半透明亮白", "#FFFFFFB8"),
    "u": ("半透明霧白", "#FFFFFF50"),
    # 陪跑角色新增的專用布色，原有 32 色保持原值。
    "E": ("藍袖陰影", "#3676AD"),
    "O": ("橘袖", "#ED9446"),
    "o": ("橘袖陰影", "#B65A33"),
    "N": ("運動服深藍", "#344D78"),
    "n": ("運動服藍灰", "#536A91"),
}

from html import escape
import json
from math import isqrt
from pathlib import Path
from random import Random

from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
COLORS = {key: ImageColor.getcolor(hex_code, "RGBA")
          for key, (_, hex_code) in PALETTE.items()}


# 二、像素地圖。全部著色、裁切與組合均在整數格上進行。
def grid(width, height, fill="."):
    return [[fill] * width for _ in range(height)]


def stamp(target, rows, x, y, ink=None, wrap=False):
    for dy, row in enumerate(rows):
        for dx, char in enumerate(row):
            if char == ".":
                continue
            px = (x + dx) % len(target[0]) if wrap else x + dx
            py = y + dy
            if 0 <= py < len(target) and 0 <= px < len(target[0]):
                target[py][px] = ink.get(char, char) if ink else char


def rect(target, x, y, width, height, ink):
    stamp(target, [ink * width] * height, x, y)


def steps(start, end):
    """用整數誤差累積走過線段上的像素。"""
    x, y = start
    ex, ey = end
    dx, dy = abs(ex - x), -abs(ey - y)
    sx, sy = (1 if ex > x else -1), (1 if ey > y else -1)
    error = dx + dy
    while True:
        yield x, y
        if (x, y) == end:
            return
        doubled = error * 2
        if doubled >= dy:
            error += dy
            x += sx
        if doubled <= dx:
            error += dx
            y += sy


def stroke(target, points, brush):
    for start, end in zip(points, points[1:]):
        for x, y in steps(start, end):
            stamp(target, brush, x - len(brush[0]) // 2, y - len(brush) // 2)


def raster(rows):
    result = Image.new("RGBA", (len(rows[0]), len(rows)))
    result.putdata([COLORS[char] for row in rows for char in row])
    return result


# 三、角色。固定髖部中心，以手腳姿勢和上下起伏表現跑步。
BACK_BOY = (
    "......KKK.KK......",
    "....KKHHHKHHK.....",
    "...KHHhhHHHHHK....",
    "..KHhhhHHhHHHHK...",
    ".KHHhhHHhHHHHHHK..",
    ".KHHhHHHHHHHHHHK..",
    ".KHHHHHHHHHHHHHK..",
    "KKHHHHHHHHHHHHHKK.",
    "KsKHHHHHHHHHHHKsK.",
    "KSKHHHHHHHHHHKSSK.",
    ".KsKHHHHHHHHKsSK..",
    "..KKKHHHHHHKKKK...",
    "....KKKKKKKK......",
    ".....KssssK.......",
    ".....KSSSsK.......",
)
BACK_GIRL = (
    ".....KKKKKKKK.....",
    "...KKHHHHHHHHKK...",
    "..KHHhhhHHHHHHHK..",
    ".KHHhhHHHhhHHHHHK.",
    ".KHhhHHHHhHHHHYHK.",
    "KHHhHHHHHHHHHYYHHK",
    "KHHhHHHHHHHHHHHHHK",
    "KHHhHHHHHHHHHHHHHK",
    "KHHHHHHHHHHHHHHHHK",
    "KHHHHHHHHHHHHHHHHK",
    "KHHHHHHHHHHHHHHHHK",
    "KHHHHHHHHHHHHHHHHK",
    "KHHHHHHHHHHHHHHHHK",
    "KHHHHHHHHHHHHHHHHK",
    ".KHHHHHHHHHHHHHHK.",
    "..KKKHHHHHHHHKKK..",
    ".....KKKKKKKK.....",
)
SHIRT = (
    "..KKKTTTTTTKKK..",
    ".KTTTTTTTTTTTTK.",
    "KTTTTWWWWWWTTTTK",
    "KTTTWWWWWWWWTTTK",
    ".KtWWWWWWWWWWtK.",
    "..KWWWWWWWWWWK..",
    "..KwWWWWWWWWwK..",
    "..KwWWWWWWWWwK..",
    "..KwwWWWWWWWwK..",
    "..KwwwwwwwwwwK..",
)
SHORTS = (
    ".KKKKKKKKKKKKKK.",
    ".KWTTTTTTTTTTWK.",
    ".KWTTTTtTTTTTWK.",
    ".KWTTTTtTTTTTWK.",
    ".KWTTTTKTTTTTWK.",
    "..KKKKK.KKKKKK..",
)
# 左腳、右腳、左手、右手的端點和身體起伏。
GAIT = (
    ((9, 44), (21, 39), (6, 26), (26, 34), 0),
    ((12, 45), (20, 37), (7, 28), (25, 33), 1),
    ((14, 42), (21, 43), (8, 33), (24, 28), 0),
    ((10, 39), (23, 44), (5, 34), (25, 26), -1),
    ((11, 37), (20, 45), (6, 33), (24, 28), 1),
    ((11, 43), (18, 42), (7, 28), (24, 33), 0),
)


def runner(girl, pose, lean=0):
    left_foot, right_foot, left_hand, right_hand, lift = pose
    scene = grid(32, 48)
    sleeve = {"T": "Y", "t": "y"} if girl else None
    hip = 32 - lift

    # 抬起的腳先畫，後腳鞋底加一列灰白像素。
    for side, foot in sorted(((-1, left_foot), (1, right_foot)),
                             key=lambda limb: limb[1][1]):
        x, y = foot
        knee = (16 + side * 5, (hip + y) // 2 + 1)
        stroke(scene, [(16 + side * 4, hip + 1), knee, (x, y)],
               ("KSSsK", "KSSsK"))
        shoe = ("..KKK..", ".KwwwK.", "KWWwwwK", ".KKKKK.")
        if y < 41:
            shoe = (".KKK.", "KwwwK", "KwwwK", ".KKK.")
        stamp(scene, shoe, x - len(shoe[0]) // 2, y - 2)
    for side, hand in ((-1, left_hand), (1, right_hand)):
        x, y = hand
        x += lean
        y -= lift
        stroke(scene, [(16 + side * 6 + lean, 22 - lift),
                       (x + side, y - 3), (x, y)],
               ("KSsK", "KSsK"))
        if side == -1 and not girl:
            stamp(scene, ("KKKK", "KhKK"), x - 2, y - 2)

    stamp(scene, SHORTS, 8, hip - 2)
    for row, pixels in enumerate(SHIRT):
        shift = lean if row < 5 else lean // 2 if lean > 0 else -(-lean // 2)
        stamp(scene, (pixels,), 8 + shift, 22 - lift + row, sleeve)
    head_offset = lean * 2
    stamp(scene, BACK_GIRL if girl else BACK_BOY, 7 + head_offset,
          (8 if girl else 7) - lift)
    if girl:
        # 讓黃色髮夾和露出的後領在背影也清楚可讀。
        stamp(scene, (".YYYY.", "YYyyYY"), 13 + lean, 24 - lift)
    return scene


# 半身頭像使用較大的原生像素輪廓，臉部、瀏海和校服分層。
FRONT_HAIR = (
    ".........KKKKKKKKKKKK.........",
    "......KKKHHHHHHHHHHHHKKK......",
    "....KKHHHHhhhhHHHHHHHHHHKK....",
    "...KHHHHhhhhHHHHhhHHHHHHHHK...",
    "..KHHHhhhhHHHHHhhhhHHHHHHHHK..",
    ".KHHHhhhHHHHHHhhhHHHHHHHHHHHK.",
    ".KHHhhHHHHHHhhhHHHHHHHHHHHHHK.",
    "KHHhhhHHHHhhhHHHHHHHHHHHHHHHHK",
    "KHHhhHHHHhhHHHHHHHHHHHHHHHHHHK",
    "KHHhHHHHhHHHHHHHHHHHHHHHHHHHHK",
    "KHHHHHHHHHHHHHHHHHHHHHHHHHHHHK",
    "KHHHHHHHHHHHHHHHHHHHHHHHHHHHHK",
)
FACE = (
    "......ssssssssssssss......",
    "....ssSSSSSSSSSSSSSSss....",
    "...sSSSSSSSSSSSSSSSSSSs...",
    "..sSSSSSSSSSSSSSSSSSSSSs..",
    ".sSSSSSSSSSSSSSSSSSSSSSSs.",
    "sSSSSSSSSSSSSSSSSSSSSSSSSs",
    "sSSShhhSSSSSSSSSSShhhSSSSs",
    "sSSSSSSSSSSSSSSSSSSSSSSSSs",
    "sSSKKKKSSSSSSSSSSKKKKSSSSs",
    "sSSKWKKSSSSSSSSSSKWKKSSSSs",
    "sSSSKKSSSSSSSSSSSSKKSSSSSs",
    "sBBSSSSSSSSSSSSSSSSSSBBSSs",
    "sBBSSSSSSSSsSSSSSSSSSBBSSs",
    ".sSSSSSSSSSSSSSSSSSSSSSSs.",
    ".sSSSSSSSSsKKKsSSSSSSSSSs.",
    "..sSSSSSSSSBWBSSSSSSSSSs..",
    "...sSSSSSSSSSSSSSSSSSSs...",
    "....ssSSSSSSSSSSSSSSss....",
    "......ssssssssssssss......",
)
FRONT_SHIRT = (
    ".............KKKKKKKKKKKKKK.............",
    ".........KKKKTTTTTTTTTTTTTTKKKK.........",
    ".......KKTTTTTTTTTTTTTTTTTTTTTTKK.......",
    ".....KKTTTTTTTTWWWWWWWWWWTTTTTTTTKK.....",
    "....KTTTTTTTTTWWWWWWWWWWWWTTTTTTTTTK....",
    "...KTTTTTTTTTWWWWWWWWWWWWWWTTTTTTTTTK...",
    "..KTTTTTTTTTWWWWWWWWWWWWWWWWTTTTTTTTTK..",
    ".KTTTTTTTTTWWWWWWWWWWWWWWWWWWTTTTTTTTTK.",
    ".KTTTTTTTTwWWWWWWWWWWWWWWWWWWwTTTTTTTTK.",
    "KTTTTTTTTTwWWWWWWWWWWWWWWWWWWwTTTTTTTTTK",
    "KttTTTTTTtwWWWWWWWWWWWWWWWWWWwtTTTTTTttK",
    ".KKttTTttKwWWWWWWWWWWWWWWWWWWwKttTTttKK.",
    "...KKKKKKKwWWWWWWWWWWWWWWWWWWwKKKKKKK...",
    "..........KwWWWWWWWWWWWWWWWWwK..........",
    "..........KwWWWWWWWWWWWWWWWWwK..........",
    "..........KwwWWWWWWWWWWWWWWwwK..........",
    "...........KwwwwwwwwwwwwwwwwK...........",
    "............KKKKKKKKKKKKKKKK............",
)


def portrait(girl):
    scene = grid(64, 64)
    # 肩線下方保留透明邊界，胸前徽章位在角色左側。
    if girl:
        rect(scene, 16, 20, 32, 22, "K")
        rect(scene, 17, 20, 30, 21, "H")
    stamp(scene, ("KKKKKK", "KsSSsK", "KSSSsK", "KssssK"),
          29, 35)
    sleeve = {"T": "Y", "t": "y"} if girl else None
    arm = ("KSSsK", "KSSsK", "KSSsK", "KSSsK", "KSSsK", ".KKK.")
    stamp(scene, arm, 17, 49)
    stamp(scene, arm, 42, 49)
    if not girl:
        stamp(scene, ("KKKKK", "KhKKK"), 42, 52)
    stamp(scene, FRONT_SHIRT, 12, 38, sleeve)
    stamp(scene, (".GGG.", "GWWWG", "GWRWG", "GWWWG", ".GGG."), 36, 46)
    stamp(scene, FRONT_HAIR, 17, 7)
    stamp(scene, ("KssK", "KSSK", ".KsK"), 17, 23)
    stamp(scene, ("KssK", "KSSK", "KsK."), 43, 23)
    stamp(scene, FACE, 19, 17)
    if girl:
        stamp(scene, (
            "HHHHHHHHHHHHHHHHHHHHHHHHHHHHHH",
            "HHhHHHHHHHHHHHHhHHHHHHHHHHHHHH",
            "HHhHHHHHHHHHHHHHhHHHHHHHHHHHHH",
            "HHHHHHH.HHHHHHHHHhHHHHHHHHHHHH",
            "HHHHHH...HHHHHHHHHhHHHHHHHHHHH",
            "HHHHH.....HHHHHHHHHHhHHHHHHHHH",
            "HHHH.......HHHHHHHHHHHHHHHHHHH",
            "HHH..........HHHHHHHHHHHHHHHHH",
            "HH.............HHHHHHHHHHHHHHH",
            "HH................HHHHHHHHHHHH",
            "HH...................HHHHHHHHH",
        ), 17, 15)
        stamp(scene, ("...YY", "..YYY", ".YYy.", "YYy..", "YY..."), 41, 18)
        stamp(scene, ("KHhH", "KHhH", "KHHH", ".KHH", "..KK"), 16, 37)
        stamp(scene, ("HhHK", "HhHK", "HHHK", "HHK.", "KK.."), 44, 37)
    else:
        stamp(scene, (
            "HHHHHHHHHHHHHHHHHHHHHHHHHHHHHH",
            "HHHHHHhHHHHHHHHHHhHHHHHHHHHHHH",
            "HHHHhhHHHHHHHHHHhHHHHHHHHHHHHH",
            "HHHHHHHHHHH.HHHHHHH.HHHHHHHHHH",
            "HHHHHHHHH...HHHHHH..HHHHHHHHHH",
            "HHHHHHH.....HHHHH....HHHHHHHHH",
            "HHHHH.......HHH.......HHHHHHHH",
            "HHHH.........H..........HHHHHH",
            "HH.........................HHH",
        ), 17, 15)
        stamp(scene, ("..KK..", ".KHHK.", "KHHHK."), 26, 5)
    return scene


# 陪跑角色共用校服版型，髮型、配件與身形各用獨立的像素地圖。
NPCS = (
    ("npc_red", "阿傑", "平頭男生，戴黑框眼鏡，白色紅袖紅領插肩 T 恤，湖水綠短褲兩側有白條紋。", "Rp", 10),
    ("npc_blue", "小晴", "高馬尾女生，跑動時馬尾左右甩，白色藍袖藍領插肩 T 恤，湖水綠短褲。", "AE", 11),
    ("npc_green", "胖虎", "身形較寬的刺短髮男生，白色綠袖綠領插肩 T 恤，湖水綠短褲。", "GV", 9),
    ("npc_orange", "圓圓", "雙丸子頭女生，白色橘袖橘領插肩 T 恤，湖水綠短褲。", "Oo", 10),
    ("npc_teacher", "體育老師", "身形較高，戴深藍鴨舌帽，穿白條紋深藍運動外套與長褲，胸前掛銀哨。", "Nn", 9),
)
NPC_FLAT_BACK = (
    "..KKKKKKKKKKKKKK..",
    ".KHhhhhHHHHHHHHHK.",
    ".KHHhHHHHHHHHHHHK.",
    ".KHHHHHHHHHHHHHHK.",
    ".KHHHHHHHHHHHHHHK.",
    "KKHHHHHHHHHHHHHHKK",
    "KsKHHHHHHHHHHHHKsK",
    "KKKHHHHHHHHHHHHKKK",
    "KsKHHHHHHHHHHHHKsK",
    ".KsKHHHHHHHHHHKsK.",
    "..KsKKHHHHHHKKsK..",
    "...KKSSssssSSKK...",
    ".....KssssssK.....",
    ".....KSSSSSsK.....",
)
NPC_TAIL = (
    "..KKK....",
    ".KhhhKK..",
    "KhHHHHHK.",
    "KHHHHHHK.",
    ".KHHHHHHK",
    ".KHHHHHHK",
    "..KHHHHHK",
    "..KHHHHK.",
    ".KHHHHK..",
    "KHHHHK...",
    ".KKKK....",
)
NPC_BUN = (
    "..KKKK..",
    ".KhhhhK.",
    "KhHHHHHK",
    "KHHHHHHK",
    "KHHHHHHK",
    ".KHHHHK.",
    "..KKKK..",
)
NPC_SHORTS = tuple(row.replace("W", "T") for row in SHORTS)
NPC_STEPS = (
    ((9, 44), (22, 38), (6, 26), (25, 34), 0, -4),
    ((11, 45), (20, 36), (7, 28), (24, 33), 1, -3),
    ((13, 41), (21, 42), (7, 32), (25, 28), 2, 0),
    ((10, 38), (23, 44), (6, 34), (26, 26), 0, 4),
    ((12, 36), (21, 45), (7, 33), (25, 28), 1, 3),
    ((11, 42), (19, 41), (7, 28), (24, 32), 2, 0),
)
TEACHER_BACK = (
    ".....KKKKKKKK.....",
    "...KKNnNNNNNNKK...",
    "..KNnnNNNNNNNNNK..",
    ".KNNnNNNNNNNNNNNK.",
    ".KNNNNNNNNNNNNNNK.",
    "KNNNNNNNNNNNNNNNNK",
    "KnnnnnnnnnnnnnnnnK",
    "KNNNNNKKKKKKNNNNNK",
    ".KNNNKsSSSSsKNNNK.",
    "KSKKKKKnnnnKKKKKSK",
    ".KsKHHHHHHHHHHKsK.",
    "..KKKHHHHHHHHKKK..",
    "....KKssssssKK....",
    ".....KSSSSSsK.....",
)
TEACHER_JACKET = (
    "...KKKNNNNKKK...",
    "..KWNNNNNNNNWK..",
    ".KWNNNNNNNNNNWK.",
    "KWNNNNNNNNNNNNWK",
    "KwnNNNNNNNNNNnwK",
    ".KwnNNNNNNNNwK.",
    "..KWNNNNNNNNWK..",
    "..KWNNNNNNNNWK..",
    "..KWNNNNNNNNWK..",
    "..KwNNNNNNNNwK..",
    "..KwNNNNNNNNwK..",
    "..KnnnnnnnnnnK..",
    "...KKKKKKKKKK...",
)


def widen(rows, amount):
    # 胖虎的肩、髖和頭部從中央加寬，保留外緣的手繪輪廓。
    widened = []
    for row in rows:
        middle = len(row) // 2
        widened.append(row[:middle] + row[middle:middle + 1] * amount + row[middle:])
    return tuple(widened)


def npc_runner(character, uniform, pose):
    left_foot, right_foot, left_hand, right_hand, lift, sway = pose
    teacher = character == "npc_teacher"
    broad = character == "npc_green"
    width = 4 if broad else 0
    scene = grid(32, 48)
    hip = (29 if teacher else 32) - lift
    shoulder = (16 if teacher else 22) - lift

    # 先畫抬高的腳，再以鞋底的亮度和位置區分前後腳。
    for side, (x, y) in sorted(((-1, left_foot), (1, right_foot)), key=lambda limb: limb[1][1]):
        knee = (16 + side * (5 + width // 2), (hip + y) // 2 + 1)
        if teacher:
            y += 1
        leg = ("KWNNnK",) * 2 if side < 0 else ("KnNNWK",) * 2
        stroke(scene, [(16 + side * (4 + width // 2), hip + 1), knee, (x, y)],
               leg if teacher else ("KSSsK", "KSSsK"))
        shoe = ("..KKK..", ".KwwwK.", "KWWwwwK", ".KKKKK.") if y >= 41 else (
            ".KKK.", "KwwwK", "KwwwK", ".KKK.")
        stamp(scene, shoe, x - len(shoe[0]) // 2, y - 2)

    for side, (x, y) in ((-1, left_hand), (1, right_hand)):
        x += side if broad else 0
        y -= lift + (3 if teacher else 0)
        elbow = (x + side, y - 3)
        start = (16 + side * (6 + width // 2), shoulder + 1)
        if teacher:
            sleeve = ("KWNNK",) * 2 if side < 0 else ("KNNWK",) * 2
            stroke(scene, [start, elbow, (x, y - 1)], sleeve)
            stamp(scene, ("KSSK", ".KK."), x - 2, y)
        else:
            stroke(scene, [start, elbow, (x, y)], ("KSsK", "KSsK"))
            cuff = "K" + uniform[0] * 3 + "K"
            stroke(scene, [start, ((start[0] + elbow[0]) // 2, (start[1] + elbow[1]) // 2)],
                   (cuff, cuff))

    if teacher:
        stamp(scene, widen(TEACHER_JACKET, 2), 7, shoulder)
        stamp(scene, TEACHER_BACK, 7, 3 - lift)
        return scene

    remap = dict(zip("Tt", uniform))
    shorts = SHORTS if character == "npc_red" else NPC_SHORTS
    stamp(scene, widen(shorts, width), 8 - width // 2, hip - 2)
    stamp(scene, widen(SHIRT, width), 8 - width // 2, shoulder, remap)
    head_y = 7 - lift
    if character == "npc_red":
        stamp(scene, NPC_FLAT_BACK, 7, head_y + 1)
    else:
        head = BACK_GIRL if character == "npc_orange" else BACK_BOY
        stamp(scene, widen(head, width), 7 - width // 2, head_y, {"Y": "H"})
    if character == "npc_blue":
        # 髮束從同一個髮圈出發，髮梢逐格改變位置。
        tail = NPC_TAIL if sway <= 0 else tuple(row[::-1] for row in NPC_TAIL)
        for offset, row in enumerate(tail):
            stamp(scene, (row,), 12 + sway * offset // (len(tail) - 1), head_y + 7 + offset)
        stamp(scene, (".KTTK.", "KTTttK", ".KttK."), 13, head_y + 6)
    if character == "npc_orange":
        stamp(scene, NPC_BUN, 4, head_y - 2)
        stamp(scene, tuple(row[::-1] for row in NPC_BUN), 20, head_y - 2)
    if character in ("npc_blue", "npc_orange"):
        stamp(scene, ("..TTTT..", "TTttttTT"), 12, shoulder + 1, remap)
    return scene


NPC_FLAT_FRONT = (
    "...KKKKKKKKKKKKKKKKKKKKKKKK...",
    "..KHHHHHHhhhhHHHHHHHHHHHHHHK..",
    ".KHHHHHhhhHHHHHHHHHHHHHHHHHHK.",
    "KHHHHHHHHHHHHHHHHHHHHHHHHHHHHK",
    "KHHHHHHHHHHHHHHHHHHHHHHHHHHHHK",
    "KHHHHHHHHHHHHHHHHHHHHHHHHHHHHK",
    "KHKKKKKKKKKKKKKKKKKKKKKKKKKKHK",
    "KH..........................HK",
)
NPC_GLASSES = (
    "KKKKKKKKK....KKKKKKKKK",
    "K.......K....K.......K",
    "K.......KKKKKK.......K",
    "K.......K....K.......K",
    ".KKKKKKK......KKKKKKK.",
)
FRONT_CAP = (
    ".........KKKKKKKKKKKK.........",
    "......KKKNNNNNNNNNNNNKKK......",
    "....KKNNNNnnNNNNNNNNNNNNKK....",
    "...KNNNNnnNNNNNNNNNNNNNNNNK...",
    "..KNNNnnNNNNNNNNNNNNNNNNNNNK..",
    ".KNNNnnNNNNNNNNNNNNNNNNNNNNNK.",
    "KNNNNNNNNNNNNNNNNNNNNNNNNNNNNK",
    "KnnnnnnnnnnnnnnnnnnnnnnnnnnnnK",
    ".KKNNNNNNNNNNNNNNNNNNNNNNNNKK.",
    "...KKKnnnnnnnnnnnnnnnnnnKKK...",
    "......KKKKKKKKKKKKKKKKKK......",
)
FRONT_JACKET = (
    ".............KKKKKKKKKKKKKK.............",
    ".........KKKNNNKKKKKKKKNNNNKKKK.........",
    ".......KKWWNNNNNKKKKKKNNNNNNWwWKK.......",
    ".....KKWWNNNNNNNNKKKKNNNNNNNNNWwWKK.....",
    "....KWWNNNNNNNNNNNkkNNNNNNNNNNNNWwWK....",
    "...KWwNNNNNNNNNNNNkkNNNNNNNNNNNNNWwWK...",
    "..KWwNNNNNNNNNNNNNkkNNNNNNNNNNNNNNWwWK..",
    ".KWwNNNNNNNNNNNNNNkkNNNNNNNNNNNNNNNWwWK.",
    ".KWwNNNNNnNNNNNNNNkkNNNNNNNNNNnNNNNWwWK.",
    "KWwNNNNNNnNNNNNNNNkkNNNNNNNNNNnNNNNNWwWK",
    "KWwNNNNNNnNNNNNNNNkkNNNNNNNNNNnNNNNNWwWK",
    "KWwNNNNNNnNNNNNNNNkkNNNNNNNNNNnNNNNNWwWK",
    "KWwNNNNNNnNNNNNNNNkkNNNNNNNNNNnNNNNNWwWK",
    "KWwNNNNNNnNNNNNNNNkkNNNNNNNNNNnNNNNNWwWK",
    ".KwnnnnnnnNNNNNNNNkkNNNNNNNNNNnnnnnnwK.",
    "..KKKKKKKKnnnnnnnnkknnnnnnnnnnKKKKKKK..",
    "..........KKKKKKKKKKKKKKKKKKKK..........",
)


def npc_portrait(character, uniform):
    scene = grid(64, 64)
    teacher = character == "npc_teacher"
    broad = character == "npc_green"
    width = 6 if broad else 0
    if character == "npc_blue":
        # 用原生大像素髮束做出高馬尾，髮梢落在右肩外。
        stamp(scene, (
            "..KKKKK.....", ".KhhHHHKK...", "KhHHHHHHHK..", "KHHHHHHHHHK.",
            "KHHHHHHHHHK.", ".KHHHHHHHHHK", "..KHHHHHHHHK", "...KHHHHHHHK",
            "....KHHHHHHK", "....KHHHHHHK", "....KHHHHHK.", "...KHHHHHK..",
            "..KHHHHKK...", ".KKKKKK.....",
        ), 41, 9)
        stamp(scene, (".KTTK.", "KTTttK", ".KttK."), 39, 10)
    if character == "npc_orange":
        double_bun = tuple("".join(pixel * 2 for pixel in row) for row in NPC_BUN for _ in range(2))
        stamp(scene, double_bun, 9, 5)
        stamp(scene, tuple(row[::-1] for row in double_bun), 39, 5)

    stamp(scene, ("KKKKKKKK", "KssSSssK", "KsSSSSsK", "KssssssK"), 28, 35)
    if teacher:
        stamp(scene, widen(FRONT_JACKET, 6), 9, 37, {"k": "K"})
        # 銀灰色掛繩在領口交會，哨口用深色像素保留開口。
        stroke(scene, [(26, 39), (28, 46), (32, 51), (37, 43), (38, 39)], ("L",))
        stamp(scene, (".KKK...", "KwWWKKK", "KwLwwLK", ".KwwKKK", "..KK..."), 30, 49)
    else:
        arm = ("KSSsK", "KSSsK", "KSSsK", "KSSsK", "KSSsK", ".KKK.")
        stamp(scene, arm, 17 - width // 2, 49)
        stamp(scene, arm, 42 + width // 2, 49)
        stamp(scene, widen(FRONT_SHIRT, width), 12 - width // 2, 38, dict(zip("Tt", uniform)))
        stamp(scene, (".GGG.", "GWWWG", "GWRWG", "GWWWG", ".GGG."), 36 + width // 2, 46)

    stamp(scene, widen(FRONT_HAIR, width), 17 - width // 2, 8)
    stamp(scene, ("KssK", "KSSK", ".KsK"), 17 - width // 2, 23)
    stamp(scene, ("KssK", "KSSK", "KsK."), 43 + width // 2, 23)
    stamp(scene, FACE, 19, 17)
    if broad:
        # 加寬臉頰時從兩側補色，維持五官原有的間距。
        stamp(scene, ("..sS", ".sSS", "sSSS", "sSSS", ".sBS", ".sBS", "..sS"), 16, 23)
        stamp(scene, ("Ss..", "SSs.", "SSSs", "SSSs", "SBs.", "SBs.", "Ss.."), 44, 23)
        stamp(scene, (
            "....KKK......KK.......KKK.....",
            "...KHHK..KK.KHHK.....KHHHK....",
            "..KHHHHKKHHKHHHHK..KKHHHHHK...",
            ".KHHhHHHHHHHHHHHHKKHHHhhHHHK..",
            "KHHhhHHHHHHHHHHHHHHHHHHHHHHHK.",
            "KHHHHHHHHHHHHHHHHHHHHHHHHHHHHK",
        ), 17, 3)
        stamp(scene, ("HHHHHHHHHHHHHHHHHHHHHHHHHHHHHH",
                      "HHHHHHHHH.HHHHH.HHHHHHHHHHHHHH",
                      "HHHHHHH....HHH....HHHHHHHHHHHH",
                      "HHHHH.......H.......HHHHHHHHHH",
                      "HHH.....................HHHHHH"), 17, 16)
    elif character == "npc_red":
        # 平頭上方清出原本的圓弧，保留兩側鬢角。
        for row in scene[8:18]:
            row[17:47] = "." * 30
        stamp(scene, ("..sSSSSSSSSSSSSSSSSSSSSSSSSs..",
                      "..sSSSSSSSSSSSSSSSSSSSSSSSSs.."), 17, 17)
        stamp(scene, NPC_FLAT_FRONT, 17, 10)
        stamp(scene, NPC_GLASSES, 21, 24)
    elif teacher:
        stamp(scene, ("..sSSSSSSSSSSSSSSSSSSSSSSSSs..",
                      "...sSSSSSSSSSSSSSSSSSSSSSSs..."), 17, 17)
        stamp(scene, FRONT_CAP, 17, 7)
    else:
        stamp(scene, (
            "HHHHHHHHHHHHHHHHHHHHHHHHHHHHHH",
            "HHHhHHHHHHHHHHHhHHHHHHHHHHHHHH",
            "HHhHHHHHHHHHHHHHhHHHHHHHHHHHHH",
            "HHHHHHHH...HHHHHHhHHHHHHHHHHHH",
            "HHHHHH......HHHHHHHHHHHHHHHHHH",
            "HHHHH.........HHHHHHHHHHHHHHHH",
            "HHH.............HHHHHHHHHHHHHH",
            "HH................HHHHHHHHHHHH",
        ), 17, 15)
    return scene


# 四、跑道和遠景。深淺磚沿四邊共用底色，顆粒集中在內部。
def ground(grass, light):
    base, mid, bright, shadow = "gvGV" if grass else "PqQp"
    scene = grid(32, 32, base)
    rng = Random(409 if grass else 211)
    clusters = ((".v.", "vgG", ".G."), ("G..", "gv.", ".G.")) if grass else (
        ("vG",), ("..G", "v.."),
    )
    for _ in range(70 if grass else 100):
        x, y = rng.randrange(1, 29), rng.randrange(1, 29)
        fleck = clusters[rng.randrange(len(clusters))]
        stamp(scene, fleck, x, y, {"v": bright if light else mid,
                                    "g": mid if light else base,
                                    "G": bright if light and not grass else shadow})
    # 深淺版共用細小孔隙和邊界，疊在同色底層時仍維持連續。
    for x, y in ((5, 8), (18, 25), (25, 12), (11, 19)):
        scene[y][x] = "."
    return scene


def finish_line():
    scene = [[("K", "W")[(x // 8 + y // 8) % 2] for x in range(64)]
             for y in range(16)]
    # 印漆留出細小磨耗，格子的週期維持 16 像素。
    for x in range(5, 64, 16):
        scene[6][x] = "."
        scene[13][x + 3] = "."
    return scene


def sky():
    scene = grid(320, 120)
    bands = "AacC"
    for y in range(118):
        # 用 4×4 有序抖色連接四個天空色階。
        for x in range(320):
            threshold = ((0, 8, 2, 10), (12, 4, 14, 6),
                         (3, 11, 1, 9), (15, 7, 13, 5))[y % 4][x % 4]
            level = min(3, (y * 48 // 117 + threshold) // 16)
            scene[y][x] = bands[level]
    cloud = (
        "..............WWWWWW........",
        "...........WWWWWWWWWWW......",
        ".....WWWW.WWWWWWWWWWWWWW....",
        "...WWWWWWWWWWWWWWWWWWWWWWW..",
        ".WWWWWWWWWWWWWWWWWWWWWWWWWWW",
        "WWWWWWWWWWWWWWWWWWWWWWWWCCC.",
        "..CCCCWWWWWWWWWWWCCCCCCC....",
        "......CCCCCCCCCCC...........",
    )
    for x, y, large in ((20, 26, True), (108, 47, False), (162, 20, True),
                        (244, 63, True), (280, 34, False)):
        rows = (["".join(pixel * 2 for pixel in row) for row in cloud
                 for _ in range(2)] if large else cloud)
        stamp(scene, rows, x, y)
    return scene


def skyline():
    scene = grid(320, 64)
    # 校舍以屋頂、窗格與樓層陰影形成低對比剪影。
    for x, y, width, height in ((32, 32, 57, 25), (89, 24, 66, 34),
                                 (150, 37, 49, 21), (213, 30, 70, 29)):
        rect(scene, x, y, width, height, "L")
        rect(scene, x - 2, y, width + 4, 2, "V")
        rect(scene, x + 2, y + 4, width - 4, 2, "l")
        for window_x in range(x + 5, x + width - 6, 9):
            for window_y in range(y + 8, y + height - 4, 9):
                stamp(scene, ("lllll", "lClCl", "lClCl", "VVVVV"), window_x, window_y)
    stamp(scene, (".......VVVVVVV.......", "....VVVLLLLLLLVVV....",
                  ".VVVLLLLLLLLLLLLLVVV.", "VVVVVVVVVVVVVVVVVVVVV",
                  "..LLLllLLWLLllLLLL..."), 110, 19)
    rect(scene, 120, 12, 1, 8, "V")
    stamp(scene, ("LLLL", "llll"), 121, 12)

    # 竹枝跨過邊界時直接回繞到另一側。
    bamboo = ("..gG.....", "...gG....", "....GV...",
              "ggg.VV...", ".GGGVVggg", "...GVVGG.",
              "..G.VV.G.", "....GV...", "....VV...",
              "..ggGV...", ".GGGVVgg.", "....VV.GG",
              "....GV...", "....VV...")
    rng = Random(760)
    for cluster in (0, 19, 72, 176, 190, 266, 301, 317):
        for offset in range(0, 15, 4):
            x = cluster + offset - 4
            y = rng.randrange(11, 40)
            stamp(scene, bamboo, x, y, wrap=True)
            for stalk_y in range(y + len(bamboo), 62):
                stamp(scene, ("GV" if (stalk_y - y) % 7 else "gG",),
                      x + 4, stalk_y, wrap=True)
    for y in range(58, 64):
        for x in range(320):
            if y >= 61 or (x % 16 - 8) ** 2 < (y - 57) * 10:
                scene[y][x] = "G" if y == 59 else "V"
    return scene


# 五、操作介面、數字與速度效果。
def joystick(size, knob=False):
    scene = grid(size, size)
    radius = size - 4
    for y in range(size):
        for x in range(size):
            dx, dy = 2 * x - size + 1, 2 * y - size + 1
            distance = isqrt(dx * dx + dy * dy)
            if radius - 4 <= distance <= radius:
                scene[y][x] = "U"
            elif distance < radius - 4:
                scene[y][x] = "U" if knob and dy < -4 else "u"
    if knob:
        stamp(scene, (".UU..UU.", "UUUUUUUU", ".UU..UU."), 12, 15)
    else:
        arrow = ("..U..", ".UUU.", "UUUUU")
        stamp(scene, arrow, 29, 8)
        stamp(scene, arrow[::-1], 29, 53)
        stamp(scene, ("..U", ".UU", "UUU", ".UU", "..U"), 8, 29)
        stamp(scene, ("U..", "UU.", "UUU", "UU.", "U.."), 53, 29)
    return scene


def panel(width, height, accent):
    scene = grid(width, height)
    # 用逐列縮排畫斜切角，留出文字與進度填色的位置。
    for y in range(height):
        inset = max(1, 4 - min(y, height - 1 - y))
        color = "K" if y in (0, height - 1) else accent
        rect(scene, inset, y, width - inset * 2, 1, color)
        if 2 < y < height - 3:
            rect(scene, inset + 2, y, width - (inset + 2) * 2, 1, "K")
        if 3 < y < height - 4:
            rect(scene, inset + 3, y, width - (inset + 3) * 2, 1, "V")
    return scene


GLYPHS = (
    ("01110", "11011", "11011", "11011", "11011", "11011", "01110"),
    ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    ("01110", "11011", "00011", "00110", "01100", "11000", "11111"),
    ("11110", "00011", "00011", "01110", "00011", "00011", "11110"),
    ("00010", "00110", "01110", "11010", "11111", "00010", "00010"),
    ("11111", "11000", "11000", "11110", "00011", "00011", "11110"),
    ("01110", "11000", "11000", "11110", "11011", "11011", "01110"),
    ("11111", "00011", "00010", "00110", "00100", "00100", "00100"),
    ("01110", "11011", "11011", "01110", "11011", "11011", "01110"),
    ("01110", "11011", "11011", "01111", "00011", "00011", "01110"),
    ("00000", "00110", "00110", "00000", "00110", "00110", "00000"),
    ("00001", "00011", "00010", "00110", "01100", "01000", "11000"),
)


def digit(pattern):
    scene = grid(8, 12)
    rows = [row.translate(str.maketrans("01", ".W")) for row in pattern]
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)):
        stamp(scene, rows, 1 + dx, 2 + dy, {"W": "K"})
    stamp(scene, rows, 1, 2)
    return scene


def dust():
    maps = (
        ("..d..", ".dDd.", "dDDDD", ".ddd."),
        ("....d.d...", "..ddDD....", ".dDDDdDd..", "ddDDDDDDd.", ".ddddddd.."),
        ("..d......d...", ".....dd......", ".d.ddDDd...d.",
         "d..dDd.dDdd..", "..ddddddd....", ".....d......."),
        ("..d........d..", "......d......d", "d...d....d....",
         "......dd....d.", "..d.......d..."),
    )
    frames = []
    for index, rows in enumerate(maps):
        scene = grid(16, 16)
        stamp(scene, rows, (16 - len(rows[0])) // 2, 11 - index * 2)
        frames.append(scene)
    return frames


def speed_lines():
    scene = grid(64, 64)
    # 中央留給跑者，斜線由消失點往四周散開。
    streaks = (((0, 9), (14, 20)), ((6, 0), (19, 15)), ((22, 1), (26, 11)),
               ((63, 8), (50, 18)), ((54, 1), (45, 14)), ((63, 23), (55, 25)),
               ((0, 29), (9, 30)), ((0, 51), (13, 43)), ((7, 63), (18, 49)),
               ((61, 57), (50, 47)), ((53, 63), (45, 51)), ((63, 39), (55, 37)))
    for start, end in streaks:
        for index, (x, y) in enumerate(steps(start, end)):
            scene[y][x] = "U" if index < 6 else "u"
    return scene


# 六、輸出規格與素材清單。
def generate():
    entries = []

    def add(path, frames, size, purpose, fps=None):
        width, height = size
        sheet = Image.new("RGBA", (width * len(frames), height))
        for index, frame in enumerate(frames):
            assert len(frame) == height and all(len(row) == width for row in frame), path
            sheet.paste(raster(frame), (width * index, 0))
        assert sheet.getchannel("A").getextrema()[0] == 0, path
        destination = ASSETS / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(destination)
        entry = dict(path=f"assets/{path}", width=sheet.width, height=sheet.height,
                     frameWidth=width, frameHeight=height, frames=len(frames),
                     purpose=purpose)
        if fps:
            entry["fps"] = fps
        entries.append(entry)

    for girl, directory, name in ((False, "boy", "阿仁"), (True, "girl", "小竹")):
        folder = f"characters/{directory}"
        add(f"{folder}/run_back.png", [runner(girl, pose) for pose in GAIT],
            (32, 48), f"{name}背影，六格循環跑步。", 10)
        for direction, lean, label in (("left", -2, "左"), ("right", 2, "右")):
            add(f"{folder}/lean_{direction}.png",
                [runner(girl, GAIT[2], lean // 2), runner(girl, GAIT[3], lean)],
                (32, 48), f"{name}向{label}換道，從預備到全幅傾斜。", 8)
        add(f"{folder}/portrait.png", [portrait(girl)], (64, 64), f"{name}選角用正面半身頭像。")

    for character, name, _, uniform, fps in NPCS:
        folder = f"characters/npc/{character}"
        add(f"{folder}/run_back.png", [npc_runner(character, uniform, pose) for pose in NPC_STEPS],
            (32, 48), f"{name}背影，六格循環跑步。", fps)
        add(f"{folder}/portrait.png", [npc_portrait(character, uniform)],
            (64, 64), f"{name}正面半身頭像。")

    for light, tone in ((True, "light"), (False, "dark")):
        label = "淺" if light else "深"
        add(f"track/pu_track_{tone}.png", [ground(False, light)], (32, 32),
            f"{label}色紅色 PU 跑道，可和另一色交錯拼接。")

    add("track/lane_line.png", [[".WWw"] * 32], (4, 32), "透明留邊的白色分道線。")
    add("track/finish_line.png", [finish_line()], (64, 16), "可重複拼接的黑白終點格。")
    curb = ["." + char * 15 for char in "WWWWWWWWWWwwwLLL"]
    add("track/curb.png", [curb], (16, 16), "白色頂面搭配灰色側面的跑道路緣。")
    add("background/sky.png", [sky()], (320, 120), "抖色漸層與像素積雲。")
    add("background/school_skyline.png", [skyline()], (320, 64), "左右可拼接的校舍與竹林遠景。")
    for light, tone in ((True, "light"), (False, "dark")):
        label = "淺" if light else "深"
        add(f"background/grass_{tone}.png", [ground(True, light)], (32, 32),
            f"{label}色草地，可和另一色交錯拼接。")
    add("ui/joystick_base.png", [joystick(64)], (64, 64), "半透明白色方向底座。")
    add("ui/joystick_knob.png", [joystick(32, True)], (32, 32), "半透明白色搖桿滑塊。")
    add("ui/lap_badge.png", [panel(64, 24, "Y")], (64, 24), "無文字圈數徽章框。")
    progress = panel(160, 12, "w")
    for y in range(2, 10):
        progress[y][4:156] = ["."] * 152
    add("ui/progress_frame.png", [progress], (160, 12), "進度條外框，內槽 152×8。")
    fill = ("........", "TTTTTTTT", "WWWWWWWW", "TTTTTTTT",
            "TTTTTTTT", "TTTTTTTT", "tttttttt", "........")
    add("ui/progress_fill.png", [fill], (8, 8), "可水平重複的湖水綠進度填色。")
    add("ui/button.png", [panel(96, 32, "T")], (96, 32), "無文字按鈕框。")
    add("ui/digits.png", [digit(pattern) for pattern in GLYPHS], (8, 12),
        "字格順序為 0123456789:/。")
    add("effects/dust.png", dust(), (16, 16), "腳步揚塵由團聚向外消散。", 9)
    add("effects/speed_lines.png", [speed_lines()], (64, 64), "四周放射的半透明速度線。")
    return entries


# 七、產生可離線開啟的總覽和繁體中文文件。
GROUPS = (
    ("characters/boy", "阿仁"), ("characters/girl", "小竹"),
    ("characters/npc", "陪跑角色"),
    ("track", "跑道"), ("background", "背景"), ("ui", "操作介面"), ("effects", "特效"),
)
DOCUMENTS = (
    ("assets/manifest.json", "素材規格與文件索引。"),
    ("assets/preview.html", "深淺底色的四倍像素預覽與動作播放。"),
    ("assets/README.md", "風格、調色盤、用途和重建方式。"),
    ("assets/monsters/README.md", "下一階段的怪物資料夾說明。"),
)
PREVIEW_START = """<!doctype html>
<html lang="zh-Hant">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>竹仁跑跑｜素材總覽</title>
<style>
  * { box-sizing: border-box }
  body { margin: 0; color: #f7f4ea; background: #18232b; font: 16px/1.5 system-ui, sans-serif }
  main { width: min(1440px, 100%); margin: auto; padding: clamp(16px, 4vw, 56px) }
  header { border-bottom: 2px solid #1fb5b5; padding-bottom: 24px }
  h1 { margin: 0; font-size: clamp(32px, 6vw, 64px); letter-spacing: .04em }
  header p, article p { color: #bdd0d4 }
  button { font: inherit; font-weight: 700; color: #18232b; background: #f5d000;
    border: 0; padding: 8px 16px; cursor: pointer }
  section { margin-block: 36px }
  h2 { color: #8eddd8 }
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr)); gap: 16px }
  article { background: #23333d; padding: 16px; min-width: 0 }
  article.wide { grid-column: 1 / -1 }
  h3 { font: bold 1rem ui-monospace, monospace; margin: 0; overflow-wrap: anywhere }
  article p { margin: 6px 0 12px }
  .views { display: flex; flex-wrap: wrap; gap: 8px }
  .sample { flex: 1 1 max-content; max-width: 100%; overflow: auto; padding: 8px }
  .dark { background: #111b27 }
  .light { background: #efe7d6 }
  img, .sprite { display: block; margin-inline: auto; image-rendering: pixelated; max-width: none }
  .sprite { background-repeat: no-repeat }
</style>
<main>
<header>
  <h1>竹仁跑跑</h1>
  <p>像素素材總覽 · 原始像素 ×4 · 左深右淺，窄螢幕時由上往下排列</p>
  <button type="button" hidden>暫停動畫</button>
</header>
"""
PREVIEW_END = """</main>
<script>
  const sprites = [...document.querySelectorAll('.sprite')];
  const button = document.querySelector('button');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  let playing = !reducedMotion.matches;
  let elapsed = 0;
  let started = 0;
  let animation;

  function tick(now) {
    started ||= now;
    for (const sprite of sprites) {
      const { fps, frames, step } = sprite.dataset;
      const frame = Math.floor((elapsed + now - started) * fps / 1000) % frames;
      sprite.style.backgroundPositionX = `${-frame * step}px`;
    }
    animation = requestAnimationFrame(tick);
  }

  function update() {
    button.textContent = playing ? '暫停動畫' : '播放動畫';
    if (playing) {
      started = 0;
      animation = requestAnimationFrame(tick);
    } else {
      if (started) elapsed += performance.now() - started;
      cancelAnimationFrame(animation);
    }
  }

  button.hidden = false;
  button.addEventListener('click', () => {
    playing = !playing;
    update();
  });
  update();
</script>
</html>
"""


def preview_card(entry):
    path = entry["path"].removeprefix("assets/")
    name = Path(path).name
    width, height = entry["width"] * 4, entry["height"] * 4
    can_play = "fps" in entry or name == "digits.png"
    if can_play:
        step = entry["frameWidth"] * 4
        tile = (f'<div class="sprite" role="img" aria-label="{escape(entry["purpose"])}" '
                f'data-fps="{entry.get("fps", 3)}" data-frames="{entry["frames"]}" data-step="{step}" '
                f'style="width:{step}px;height:{height}px;background-image:url({path});'
                f'background-size:{width}px {height}px"></div>')
    if not can_play or name == "digits.png":
        full_image = (f'<img src="{path}" alt="{escape(entry["purpose"])}" '
                      f'width="{width}" height="{height}" loading="lazy">')
        tile = tile + full_image if can_play else full_image
    size = f'{entry["width"]}×{entry["height"]}'
    if entry["frames"] > 1:
        size += f' · {entry["frames"]} 格 × {entry["frameWidth"]}×{entry["frameHeight"]}'
    css = ' class="wide"' if width >= 640 and "fps" not in entry else ""
    return (f'<article{css}><h3>{name}</h3><p>{size} · {escape(entry["purpose"])}</p>'
            f'<div class="views"><div class="sample dark">{tile}</div>'
            f'<div class="sample light">{tile}</div></div></article>\n')


def write_docs(entries):
    manifest = {
        "name": "竹仁跑跑",
        "layout": "橫向單列，格與格之間沒有間隔。",
        "assets": entries,
        "npcCharacters": [
            {"id": character, "name": name, "description": description,
             "runBack": f"assets/characters/npc/{character}/run_back.png",
             "portrait": f"assets/characters/npc/{character}/portrait.png"}
            for character, name, description, _, _ in NPCS
        ],
        "documents": [{"path": path, "purpose": purpose} for path, purpose in DOCUMENTS],
    }
    (ASSETS / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    page = [PREVIEW_START]
    for prefix, title in GROUPS:
        page.append(f'<section><h2>{title}</h2><div class="cards">\n')
        page.extend(preview_card(entry) for entry in entries
                    if entry["path"].startswith(f"assets/{prefix}/"))
        page.append("</div></section>\n")
    page.append(PREVIEW_END)
    (ASSETS / "preview.html").write_text("".join(page), encoding="utf-8")

    readme = [
        "# 竹仁跑跑美術素材",
        "角色採 Q 版大頭比例與深色輪廓。阿仁用湖水綠袖和黑色左腕錶，小竹用黃袖、齊肩黑髮和黃髮夾。兩人穿側邊有白線的湖水綠運動短褲，正面頭像以綠環紅心呈現胸口校徽。",
        "跑道以磚紅系細顆粒表現 PU 表面。深淺跑道磚和草地磚可混拼，校舍與竹林遠景可水平重複。天空用四階藍色抖色，最底兩列保留透明以便銜接遠景。跑道、草磚與終點格的少量透明像素可露出下方的底色。",
        "## 重新產生",
        "安裝 Python 3.9 以上及 Pillow，在專案根目錄執行以下指令。腳本會重建全部 PNG、清單、預覽與說明。",
        "```sh\npython3 -m pip install Pillow\npython3 tools/make_pixel_assets.py\n```",
        "直接用瀏覽器開啟 [preview.html](preview.html) 即可離線預覽。Canvas 顯示時將 `imageSmoothingEnabled` 設為 `false`。多格素材由左往右排列，來源座標為 `x = 格索引 × frameWidth`、`y = 0`。跑步和揚塵可依清單中的預覽幀率播放，換道在遊戲內可依換道進度取格。",
        "## 陪跑角色",
        "五位陪跑角色的背影跑步圖都是 192×48 的透明 PNG，橫排六格，每格 32×48。正面半身頭像是 64×64 的透明 PNG。學生胸前畫綠環紅心校徽，體育老師以銀灰掛繩和哨子識別。預覽以各角色在清單中的幀率循環播放。",
        "\n".join(f"- `{character}` **{name}**　{description}"
                  for character, name, description, _, _ in NPCS),
        "## 調色盤",
        f"共 {len(PALETTE)} 色，包含透明與半透明色票。以下色碼與生成腳本共用。",
        "保留原有 32 色，擴充 5 色以區分陪跑角色的服裝。藍袖沿用晴空藍並新增藍袖陰影，橘袖新增亮面和陰影，老師的帽子和運動服使用新增的深藍及藍灰。銀哨沿用白布陰影與校舍灰藍。",
        "| 字元 | 用途 | 色碼 |\n| --- | --- | --- |\n" + "\n".join(
            f"| `{key}` | {label} | `{hex_code}` |"
            for key, (label, hex_code) in PALETTE.items()),
        "## 檔案用途",
        "| 檔案 | 原始尺寸 | 每格 | 格數 | 用途 |\n| --- | --- | --- | --- | --- |",
    ]
    for entry in entries:
        path = entry["path"].removeprefix("assets/")
        readme[-1] += (
            f'\n| [{path}]({path}) | {entry["width"]}×{entry["height"]} | '
            f'{entry["frameWidth"]}×{entry["frameHeight"]} | {entry["frames"]} | {entry["purpose"]} |')
    readme.append("\n".join(f"- [{path.removeprefix('assets/')}]({path.removeprefix('assets/')})　{purpose}"
                            for path, purpose in DOCUMENTS))
    (ASSETS / "README.md").write_text("\n\n".join(readme) + "\n", encoding="utf-8")
    (ASSETS / "monsters").mkdir(exist_ok=True)
    (ASSETS / "monsters" / "README.md").write_text("下一階段製作怪物\n", encoding="utf-8")


if __name__ == "__main__":
    entries = generate()
    write_docs(entries)
    print(f"已產生 {len(entries)} 張原始尺寸 RGBA PNG 與 {len(DOCUMENTS)} 份文件。")
