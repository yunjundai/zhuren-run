from io import BytesIO
from pathlib import Path
import json
import math
import subprocess
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets/cartoon'
INK = '#2a0a06'
SKIN = '#f2aa76'
HAIR = '#242437'
WHITE = '#fff9ef'
TEAL = '#28bcb4'
NAVY = '#293964'
PEOPLE = {
    'arin': ('阿仁', '#1fb5b5'), 'xiaozhu': ('小竹', '#f5d000'),
    'ajie': ('阿傑', '#e53935'), 'xiaoqing': ('小晴', '#1e88e5'),
    'panghu': ('胖虎', '#43a047'), 'yuanyuan': ('圓圓', '#fb8c00'),
    'teacher': ('體育老師', NAVY),
}
MONSTERS = {
    'minion': ('考卷小怪', '#ffefc4', (160, 192, 80, 184)),
    'pillow': ('午睡枕頭怪', '#f5f5ff', (256, 320, 128, 308)),
    'mosquito': ('竹林蚊子怪', '#8acc50', (256, 320, 128, 308)),
    'lunch': ('營養午餐怪', '#aebfcd', (256, 320, 128, 308)),
    'boss': ('段考大魔王', '#353048', (320, 400, 160, 388)),
}

# 一、SVG 筆刷。每個剪影的陰影與亮部都裁切在色塊內。
def shade(color):
    return '#' + ''.join(f'{int(color[i:i + 2], 16) * 3 // 4:02x}' for i in (1, 3, 5))


class Art:
    def __init__(self, width, height):
        self.root = ET.Element('svg', xmlns='http://www.w3.org/2000/svg',
                               width=str(width), height=str(height))
        self.defs = ET.SubElement(self.root, 'defs')
        self.layer = self.root

    def add(self, tag, parent=None, **attrs):
        return ET.SubElement(self.layer if parent is None else parent, tag,
                             {k.replace('_', '-'): str(v) for k, v in attrs.items()})

    def group(self, transform):
        self.layer = self.add('g', transform=transform)
        return self.layer

    def shape(self, tag, fill, box=None, weight=6, **attrs):
        self.add(tag, fill=fill, **attrs)
        if box:
            x, y, w, h = box
            key = f'clip{len(self.defs)}'
            clip = self.add('clipPath', self.defs, id=key)
            self.add(tag, clip, **attrs)
            light = self.add('g', clip_path=f'url(#{key})')
            self.add('path', light, fill=shade(fill),
                     d=f'M{x+w*.76} {y-3} Q{x+w*.98} {y+h*.78} {x-3} {y+h*.83} V{y+h+4} H{x+w+4} V{y-3}Z')
            self.add('ellipse', light, cx=x+w*.28, cy=y+h*.19, rx=w*.13, ry=h*.045,
                     fill='#ffffff', opacity='.45', transform=f'rotate(-16 {x+w*.28} {y+h*.19})')
        if weight:
            self.add(tag, fill='none', stroke=INK, stroke_width=weight,
                     stroke_linejoin='round', **attrs)

    def path(self, d, fill, box=None, weight=6):
        self.shape('path', fill, box, weight, d=d)

    def oval(self, x, y, rx, ry, fill, weight=6):
        self.shape('ellipse', fill, (x-rx, y-ry, 2*rx, 2*ry) if weight >= 4 else None,
                   weight, cx=x, cy=y, rx=rx, ry=ry)

    def line(self, d, color=INK, weight=3):
        self.add('path', fill='none', d=d, stroke=color, stroke_width=weight,
                 stroke_linecap='round', stroke_linejoin='round')


def point(start, length, degrees):
    angle = math.radians(degrees)
    return tuple(round(v, 2) for v in (start[0]+length*math.sin(angle), start[1]+length*math.cos(angle)))


def xy(p):
    return f'{p[0]} {p[1]}'


def tube(a, points, color, width, outline=6):
    d = 'M' + ' L'.join(map(xy, points))
    a.line(d, INK, width+outline*2)
    a.line(d, shade(color), width)
    d = 'M' + ' L'.join(xy((x-1.8, y-1.3)) for x, y in points)
    a.line(d, color, width*.69)


# 二、共用舊版關節角度給怪物，人類改用下方的逐格投影。
def limb_pose(action, i, count, side):
    if action == 'run':
        t = i * math.tau / count + (math.pi if side == 1 else 0)
        swing = math.sin(t+.33)
        lift = max(0, math.cos(t))
        return (side*29+24*swing, side*24+37*swing,
                side*6+25*swing, -side*8-31*swing+side*24*lift, side*34*lift)
    if action == 'atk':
        right = [(-50, 122), (48, 111), (92, 91), (42, 16)]
        arm = right[i] if side == 1 else (-27, -49+i*8)
        return (*arm, side*(16+i*2), side*9, side*11)
    if action == 'super':
        return (side*(58+25*i), side*(112-19*i), side*29, side*40, side*35)
    if action == 'hurt':
        return (side*60, side*110, side*27, side*16, side*21)
    return (side*(67-15*i), side*30, side*(24+22*i), side*(50-22*i), side*49)


# 背面髮際沿後頸收起，髮束順著各自的髮流分層。
def back_hair(a, key, motion):
    sway = round(13*motion)
    cuts = {
        'arin': ('M-42 -188 Q-49 -220 -27 -230 Q-2 -243 24 -230 Q45 -221 43 -187 Q43 -166 26 -158 L20 -161 L13 -155 L7 -159 L-2 -154 L-8 -158 L-16 -155 L-22 -159 Q-39 -165 -42 -188Z',
                 ('M-32 -205 Q-27 -222 -11 -227', 'M-14 -208 Q-2 -225 12 -227', 'M9 -198 Q23 -207 28 -220')),
        'xiaozhu': (f'M-39 -191 Q-48 -217 -30 -230 Q-8 -246 20 -234 Q45 -225 42 -191 L41 -170 '
                    f'Q44 -151 {48+sway} -143 l-13 2 -7 6 -8 -3 -9 5 -9 -4 -10 4 -11 -5 -8 2 -13 -4 -9 -2 '
                    'Q-40 -158 -41 -172Z',
                    ('M-31 -209 Q-24 -226 -8 -230', 'M5 -229 Q23 -213 22 -181 Q22 -163 32 -152', 'M-23 -196 Q-21 -176 -30 -156')),
        'ajie': ('M-42 -188 L-40 -218 Q-39 -229 -27 -231 Q-2 -235 29 -230 Q43 -226 43 -215 L42 -185 Q41 -166 27 -159 L20 -157 L15 -158 L9 -156 L2 -157 L-4 -155 L-10 -157 L-17 -156 L-23 -158 Q-41 -163 -42 -188Z',
                 ('M-32 -208 l4 -10 m5 8 l4 -12 m5 10 l5 -12', 'M-5 -208 l5 -15 m5 13 l4 -12 m5 15 l4 -12', 'M22 -202 l5 -12 m4 14 l4 -10')),
        'xiaoqing': ('M-41 -187 Q-45 -217 -25 -229 Q0 -241 24 -230 Q44 -220 42 -186 Q42 -168 28 -160 L21 -162 L14 -155 L8 -159 L0 -154 L-7 -158 L-15 -155 L-21 -159 Q-40 -163 -41 -187Z',
                    ('M-32 -208 Q-21 -225 0 -228', 'M-20 -187 Q-4 -208 24 -222', 'M9 -183 Q23 -195 30 -212')),
        'panghu': ('M-42 -188 L-49 -205 L-36 -204 L-42 -224 L-22 -218 L-17 -237 L-3 -225 L12 -240 L19 -224 L36 -231 L37 -214 L48 -212 L42 -188 L43 -174 L35 -175 L34 -165 L25 -166 L19 -156 L11 -160 L5 -153 L-2 -158 L-12 -154 L-17 -160 L-27 -159 L-29 -166 L-38 -167 L-37 -175 L-43 -177Z',
                   ('M-28 -198 l14 -21', 'M-10 -193 Q4 -205 11 -224', 'M13 -188 Q26 -200 31 -214')),
        'yuanyuan': ('M-42 -189 Q-47 -221 -23 -231 Q1 -241 25 -231 Q47 -220 42 -188 Q41 -168 29 -161 L21 -162 L15 -156 L8 -159 L1 -154 L-6 -158 L-14 -155 L-21 -158 Q-39 -164 -42 -189Z',
                     ('M-33 -205 Q-26 -220 -16 -224', 'M-16 -185 Q-9 -205 -1 -218', 'M12 -182 Q21 -198 26 -220')),
        'teacher': ('M-42 -201 Q0 -219 42 -200 Q43 -166 29 -159 L22 -161 L16 -155 L9 -159 L3 -154 L-4 -158 L-12 -155 L-19 -158 L-26 -158 Q-42 -166 -42 -201Z',
                    ('M-30 -191 l9 12', 'M-10 -193 l8 14', 'M15 -192 l5 12')),
    }
    if key == 'yuanyuan':
        for side in (-1,1):
            x,y = side*35+sway*.33,-218+side*sway*.24
            a.oval(x,y,20,20,HAIR)
            a.line(f'M{x-11} {y} q4 -12 16 -12 M{x-8} {y+8} q9 0 16 -11','#77738f',3)
            a.path(f'M{x} {y-9} q{side*13+sway} -20 {side*21+sway} -13 q{-side*10} 1 {-side*12} 14Z',
                   HAIR,weight=2.5)
    silhouette, strands = cuts[key]
    a.path(silhouette, HAIR, (-49,-240,98,102))
    for strand in strands:
        a.line(strand,'#77738f',3)
    if key == 'xiaoqing':
        saved = a.layer
        a.group(f'rotate({sway*2.6} 31 -218)')
        a.path('M24 -223 Q49 -246 71 -232 Q98 -215 75 -176 L73 -188 L62 -177 Q68 -201 46 -200 Q34 -193 29 -210Z',
               HAIR,(24,-242,64,66),5)
        a.line('M40 -219 Q65 -240 76 -215 M48 -215 Q69 -218 72 -197','#77738f',3)
        a.layer = saved
        a.oval(31,-218,7,9,'#36a5fa',3)
    if key == 'xiaozhu':
        a.line('M-30 -205 l-7 13',INK,9)
        a.line('M-30 -205 l-7 13','#ffe354',5)


def hair(a, key, front, motion=0):
    # 老師背面的帽身下緣露出短髮，正面沿用原來的帽簷。
    if not front:
        back_hair(a,key,motion)
        if key != 'teacher':
            return
    if key == 'teacher':
        a.path('M-43 -192 Q-43 -230 -8 -235 Q36 -241 44 -202 L42 -184 Q0 -174 -42 -185Z',
               NAVY, (-43,-236,87,51))
        a.path('M-38 -192 Q4 -203 44 -190 Q64 -181 35 -177 H-32 Q-45 -179 -38 -192Z',
               '#405abb', (-43,-198,103,21)) if front else a.line('M-36 -189 Q0 -178 37 -189','#8395d3',4)
        return
    if key == 'yuanyuan':
        for x in (-37,37):
            a.oval(x,-219,23,22,HAIR)
            a.line(f'M{x-10} -223 q5 -12 13 -10','#65627c',4)
    if key == 'xiaoqing':
        a.path('M17 -221 Q50 -242 64 -216 Q81 -182 59 -156 Q56 -184 37 -186 Q25 -190 17 -221Z',
               HAIR, (17,-229,53,73))
        a.oval(36,-211,8,10,'#36a5fa',3)
    # 正面肖像保留原有瀏海與臉部留白。
    if key == 'panghu':
        d = 'M-44 -195 L-49 -205 L-36 -204 L-42 -224 L-22 -218 L-17 -237 L-3 -225 L12 -240 L19 -224 L36 -231 L37 -214 L48 -212 L43 -196 L29 -205 L15 -201 L7 -210 L-6 -199 L-16 -209 L-29 -199Z'
    elif key == 'ajie':
        d = 'M-42 -193 L-39 -225 Q-26 -234 35 -228 L43 -218 L43 -193 L32 -207 H-32Z'
    elif key == 'xiaozhu':
        d = ('M-43 -198 Q-39 -236 -7 -237 Q42 -241 45 -194 L48 -142 Q30 -126 9 -142 Q-24 -125 -50 -140Z'
             ' M-33 -181 Q-36 -165 -29 -153 Q0 -132 29 -154 Q39 -168 33 -190 Q14 -184 -7 -210 Q-13 -192 -33 -181Z')
    else:
        d = 'M-43 -188 Q-49 -216 -31 -226 Q-14 -238 6 -232 Q29 -239 43 -214 L44 -188 L29 -206 L13 -196 L14 -210 L-8 -195 L-8 -208 L-31 -192Z'
    a.shape('path', HAIR, (-49,-240,98,111), d=d, fill_rule='evenodd')
    a.line('M-30 -210 Q-17 -223 -4 -224 M5 -223 Q23 -224 33 -212','#565368',3)
    if key == 'xiaozhu':
        a.line('M35 -204 l3 12',INK,10)
        a.line('M35 -204 l3 12','#ffe354',5)


def portrait(a, key, color):
    # 肖像保留各人的髮型與配件，用寬肩、收下顎及斜眼線統一畫風。
    teacher = key == 'teacher'
    wide = 1.13 if key == 'panghu' else 1
    a.group(f'translate(128 287) scale({1.5*wide} 1.56)')
    a.path('M-3 -148 Q-33 -145 -57 -130 L-72 -101 L-62 -77 Q0 -67 62 -77 L72 -101 L57 -130 Q33 -145 3 -148Z',
           NAVY if teacher else WHITE,(-72,-148,144,78),4.5)
    for side in (-1,1):
        a.path(f'M{side*38} -140 Q{side*58} -135 {side*72} -102 L{side*63} -80 '
               f'L{side*47} -89 L{side*53} -106Z',color,weight=3)
        a.line(f'M{side*41} -124 l{side*5} 24','#8594a8',2)
    a.path('M-20 -158 H20 L17 -143 Q0 -127 -17 -143Z',SKIN,(-20,-158,40,31),4)
    a.line('M-25 -144 Q0 -121 25 -144',color if not teacher else '#849ac8',6)
    if teacher:
        a.line('M-21 -144 L5 -108 L21 -144','#d3e4ee',2.5)
        a.path('M-4 -110 l20 -5 4 8 -12 8 -10 -3Z','#d8e7f0',weight=3)
    else:
        a.oval(29,-115,9,9,'#fffefa',2)
        a.oval(29,-115,6,6,'#168c63',0)
        a.oval(29,-115,4,4,'#fffefa',0)
        a.path('M29 -111 Q21 -117 27 -118 L29 -116 L31 -118 Q37 -117 29 -111Z','#d73534',weight=0)
    for side in (-1,1):
        a.oval(side*39,-176,8,10,SKIN,3.5)
    a.path('M-41 -185 Q-45 -221 -25 -226 Q0 -240 27 -225 Q45 -217 41 -184 '
           'L35 -165 Q26 -150 13 -145 Q0 -138 -13 -144 Q-29 -149 -36 -166Z',
           SKIN,(-45,-235,90,96),4.5)
    for side in (-1,1):
        a.path(f'M{side*7} -173 Q{side*16} -184 {side*31} -181 '
               f'Q{side*25} -168 {side*13} -170Z',WHITE,weight=0)
        a.oval(side*19,-175,4,4.6,'#343040',0)
        a.oval(side*19+1,-176.5,1.5,1.5,'#ffffff',0)
        a.line(f'M{side*8} -174 Q{side*16} -183 {side*31} -181',INK,2.8)
        a.line(f'M{side*8} -182 Q{side*20} -191 {side*32} -188',HAIR,3)
        a.line(f'M{side*26} -163 l{side*6} -2','#c47061',1.8)
    a.line('M2 -173 l-5 9 5 1','#a45748',2)
    smile = -159 if key in ('arin','ajie','teacher') else -157
    a.path(f'M-12 -153 Q1 -151 15 {smile} Q7 -143 -4 -148Z','#833741',weight=2)
    a.line(f'M-6 -153 Q4 -153 11 {smile+2}',WHITE,1.6)
    if key == 'ajie':
        a.line('M-36 -182 L-7 -181 Q-4 -177 -7 -168 Q-19 -163 -32 -168Z '
               'M7 -181 L36 -182 L32 -168 Q19 -163 7 -168Z M-6 -177 Q0 -180 6 -177',INK,3.5)
    if key == 'arin':
        a.path('M-42 -198 Q0 -204 42 -198 L41 -186 Q0 -194 -41 -186Z',TEAL,weight=3)
        a.line('M-37 -195 Q0 -201 37 -195','#9df1d9',2)
    if teacher:
        a.group('translate(0 -7)')
    hair(a,key,True)


# 揮擊道具局部放大，外框也跟著加粗。
def held_item(a, key, hand, index, attacking=False):
    original = a.layer
    scale = 1.23 if attacking else 1
    a.group(f'translate({xy(hand)}) rotate({[-106,-54,18,69][index]}) scale({scale})')
    if key == 'arin':
        a.path('M-5 17 L-6 -74 Q-1 -81 6 -75 L6 17Z','#7bc84a',(-6,-79,12,96),4)
        a.line('M-5 -53 H5 M-5 -26 H5 M-5 -2 H5','#2d793e',3)
    elif key == 'xiaozhu':
        a.line('M0 0 Q18 -49 43 -49 Q69 -47 59 -21 Q45 9 25 -27',INK,8)
        a.line('M0 0 Q18 -49 43 -49 Q69 -47 59 -21 Q45 9 25 -27','#e6a82b',4)
        tube(a,[(0,8),(5,-12)],'#f68e16',9,3)
    elif key == 'ajie':
        a.path('M-22 -48 Q0 -66 22 -49 L27 -17 Q7 -3 -24 -13Z','#d24044',(-24,-58,51,48),5)
        a.line('M-11 -15 Q-7 12 0 0 Q15 -6 15 -18 M-17 -37 Q0 -42 20 -36',INK,4)
        a.line('M-18 -31 Q0 -36 17 -31','#ffb15e',4)
    elif key == 'xiaoqing':
        tube(a,[(0,8),(0,-41)],'#4a87cb',7,3)
        a.oval(0,-55,16,23,'#d5f6ff',4)
        a.line('M-8 -71 V-39 M0 -74 V-36 M8 -71 V-39 M-13 -62 H13 M-13 -50 H13','#4ba4c4',1.5)
    elif key == 'yuanyuan':
        a.path('M-4 -7 Q-20 -9 -20 -25 Q-17 -48 0 -48 Q17 -47 20 -25 Q20 -11 4 -8 L7 -3 H-7Z',
               '#5cacf8',(-20,-48,40,45),4)
    elif key == 'teacher':
        a.path('M-4 -12 H23 L26 -1 H10 Q3 11 -7 4 Q-15 -5 -4 -12Z','#bdcbd6',(-12,-12,38,19),4)
        a.line('M-1 -6 H6',INK,3)
    a.layer = original


# 白色弧線沿揮擊方向掠過，與道具和角色輪廓錯開。
def swing_lines(a, hand, scale=1):
    original = a.layer
    a.group(f'translate({xy(hand)}) scale({scale})')
    a.line('M-6 -47 Q27 -47 48 -19 M14 -32 Q35 -28 48 -9 M24 -17 Q36 -12 43 -2',
           '#ffffff',3.5)
    a.layer = original


# 跑步依落地、下壓、交叉、騰空分四拍。另一側延後半圈取樣。
# 每列依序是膝、踝、可見鞋底比例，以及手肘和拳頭；座標從背面投影。
RUN_STRIDE = (
    ((13,-62), (18,-10), .22, (47,-152), (53,-121)),
    ((22,-54), (16,-10), .28, (55,-158), (51,-129)),
    ((13,-62), (12,-11), .37, (53,-166), (48,-141)),
    ((25,-75), (23,-59), .95, (42,-158), (39,-176)),
    ((21,-65), (26,-54), .94, (46,-151), (31,-174)),
    ((15,-77), (24,-86), 1, (43,-146), (30,-171)),
    ((3,-85), (5,-73), .83, (44,-151), (35,-176)),
    ((20,-67), (10,-12), .25, (53,-157), (55,-131)),
)

# 各動作的肩線與重心沿揮擊方向移動，壓低時仍保留完整的腿長。
ACTION_STANCE = {
    'atk': (
        (5, 10, -19, (37,-147), (17,-205), (-46,-151), (-52,-173)),
        (-6, 15, -11, (-11,-151), (-40,-175), (-49,-153), (-61,-141)),
        (8, 17, 18, (44,-167), (65,-156), (-25,-160), (-13,-136)),
        (3, 6, 11, (48,-145), (40,-125), (-48,-155), (-36,-169)),
    ),
    'hurt': ((0, 1, -12, (60,-169), (64,-195), (-57,-149), (-71,-169)),),
    'air': (
        (4, 4, -8, (54,-164), (52,-194), (-46,-147), (-64,-165)),
        (-5, 12, 9, (49,-147), (40,-124), (-53,-176), (-47,-204)),
    ),
    'down': ((0, 4, 2, (55,-146), (68,-130), (-48,-161), (-65,-151)),),
    'super': (
        (-3, 18, -10, (43,-158), (24,-190), (-45,-151), (-16,-175)),
        (5, 5, 12, (50,-166), (38,-200), (-36,-167), (18,-192)),
    ),
}


def runner_leg(a, hip, knee, ankle, sole, side, teacher, wide, color):
    # 鞋跟踢高時將鞋底轉向鏡頭，用透視縮短的小腿露出完整鞋底。
    pants = NAVY if teacher else '#176175'
    hem = tuple(h+(k-h)*.56 for h,k in zip(hip,knee))
    tube(a,[hip,knee,ankle],pants if teacher else SKIN, (18 if teacher else 14)*wide, 3)
    if not teacher:
        tube(a,[hip,hem],pants,24*wide,3.5)
    stripe = [hip,knee,ankle] if teacher else [hip,hem]
    a.line('M'+' L'.join(xy((x+side*7*wide,y)) for x,y in stripe), WHITE, 2.4)
    if sole < .5 and not teacher:
        a.line(f'M{ankle[0]-5} {ankle[1]-7} l10 -1','#fff0db',3)
    saved = a.layer
    a.group(f'translate({xy(ankle)}) rotate({side*(5+sole*12)})')
    a.path('M-10 -10 Q-10 -16 2 -16 Q10 -15 11 -8 L12 4 Q10 9 -2 9 Q-11 8 -12 2Z',
           WHITE,(-12,-16,24,25),3.5)
    a.line('M-8 -7 Q0 -12 8 -8',color,3)
    ry = 2+sole*10
    cy = 5-sole*11
    a.oval(0,cy,9,ry,'#404c5d',2.5)
    for offset in (-.48, .05, .52):
        y = cy+ry*offset
        a.line(f'M-5 {y} l4 1 6 -1','#ccd4d9',1.4)
    a.layer = saved


def runner_arm(a, shoulder, elbow, hand, color, teacher, watch):
    # 收緊肘尖與袖口，拳頭用指節線交代握拳方向。
    tube(a,[shoulder,elbow,hand],NAVY if teacher else SKIN,13,3)
    cuff = tuple(s+(e-s)*.52 for s,e in zip(shoulder,elbow))
    dx,dy = cuff[0]-shoulder[0],cuff[1]-shoulder[1]
    length = math.hypot(dx,dy)
    nx,ny = -dy/length*10,dx/length*10
    x,y = shoulder
    u,v = cuff
    a.path(f'M{x+nx} {y+ny} Q{x-dx*.55} {y-dy*.55} {x-nx} {y-ny} '
           f'L{u-nx} {v-ny} L{u+nx} {v+ny}Z',color,
           (min(x,u)-10,min(y,v)-10,abs(dx)+20,abs(dy)+20),3)
    a.line(f'M{u-nx*.76-dx*.16} {v-ny*.76-dy*.16} l{nx*1.52} {ny*1.52}',
           '#afbdd6' if teacher else WHITE,1.7)
    a.oval(*hand,8,8,SKIN,3)
    x,y = hand
    a.line(f'M{x-4} {y+2} q4 -3 8 -1','#a55649',1.5)
    if watch:
        x,y = tuple(h+(e-h)*.25 for h,e in zip(hand,elbow))
        a.oval(x,y,6,4,'#303e50',2)
        a.line(f'M{x-2} {y} h4','#99dcdb',2)


def runner_jersey(a, key, color, chest, drop, twist, wide, bob):
    # 肩與腰的斜率相反，側片、縫線和下擺跟著轉體。
    teacher = key == 'teacher'
    shoulder = 39*wide
    waist = 25*wide
    saved = a.layer
    a.group(f'translate({chest} {drop})')
    a.path(f'M-17 -182 Q{-shoulder+8} {-181-twist} {-shoulder} {-172-twist} '
           f'L{-shoulder+3} {-151-twist} Q{-waist+1} -138 {-waist-1-chest*.45} {-114+twist} '
           f'Q{-chest} {-104+bob*.3} {waist+2-chest*.45} {-115-twist} '
           f'Q{waist-2} -137 {shoulder-3} {-151+twist} L{shoulder} {-172+twist} '
           f'Q{shoulder-8} {-181+twist} 17 -182Z',
           NAVY if teacher else WHITE,(-shoulder,-185,shoulder*2,78),4)
    a.path(f'M{-shoulder+4} {-155-twist} Q-20 -146 {-waist+5} {-120+twist} '
           f'L{-waist-1-chest*.45} {-114+twist} Q{-waist+1} -137 {-shoulder+3} {-151-twist}Z',
           color,weight=0)
    a.path(f'M{shoulder-3} {-151+twist} Q22 -143 {waist-5} {-116-twist} '
           f'L{waist+2-chest*.45} {-115-twist} Q{waist-2} -137 {shoulder-3} {-151+twist}Z',
           color,weight=0)
    seam = '#8aa4d0' if teacher else '#8196ac'
    a.line(f'M{-shoulder+8} {-165-twist} Q0 -151 {shoulder-8} {-165+twist}',seam,2)
    a.line(f'M-19 -179 Q0 -167 19 -179',color if not teacher else '#829cd2',5)
    a.line(f'M{-waist+5} {-119+twist} Q{-chest*.5} -113 {waist-5} {-120-twist}',seam,2)
    a.line('M-15 -144 l9 12 M12 -151 l-7 11',seam,1.6)
    a.layer = saved


def bamboo(a, start, end):
    # 竹節線依竹竿方向旋轉；同一根竹竿可斜背、抽出或雙手握持。
    x,y = start
    dx,dy = end[0]-x,end[1]-y
    length = math.hypot(dx,dy)
    saved = a.layer
    a.group(f'translate({x} {y}) rotate({math.degrees(math.atan2(dy,dx))})')
    a.path(f'M0 -4 H{length} Q{length+5} 0 {length} 4 H0 Q-4 0 0 -4Z','#81c851',weight=3)
    a.line(f'M2 -2 H{length-2}','#d4ef8c',1.6)
    for fraction in (.19,.41,.63,.85):
        joint = length*fraction
        a.line(f'M{joint} -3 l1 6','#316c49',2.5)
    a.layer = saved


def runner_gear(a, key, chest, drop, twist, bounce, motion, carrying):
    # 配件用肩或骨盆作支點，背包的位移比軀幹稍慢一拍。
    if key == 'arin':
        a.line(f'M{chest-25} {-177+drop} Q{chest-7} -151 23 -114',INK,8)
        a.line(f'M{chest-25} {-177+drop} Q{chest-7} -151 23 -114','#47747d',4)
        if carrying:
            bamboo(a,(-31,-108),(chest+36,-229+drop))
            a.path('M-2 -161 l15 7 -4 8 -15 -7Z','#bdd8cf',weight=2)
    elif key == 'ajie':
        for side in (-1,1):
            a.line(f'M{chest+side*27} {-178+drop+side*twist} Q{chest+side*33} -146 {side*21} -121',INK,7)
        saved = a.layer
        a.group(f'translate({chest*.55} {drop+bounce}) rotate({twist} 0 -147)')
        a.path('M-25 -145 L-22 -159 Q0 -171 21 -158 L27 -133 Q25 -123 17 -121 H-17 Q-26 -124 -27 -133Z',
               '#c34151',(-27,-164,54,43),4)
        a.path('M-19 -145 Q0 -141 20 -146 L19 -129 Q0 -124 -18 -130Z','#8f2e48',weight=2)
        a.line('M-17 -150 Q0 -156 17 -150 M-12 -138 h23 m-4 1 v4','#ffbd80',2.4)
        a.layer = saved
    elif carrying and key in ('xiaozhu','xiaoqing','yuanyuan'):
        saved = a.layer
        a.group(f'translate({-25 if key=="xiaozhu" else 24} -117) rotate({motion*11})')
        if key == 'xiaozhu':
            a.path('M-6 0 C-24 -6 -26 25 -10 29 C5 35 10 3 -6 0Z M-7 5 C3 8 0 30 -9 25 C-19 21 -16 4 -7 5Z',
                   '#ffc146',weight=2)
            a.line('M-10 -3 l-4 12 M-7 -2 l2 12','#985221',4)
        elif key == 'xiaoqing':
            tube(a,[(0,9),(6,-30)],'#4a87cb',5,2)
            a.oval(8,-39,12,17,'#d5f6ff',3)
            a.line('M3 -50 v22 m5 -25 v28 m5 -25 v22 M-1 -44 h18 m-18 9 h18','#4e8bab',1)
            a.line('M-4 1 l9 3',color=NAVY,weight=5)
        else:
            a.path('M-11 -5 Q3 -9 8 -2 L6 8 H-10Z','#d46c31',weight=3)
            a.path('M5 4 Q14 8 15 19 Q13 31 2 28 Q-9 27 -9 19 Q-9 10 1 5 L-1 2Z',
                   '#5cacf8',(-9,2,24,28),3)
        a.layer = saved
    elif key == 'teacher':
        a.line(f'M{chest-14} {-184+drop} Q{chest+12} -166 {chest+23+motion*4} -170',INK,4)
        a.line(f'M{chest-14} {-184+drop} Q{chest+12} -166 {chest+23+motion*4} -170','#e9ddd1',2)
        a.path(f'M{chest+22+motion*4} -171 l8 -2 2 5 -6 4 -4 -2Z','#b6cee0',weight=2)


def runner_head(a, key, x, drop, tilt, motion, gust):
    # 頭部下壓並露出後頸；飄動的髮束與帶尾各有獨立支點。
    saved = a.layer
    # 前傾從背後投影成頸部下降、上背較寬及兩肩稍微收向前方。
    a.group(f'translate({x} {drop-185}) rotate({tilt})')
    a.path('M-12 -9 H12 L13 6 Q0 13 -13 6Z',SKIN,(-13,-9,26,21),3.5)
    a.group('scale(.72 .68) translate(0 154)')
    for side in (-1,1):
        a.path(f'M{side*37} -183 Q{side*48} -193 {side*48} -180 Q{side*47} -168 {side*39} -170Z',
               SKIN,weight=3)
    hair(a,key,False,motion)
    if key == 'arin':
        a.path('M-43 -193 Q0 -183 43 -194 L43 -183 Q0 -171 -43 -183Z',TEAL,weight=3)
        a.line('M-39 -190 Q0 -179 38 -191','#85f1d5',2)
        dx = 19*motion
        a.path(f'M7 -182 Q{31+dx} {-195-gust} {51+dx} {-217-gust} '
               f'L{63+dx} {-220-gust} Q{42+dx} {-186-gust} 12 -176Z',TEAL,weight=3)
        a.path(f'M6 -182 Q{24+dx} -187 {48+dx} {-199-gust} l-3 9 '
               f'Q{24+dx} -177 9 -175Z','#67dbbf',weight=3)
        a.oval(8,-181,6,5,'#59d8bf',2)
    if key == 'ajie':
        for side in (-1,1):
            a.line(f'M{side*39} -181 l{side*6} 2 q{side*2} 1 0 4',INK,3)
    if key == 'teacher':
        a.path(f'M-14 -193 Q0 -200 14 -193 L14 -184 Q0 -178 -14 -184Z','#191f38',weight=2)
        a.line(f'M-18 -186 Q0 -183 {20+7*motion} {-188-2*motion}', '#8099ce',5)
        a.path('M5 -190 h8 v6 h-8Z','#e7dfcb',weight=2)
    a.layer = saved


def human(a, key, color, action, i, count):
    if action == 'portrait':
        portrait(a,key,color)
        return
    teacher = key == 'teacher'
    wide = 1.17 if key == 'panghu' else 1
    height = 1.087 if teacher else 1.019
    a.group(f'scale(1 {height})')
    running = action == 'run'
    if running:
        phase = i*math.tau/count
        motion = math.sin(phase-.65)
        twist = (3,2,-2,-3,-3,-2,2,3)[i]
        chest = (3,4,2,-1,-3,-4,-2,1)[i]
        bob = (4,6,0,-7,4,6,0,-7)[i]
        # 速度線固定在地面附近，不隨人物騰空，透明度低於鞋底檢查門檻。
        lines = a.add('g',opacity='.21')
        saved = a.layer
        a.layer = lines
        for side in (-1,1):
            for j in range(2+(i+side)%3//2):
                x = side*(42+12*j+(i*3+j)%7)
                y = -15-8*j-(i+j)%4
                a.line(f'M{x} {y} l{side*(10+5*j+(i+j)%6)} {4+j*3}','#fffdf8',2.2-j*.45)
        a.layer = saved
        limbs = {}
        for side in (-1,1):
            j = (i+(4 if side==1 else 0))%8
            knee,ankle,sole,elbow,hand = RUN_STRIDE[j]
            foot_shift = -7 if i%4==3 else 2 if i%4==0 else 0
            limbs[side] = ((side*knee[0],knee[1]+bob*.5), (side*ankle[0],ankle[1]+foot_shift),
                           sole,(side*elbow[0],elbow[1]),(side*hand[0],hand[1]))
        # 著地側最靠前且最接近錨點；騰空格用半圈鏡像保持排腳。
        near = 1 if i in (0,1,2,7) else -1
        # 上身向跑動方向傾約十二度，背面只看得到胸廓的垂直縮短。
        lean = math.radians(12)
        head_drop = bob+118*(1-math.cos(lean))
    else:
        chest,bob,turn,re,rh,le,lh = ACTION_STANCE[action][i]
        twist = turn*.48
        motion = turn/19
        limbs = {
            -1: ((-25,-60+bob),(-29,-10),.28,le,lh),
            1: ((19,-66+bob),(26,-20),.63,re,rh),
        }
        if action == 'atk':
            # 左右腳先收後跨，讓腰部轉動有清楚的支點。
            left_foot = (-18,-10),(-21,-9),(-39,-9),(-26,-10)
            right_foot = (22,-19),(18,-19),(13,-14),(25,-19)
            limbs[-1] = ((left_foot[i][0]*.73,-59+bob),left_foot[i],.20,le,lh)
            limbs[1] = ((right_foot[i][0]+4,-63+bob),right_foot[i],.45,re,rh)
        if action in ('air','down','super'):
            limbs[1] = ((21,-78+bob),(20,-58),.96,re,rh)
        near = 1
        head_drop = bob+2
    for side in (-near,near):
        knee,ankle,sole,_,_ = limbs[side]
        runner_leg(a,(side*16*wide,-115+bob-side*twist),knee,ankle,sole,side,teacher,wide,color)
    a.path(f'M{-27*wide} {-120+bob+twist} Q0 {-109+bob} {27*wide} {-120+bob-twist} '
           f'L{24*wide} {-98+bob-twist} Q0 {-91+bob} {-24*wide} {-97+bob+twist}Z',
           NAVY if teacher else '#176175',weight=3)
    # 往前擺的手被胸廓部分遮住，往後擺的手畫在軀幹前層。
    def draw_arm(side):
        _,_,_,elbow,hand = limbs[side]
        shoulder = (chest+side*34*wide,-169+bob+side*twist)
        runner_arm(a,shoulder,(elbow[0]*wide,elbow[1]+bob),(hand[0]*wide,hand[1]+bob),
                   color,teacher,key=='arin' and side==-1)

    arm_order = sorted(limbs,key=lambda side: limbs[side][4][1])
    draw_arm(arm_order[0])
    runner_jersey(a,key,color,chest,bob,twist,wide,bob)
    if running:
        # 前擺的拳頭從肩線旁露出，手肘仍藏在胸廓後方。
        _,_,_,_,(x,y) = limbs[arm_order[0]]
        a.oval(x*wide,y+bob,6,6,SKIN,2.8)
    gust = (4+3*math.cos(i*math.tau/count)) if running else (14 if action=='super' else 7)
    runner_head(a,key,chest*.85+twist*.6,head_drop,twist*.85,motion,gust)
    attacking = action in ('atk','super')
    carrying = not attacking or action=='atk' and i==0
    runner_gear(a,key,chest,bob,twist,round(3*motion),motion,carrying)
    draw_arm(arm_order[1])
    if attacking and not carrying:
        right = limbs[1][4]
        hand = right[0]*wide,right[1]+bob
        if key == 'arin':
            if action == 'super':
                left = limbs[-1][4]
                dx,dy = hand[0]-left[0],right[1]-left[1]
                length = math.hypot(dx,dy)
                end = hand[0]+dx/length*41,hand[1]+dy/length*41
                start = left[0]-dx/length*16,left[1]+bob-dy/length*16
                bamboo(a,start,end)
                a.oval(left[0],left[1]+bob,8,8,SKIN,3)
            else:
                # 蓄力後從左肩抽竿，打點一格橫掃，最後往下收竿。
                angle = math.radians((0,-135,-11,58)[i])
                dx,dy = math.cos(angle),math.sin(angle)
                reach = (0,66,21,66)[i]
                bamboo(a,(hand[0]-dx*(106-reach),hand[1]-dy*(106-reach)),
                       (hand[0]+dx*reach,hand[1]+dy*reach))
        elif key != 'panghu':
            held_item(a,key,hand,i if action=='atk' else 2+i,action=='atk')
        a.oval(*hand,8,7,SKIN,3)
    if attacking and (action=='super' or i==2):
        # 掃擊與爆發用斷開的弧線，讓四格揮擊的打點清楚可讀。
        a.add('path',d=f'M-77 {-170+bob} Q-65 {-186+bob} -47 {-193+bob} '
                       f'M57 {-190+bob} Q72 {-187+bob} 85 {-177+bob}',
              fill='none',stroke='#f4fffa',stroke_width=3,stroke_linecap='round',opacity='.66')

# 三、怪物。跑步共用關節節奏，剪影、手部裝備與臉部各自手繪。
def zero(a, x, y):
    a.line(f'M{x} {y} c-14 -8 -19 29 -5 29 c14 1 19 -28 5 -29Z','#dc3e44',6)
    a.line(f'M{x-19} {y+37} q15 1 31 -6','#dc3e44',3)


def monster_face(a, key, y):
    if key == 'pillow':
        a.line(f'M-58 {y} q14 11 32 1 M18 {y+2} q19 12 35 0',INK,5)
        a.oval(-9,y+23,12,8,'#81485f',3)
        a.path(f'M-8 {y+27} q17 4 16 17 q-5 14 -15 4Z','#70d5ef',weight=3)
    else:
        for side in (-1,1):
            x = side*(17 if key=='minion' else 27)
            a.oval(x,y,11,13,WHITE,4)
            a.oval(x-side*3,y+2,4,6,INK,0)
            a.line(f'M{x-side*11} {y-7} l{side*22} -8',INK,5)
        a.path(f'M-14 {y+20} Q0 {y+12} 16 {y+20} Q13 {y+37} -7 {y+33}Z','#8e3446',weight=3)
        a.line(f'M-8 {y+22} q8 -5 16 -2',WHITE,3)


def monster(a, key, color, action, i, count):
    front = action == 'portrait'
    if front:
        scale, offset = {
            'minion': (1.52,244), 'pillow': (.97,276), 'mosquito': (.94,273),
            'lunch': (1.15,324), 'boss': (.77,303),
        }[key]
        a.group(f'translate(128 {offset}) scale({scale})')
    elif key == 'pillow':
        a.group('translate(0 -18)')
    if action == 'run':
        rise = round(7*abs(math.sin(i*math.tau/count)))
        a.group(f'translate(0 {-rise})')
    else:
        rise = 0
    small = key == 'minion'
    boss = key == 'boss'
    span = 30 if small else 51 if not boss else 77
    hands = {}
    if not front:
        for side in (-1,1):
            upper, fore, thigh, calf, shoe = limb_pose(action,i,count,side)
            hip = (side*span*.62,-(72 if small else 85))
            knee = point(hip,19 if small else 35,thigh)
            foot = point(knee,18 if small else 35,calf)
            if action == 'run':
                lift = max(0,math.cos(i*math.tau/count+(math.pi if side==1 else 0)))
                foot = (foot[0],rise-8-(15 if small else 23)*lift+(18 if key=='pillow' else 0))
            limb_color = {'minion':'#bd8359','pillow':'#a691d3','mosquito':'#4b8839',
                          'lunch':'#758e9f','boss':'#634d76'}[key]
            tube(a,[hip,knee,foot],limb_color,6 if small else 13,3 if small else 5)
            saved = a.layer
            a.group(f'translate({xy(foot)}) rotate({shoe})')
            a.oval(0,0,10 if small else 18,6 if small else 10,limb_color,4)
            a.line('M-5 2 h10','#e6d1c4',2)
            a.layer = saved
            shoulder = (side*span,-(95 if small else 161 if not boss else 204))
            elbow = point(shoulder,15 if small else 24,upper)
            hand = point(elbow,12 if small else 23,fore)
            hands[side] = hand
            tube(a,[shoulder,elbow,hand],limb_color,6 if small else 13,3 if small else 5)
            a.oval(*hand,9 if small else 13,7 if small else 12,color,4)
    # 揮擊格在持物側加上白色動線。
    if action == 'atk' and i == 2:
        swing_lines(a,hands[1],.65 if small else 1)
    if key == 'minion':
        a.path('M-39 -136 L-13 -146 L7 -141 L38 -149 L42 -122 L39 -101 L45 -71 L23 -63 L5 -68 L-17 -61 L-43 -68 L-38 -92 L-44 -115Z',
               color,(-44,-149,89,88),5)
        a.path('M23 -147 L28 -124 L42 -122 L38 -149Z','#f5cf91',weight=3)
        a.line('M-30 -139 l6 13 -7 5 M-39 -78 l14 -7 9 7 M29 -70 l-6 -13 13 -5','#bd9169',2.5)
        if front:
            zero(a,-18,-127)
            monster_face(a,key,-102)
        else:
            # 紙背只透出鏡向的印刷短線，上緣露出釘書針兩腳。
            saved = a.layer
            a.group('scale(-1 1)').set('opacity','.32')
            a.line('M-25 -113 h28 m6 0 h12 M-23 -103 h15 m6 0 h24 M-25 -92 h34 m5 0 h9 M-20 -81 h18',
                   '#a4877b',2.5)
            a.layer = saved
            a.line('M-30 -134 l5 -2 m3 -1 l4 -1',INK,4)
            a.line('M-30 -134 l5 -2 m3 -1 l4 -1','#acb9c3',2)
        if action == 'atk':
            x,y = hands[1]
            a.path(f'M{x-10} {y+9} l-5 -19 9 -6 5 6 8 -13 14 4 1 19 -12 13Z',
                   '#fff5d2',(x-15,y-23,38,34),5)
    elif key == 'pillow':
        a.path('M-88 -239 Q-75 -242 -71 -228 Q0 -249 71 -225 Q83 -241 92 -234 Q102 -227 90 -207 Q111 -151 89 -93 Q103 -77 92 -66 Q83 -61 72 -73 Q0 -48 -75 -72 Q-90 -59 -99 -71 Q-104 -79 -91 -94 Q-111 -153 -92 -211 Q-105 -230 -88 -239Z',
               color,(-104,-246,211,186),7)
        a.line('M-87 -203 Q-63 -224 -44 -223 M74 -211 Q92 -171 80 -124 M-84 -103 Q-70 -84 -45 -82','#9d9bc7',4)
        if front:
            monster_face(a,key,-159)
            a.line('M-43 -251 h23 l-24 20 h23 M-8 -269 h19 l-19 16 h19 M22 -275 h14 l-14 12 h14','#766bb7',4)
        else:
            # 枕套背面有重疊縫線、針腳和露出側邊的洗標。
            a.line('M-76 -169 Q0 -187 79 -168 M-78 -159 Q0 -177 80 -158','#a097bf',3)
            a.add('path',d='M-70 -164 Q0 -181 71 -164',fill='none',stroke='#fffaff',
                  stroke_width=2,stroke_dasharray='4 5')
            a.path('M87 -141 L110 -135 L106 -114 L87 -119Z','#e9d9ff',weight=3)
            a.line('M94 -133 l10 3 m-11 3 l7 2','#8b72ac',2)
        if action == 'atk':
            saved = a.layer
            a.group(f'translate({xy(hands[1])}) scale(1.23)')
            a.path('M-12 -8 Q6 -19 17 -3 Q19 6 9 11 Q1 18 -13 12Z',color,(-13,-16,32,32),4)
            a.layer = saved
    elif key == 'mosquito':
        for side in (-1,1):
            saved = a.layer
            flutter = (i%2)*15 if action in ('run','atk') else 0
            a.group(f'rotate({side*flutter} 0 -166) scale({side} 1)').set('opacity', '.83')
            a.path('M23 -177 Q54 -260 101 -224 Q124 -202 90 -169 Q57 -146 23 -161Z',
                   '#a9e5e6',(23,-235,91,81),5)
            a.line('M33 -169 Q65 -182 97 -213 M56 -181 Q69 -182 88 -180','#e8ffff',3)
            a.layer = saved
        for y,rx,ry in [(-76,26,28),(-112,30,27),(-148,33,31),(-186,38,31)]:
            a.oval(0,y,rx,ry,color)
            a.line(f'M{-rx+3} {y+8} Q0 {y+17} {rx-3} {y+8}','#477b32',4)
        a.line('M-20 -238 Q-64 -268 -44 -281 M19 -239 Q66 -265 48 -286',INK,5)
        a.oval(-44,-281,6,7,'#e87177',3)
        a.oval(48,-286,6,7,'#e87177',3)
        if action == 'atk':
            # 突刺時只見從側面伸出的針嘴，起點藏在頭殼後面。
            a.path('M31 -219 Q52 -225 63 -217 L122 -183 L60 -202 L30 -203Z',
                   '#b8cc87',(30,-225,92,42),6)
        a.oval(0,-226,42,37,'#78bb53')
        if front:
            monster_face(a,key,-232)
        else:
            a.line('M-23 -225 q23 15 45 -2','#427c36',4)
        if front:
            a.path('M15 -212 Q28 -223 36 -213 L104 -181 L33 -197Z','#b8cc87',(15,-220,89,39),5)
    elif key == 'lunch':
        a.path('M-80 -179 Q0 -195 78 -179 Q89 -174 91 -158 L80 -78 Q75 -62 57 -61 H-59 Q-79 -62 -83 -83 L-91 -155 Q-93 -173 -80 -179Z',
               color,(-92,-187,184,127),7)
        if front:
            for d in ('M-73 -156 q28 -13 60 -7 v44 q-30 9 -57 0Z',
                      'M-2 -163 q47 -8 74 7 l-4 36 q-38 8 -70 1Z',
                      'M-70 -108 q68 8 137 0 l-6 30 q-67 9 -125 0Z'):
                a.path(d,'#7e99b0',weight=3)
                a.line(d,'#d5e5ef',2)
        a.path('M-54 -202 Q-53 -222 -24 -259 Q-2 -295 18 -272 Q43 -253 62 -219 Q74 -193 49 -184 H-43 Q-58 -189 -54 -202Z',
               WHITE,(-56,-281,124,98),6)
        if front:
            a.path('M-22 -213 Q4 -221 26 -211 L26 -183 H-22Z','#355453',(-22,-219,48,36),4)
            monster_face(a,key,-241)
        else:
            # 餐盤背面用連續的翻邊和沖壓底圈，飯糰背後只留米粒。
            a.path('M-77 -160 Q0 -178 77 -160 L68 -86 Q64 -76 50 -75 H-50 Q-65 -75 -69 -90Z',
                   '#8299ad',(-77,-175,154,100),4)
            a.path('M-57 -144 Q0 -155 57 -144 L51 -93 Q0 -83 -51 -93Z',
                   '#aebfcd',(-57,-153,114,70),4)
            a.line('M-70 -154 Q0 -168 66 -155 M-47 -135 Q-20 -141 23 -140','#e4eff5',3)
            a.line('M-33 -222 l7 -8 M25 -244 l8 10 M40 -220 l6 7','#d2c5b8',3)
        if not front:
            saved = a.layer
            angle = [0,42,76,53][i] if action == 'atk' else 0
            a.group(f'translate({xy(hands[1])}) rotate({angle}) scale({1.23 if action == "atk" else 1})')
            tube(a,[(0,13),(0,-42)],'#a3bac8',7,3)
            a.oval(0,-50,12,17,'#b5cad7',4)
            a.line('M-6 -52 q1 -6 6 -8',WHITE,3)
            a.layer = saved
    else:
        a.path('M-88 -302 L69 -314 L105 -289 L98 -104 L-61 -78 L-101 -105Z',
               '#f7e5ba',(-101,-314,206,236),7)
        a.path('M-99 -304 Q-83 -318 65 -324 L94 -307 L85 -113 L-81 -94 L-104 -113Z',
               color,(-104,-324,198,230),8)
        a.line('M-83 -295 L-89 -122 M-69 -304 L-74 -117 M91 -119 L-65 -98','#736380',4)
        if front:
            a.oval(0,-257,63,61,'#c67752',7)
            a.oval(0,-257,53,51,'#fff0c4',4)
            for j in range(12):
                angle=j*math.tau/12
                p=(44*math.sin(angle),-257+43*math.cos(angle))
                q=(38*math.sin(angle),-257+36*math.cos(angle))
                a.line(f'M{xy(p)} L{xy(q)}','#805560',3)
            a.line('M-15 -278 L0 -257 L27 -274',INK,7)
            a.oval(0,-257,5,5,'#e0404c',3)
            a.line('M-18 -231 q16 13 34 -3','#8c4248',4)
            a.path('M-87 -224 L-105 -191 L-81 -139 L-44 -199Z','#e84652',(-105,-224,61,85))
            a.path('M72 -231 L102 -208 L112 -146 L53 -166Z','#e84652',(53,-231,59,85))
        else:
            a.path('M-63 -315 Q-47 -367 0 -370 Q54 -370 67 -322 L59 -303 L-61 -297Z',
                   '#b27762',(-63,-371,130,74),7)
            a.line('M-40 -334 Q-6 -367 36 -337 M-33 -315 H34','#e6a680',5)
            sweep = [0,14,26,8][i] if action == 'atk' else i%2*12
            # 斗篷罩住書背，破布尖角與深淺皺褶順著布幅擺動。
            a.path(f'M-89 -307 Q-8 -282 85 -307 Q64 -199 {108+sweep} -85 '
                   f'L{82+sweep} -101 L{73+sweep} -87 L{52+sweep} -113 L{46+sweep} -91 '
                   'L27 -81 L9 -105 L-1 -90 L-22 -101 L-39 -77 L-51 -100 L-66 -90 '
                   'L-76 -110 L-92 -92 L-109 -88 Q-85 -192 -89 -307Z',
                   '#df354d',(-109,-307,217+sweep,230),7)
            a.line(f'M-65 -279 Q-62 -167 -87 -118 M34 -277 Q28 -172 {48+sweep*.5} -113','#9f233c',5)
            a.line('M-53 -276 Q-17 -267 13 -277','#ff7b78',4)
            a.line('M-15 -250 Q-8 -161 -27 -114 M61 -220 Q67 -167 84 -135','#f65c68',4)
            saved = a.layer
            angle = [3,24,70,38][i] if action == 'atk' else 4
            a.group(f'translate({xy(hands[1])}) rotate({angle}) scale({1.23 if action == "atk" else 1})')
            a.path('M-11 19 L-12 -85 L0 -111 L13 -86 L11 19Z','#f44755',(-12,-111,25,130),5)
            a.shape('polygon','#f6c7a3',weight=3,points='-12,-85 0,-111 13,-86')
            a.line('M-19 6 H20','#ffe588',8)
            a.line('M-4 -75 V-17','#ff9b92',4)
            a.layer = saved

# 四、每格取景與圖集。保留遊戲錨點，越界的揮擊才縮到格內。
def frame(key, action, i, count, geometry):
    w,h,x,y = geometry
    front = action == 'portrait'
    if front:
        w = h = 256
    pad = 180
    a = Art(w+pad*2,h+pad*2)
    a.group(f'translate({pad} {pad})')
    if not front:
        a.group(f'translate({x} {y})')
        if action == 'air':
            a.group(f'translate(0 -108) rotate({[72,-113][i]}) translate(0 105)')
        elif action == 'down':
            a.group('translate(0 -38) scale(1 .58) rotate(87) translate(0 112)')
        elif action == 'hurt':
            a.group('rotate(-11)')
        elif action == 'atk':
            a.group(f'translate({[-2,-7,0,-4][i]} 0) rotate({[-9,2,9,3][i]})')
        elif action == 'super':
            a.group(f'rotate({[-9,7][i]})')
            if key == 'panghu':
                a.group(f'translate(0 -64) rotate({[29,103][i]}) scale(.79 .67) translate(0 105)')
    if key in PEOPLE:
        human(a,key,PEOPLE[key][1],action,i,count)
    else:
        monster(a,key,MONSTERS[key][1],action,i,count)
    png = subprocess.run(['rsvg-convert'],input=ET.tostring(a.root),check=True,capture_output=True).stdout
    with Image.open(BytesIO(png)) as source:
        box = source.getbbox()
        if not box:
            raise ValueError(f'{key}/{action}/{i} SVG 為空')
        art = source.crop(box).convert('RGBA')
    left, top = box[0]-pad, box[1]-pad
    if front:
        factor = min(1,(w-12)/art.width,(h-12)/art.height)
        left = (w-round(art.width*factor))//2
        top = (h-round(art.height*factor))//2
    elif action in ('atk','down','air','super','hurt'):
        factor = min(1,(w-8)/art.width,(h-8)/art.height)
        left = max(4,min(left,w-4-round(art.width*factor)))
        if action in ('down','atk','hurt','super'):
            top = y+3-round(art.height*factor)
        else:
            top = max(4,min(top,h-4-round(art.height*factor)))
    else:
        factor = 1
    if factor < 1:
        art = art.resize((round(art.width*factor),round(art.height*factor)),Image.Resampling.LANCZOS)
    if left < 0 or top < 0 or left+art.width > w or top+art.height > h:
        raise ValueError(f'{key}/{action}/{i} 超出格子 {(left,top,art.width,art.height)}')
    canvas = Image.new('RGBA',(w,h))
    canvas.alpha_composite(art,(left,top))
    return canvas


# 五、預覽從圖集讀取尺寸與播放速率，左打沿同一個錨點翻轉。
PREVIEW = """<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>竹仁跑跑｜角色預覽</title>
<style>
:root{color-scheme:dark;font:16px system-ui;background:#19262e;color:#f7f2df}
body{margin:24px auto;padding:0 16px;max-width:1520px}
section{margin-bottom:16px;padding:15px;border-radius:14px;background:#263741}
h1,h2{margin:0 0 12px}h2{font-size:1.2rem}small{color:#bfcbd1}
.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(124px,1fr));gap:8px}
figure{margin:0;padding:7px;border-radius:8px;background:#354954;text-align:center}
canvas,img{width:100%;height:122px;object-fit:contain;display:block}
.flip{transform:scaleX(-1)}
button{font:inherit;margin:0 0 16px;padding:6px 14px}
</style>
</head>
<body><h1>竹仁跑跑・角色預覽</h1><button type="button">暫停動畫</button><main></main>
<script src="atlas_chars.js"></script>
<script>
const local = path => path.replace(/^assets\\/cartoon\\//, "");
const labels = {run:"跑步", atk:"右打", hurt:"受擊", air:"打飛", down:"倒地", super:"絕招"};
const tracks = [];
for (const [id, actor] of Object.entries(window.ATLAS_CHARS)) {
  const section = document.createElement("section");
  const heading = document.createElement("h2");
  heading.textContent = actor.name + " · " + id;
  const row = document.createElement("div");
  row.className = "row";
  const tile = (element, label) => {
    const figure = document.createElement("figure");
    const caption = document.createElement("figcaption");
    caption.textContent = label;
    figure.append(element, caption);
    row.append(figure);
  };
  const portrait = new Image();
  portrait.src = local(actor.portrait);
  portrait.alt = actor.name + "正面肖像";
  tile(portrait, "肖像");
  for (const [action, anim] of Object.entries(actor.anims)) {
    const image = new Image();
    image.src = local(anim.src);
    const views = action === "atk" ? ["右打", "左打"] : [labels[action]];
    for (const label of views) {
      const canvas = document.createElement("canvas");
      canvas.width = actor.frameW;
      canvas.height = actor.frameH;
      canvas.setAttribute("aria-label", actor.name + label);
      if (label === "左打") canvas.classList.add("flip");
      tile(canvas, label);
      tracks.push({image, anim, canvas, context: canvas.getContext("2d"), previous: -1});
    }
  }
  section.append(heading,row);
  document.querySelector("main").append(section);
}
let paused = false, elapsed = 0, last = 0;
const button = document.querySelector("button");
button.onclick = () => {
  paused = !paused;
  button.textContent = paused ? "播放動畫" : "暫停動畫";
};
function draw(now) {
  if (!paused && last) elapsed += now - last;
  last = now;
  for (const track of tracks) {
    const {image, anim, canvas, context} = track;
    const index = Math.floor(elapsed * anim.fps / 1000) % anim.frames;
    if (!image.naturalWidth || track.previous === index) continue;
    const {width,height} = canvas;
    context.clearRect(0,0,width,height);
    context.drawImage(image,index*width,0,width,height,0,0,width,height);
    track.previous = index;
  }
  requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
</script></body></html>
"""


# 六、重新讀取 PNG 驗證尺寸、透明度、每格內容和接地位置，再排檢查圖。
FPS = {'run':14,'atk':16,'hurt':1,'air':8,'down':1,'super':8}
SAMPLES = {'run':0,'atk':2,'portrait':0}


def verify(path,w,h,count,action,anchor):
    with Image.open(path) as image:
        if image.size != (w*count,h) or image.mode != 'RGBA':
            raise ValueError(f'{path}: 尺寸或色彩模式錯誤')
        frames = []
        for i in range(count):
            cell = image.crop((i*w,0,(i+1)*w,h))
            alpha = cell.getchannel('A')
            box = alpha.getbbox()
            if not box or alpha.getextrema() != (0,255) or any(
                alpha.getpixel(p) for p in ((0,0),(w-1,0),(0,h-1),(w-1,h-1))
            ):
                raise ValueError(f'{path} 第 {i+1} 格透明度或內容錯誤')
            if action in ('run','atk','hurt','down','super') and abs(box[3]-anchor)>12:
                raise ValueError(f'{path} 第 {i+1} 格底部 {box[3]}，預期接近 {anchor}')
            frames.append(cell)
        return frames


def contact(rows):
    w,h = 972, 868
    chart = Image.new('RGBA',(w,h),'#22313a')
    draw = ImageDraw.Draw(chart)
    for n,(key,images) in enumerate(rows):
        x = 12+n%3*320
        y = 10+n//3*216
        draw.rounded_rectangle((x,y,x+308,y+204),radius=14,fill='#354955')
        draw.text((x+12,y+9),key.upper(),fill='#fff0cc')
        for column,(label,image) in enumerate(zip(('RUN 01','ATK 03','PORTRAIT'),images)):
            box = (x+8+column*100,y+29)
            draw.rounded_rectangle((*box,box[0]+94,box[1]+148),radius=7,fill='#455d66')
            # 縮圖使用副本，背面檢查圖仍可取用完整的跑步第一格。
            image = image.copy()
            image.thumbnail((92,144),Image.Resampling.LANCZOS)
            chart.alpha_composite(image,(box[0]+(94-image.width)//2,box[1]+(148-image.height)//2))
            draw.text((box[0]+5,y+184),label,fill='#e2edef')
    chart.convert('RGB').save(OUT/'chars_contact.png')


# 每位角色成對放置完整跑步格，保留透明邊界的取景比例。
def back_check(rows):
    gap = 12
    pairs = [rows[i:i+2] for i in range(0,len(rows),2)]
    width = max(sum(2*(first.width+fifth.width)+gap for _,first,fifth in pair)
                for pair in pairs)
    heights = [max(first.height for _,first,_ in pair)*2+42 for pair in pairs]
    chart = Image.new('RGBA',(width+2*gap,sum(heights)+gap),'#22313a')
    draw = ImageDraw.Draw(chart)
    y = gap
    for pair,height in zip(pairs,heights):
        x = gap
        for key,first,fifth in pair:
            for label,cell in (('01',first),('05',fifth)):
                tile = cell.resize((cell.width*2,cell.height*2),Image.Resampling.NEAREST)
                draw.text((x+8,y+4),f'{key.upper()}  RUN {label}',fill='#fff0cc')
                chart.paste('#455d66',(x,y+22,x+tile.width,y+22+tile.height))
                chart.alpha_composite(tile,(x,y+22))
                x += tile.width
            x += gap
        y += height
    chart.convert('RGB').save(OUT/'chars_back_check.png')


def run_cycle_check(rows):
    # 完整保留每格邊界，標出同一條錨點基準線以比對落地與騰空。
    width,height = 288,432
    label,header = 104,32
    gap = 6
    chart = Image.new('RGBA',(label+8*(width+gap),header+len(rows)*(height+gap)),'#22313a')
    draw = ImageDraw.Draw(chart)
    phases = ('01 CONTACT','02 DOWN','03 PASS','04 FLIGHT',
              '05 CONTACT','06 DOWN','07 PASS','08 FLIGHT')
    for column,phase in enumerate(phases):
        draw.text((label+column*(width+gap)+10,10),phase,fill='#fff0cc')
    for row,(key,frames) in enumerate(rows):
        y = header+row*(height+gap)
        draw.text((8,y+14),key.upper(),fill='#fff0cc')
        for column,cell in enumerate(frames):
            x = label+column*(width+gap)
            draw.rectangle((x,y,x+width-1,y+height-1),fill='#455d66')
            draw.line((x,y+414,x+width-1,y+414),fill='#68818b')
            chart.alpha_composite(cell.resize((width,height),Image.Resampling.LANCZOS),(x,y))
    chart.convert('RGB').save(OUT/'run_cycle_check.png')


def main():
    atlas, rows = {}, []
    # 直接取驗證過的第一格和第五格，另存背面檢查圖。
    backs, cycles = [], []
    for key,(name,*_) in (PEOPLE | MONSTERS).items():
        geo = (192,288,96,276) if key in PEOPLE else MONSTERS[key][2]
        w,h,x,y = geo
        directory = OUT/'chars'/key
        directory.mkdir(parents=True,exist_ok=True)
        base = f'assets/cartoon/chars/{key}'
        item = dict(name=name,frameW=w,frameH=h,anchorX=x,anchorY=y,portrait=f'{base}/portrait.png',anims={})
        counts = {'run':8 if key in PEOPLE or key=='boss' else 6,'atk':4,'hurt':1,'air':2,'down':1}
        if key in PEOPLE:
            counts['super'] = 2
        samples = {}
        for action,count in {**counts,'portrait':1}.items():
            cw,ch = (256,256) if action=='portrait' else (w,h)
            sheet = Image.new('RGBA',(cw*count,ch))
            for i in range(count):
                sheet.paste(frame(key,action,i,count,geo),(i*cw,0))
            png = directory/f'{action}.png'
            sheet.save(png)
            verified = verify(png,cw,ch,count,action,y)
            if action == 'run':
                backs.append((key,verified[0],verified[4]))
                if key in PEOPLE:
                    cycles.append((key,verified))
            if action in counts:
                item['anims'][action] = dict(src=f'{base}/{action}.png',frames=count,fps=FPS[action])
            if action in SAMPLES:
                samples[action] = verified[SAMPLES[action]]
        rows.append((key,[samples[a] for a in SAMPLES]))
        atlas[key] = item
        print(f'{key}: {len(counts)+1} 張 PNG，驗證通過',flush=True)
    (OUT/'atlas_chars.js').write_text('window.ATLAS_CHARS = '+json.dumps(atlas,ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
    (OUT/'chars_preview.html').write_text(PREVIEW,encoding='utf-8')
    contact(rows)
    back_check(backs)
    run_cycle_check(cycles)


if __name__ == '__main__':
    main()
