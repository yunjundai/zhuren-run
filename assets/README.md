# 竹仁跑跑美術素材

角色採 Q 版大頭比例與深色輪廓。阿仁用湖水綠袖和黑色左腕錶，小竹用黃袖、齊肩黑髮和黃髮夾。兩人穿側邊有白線的湖水綠運動短褲，正面頭像以綠環紅心呈現胸口校徽。

跑道以磚紅系細顆粒表現 PU 表面。深淺跑道磚和草地磚可混拼，校舍與竹林遠景可水平重複。天空用四階藍色抖色，最底兩列保留透明以便銜接遠景。跑道、草磚與終點格的少量透明像素可露出下方的底色。

## 重新產生

安裝 Python 3.9 以上及 Pillow，在專案根目錄執行以下指令。腳本會重建全部 PNG、清單、預覽與說明。

```sh
python3 -m pip install Pillow
python3 tools/make_pixel_assets.py
```

直接用瀏覽器開啟 [preview.html](preview.html) 即可離線預覽。Canvas 顯示時將 `imageSmoothingEnabled` 設為 `false`。多格素材由左往右排列，來源座標為 `x = 格索引 × frameWidth`、`y = 0`。跑步和揚塵可依清單中的預覽幀率播放，換道在遊戲內可依換道進度取格。

## 陪跑角色

五位陪跑角色的背影跑步圖都是 192×48 的透明 PNG，橫排六格，每格 32×48。正面半身頭像是 64×64 的透明 PNG。學生胸前畫綠環紅心校徽，體育老師以銀灰掛繩和哨子識別。預覽以各角色在清單中的幀率循環播放。

- `npc_red` **阿傑**　平頭男生，戴黑框眼鏡，白色紅袖紅領插肩 T 恤，湖水綠短褲兩側有白條紋。
- `npc_blue` **小晴**　高馬尾女生，跑動時馬尾左右甩，白色藍袖藍領插肩 T 恤，湖水綠短褲。
- `npc_green` **胖虎**　身形較寬的刺短髮男生，白色綠袖綠領插肩 T 恤，湖水綠短褲。
- `npc_orange` **圓圓**　雙丸子頭女生，白色橘袖橘領插肩 T 恤，湖水綠短褲。
- `npc_teacher` **體育老師**　身形較高，戴深藍鴨舌帽，穿白條紋深藍運動外套與長褲，胸前掛銀哨。

## 調色盤

共 37 色，包含透明與半透明色票。以下色碼與生成腳本共用。

保留原有 32 色，擴充 5 色以區分陪跑角色的服裝。藍袖沿用晴空藍並新增藍袖陰影，橘袖新增亮面和陰影，老師的帽子和運動服使用新增的深藍及藍灰。銀哨沿用白布陰影與校舍灰藍。

| 字元 | 用途 | 色碼 |
| --- | --- | --- |
| `.` | 透明 | `#00000000` |
| `K` | 墨黑輪廓 | `#192231` |
| `H` | 黑髮 | `#282735` |
| `h` | 髮絲高光 | `#424055` |
| `S` | 暖膚色 | `#F7BC91` |
| `s` | 膚色陰影 | `#D98D70` |
| `B` | 腮紅 | `#F49B89` |
| `W` | 粉筆白 | `#FFF8ED` |
| `w` | 白布陰影 | `#DBE4E9` |
| `T` | 湖水綠 | `#1FB5B5` |
| `t` | 湖水綠陰影 | `#17777E` |
| `Y` | 金黃色 | `#F5D000` |
| `y` | 金黃色陰影 | `#C89424` |
| `R` | 校徽紅 | `#D74751` |
| `G` | 竹葉綠 | `#408757` |
| `g` | 草綠 | `#6BA061` |
| `v` | 嫩芽綠 | `#8DB76A` |
| `V` | 竹影綠 | `#355E54` |
| `p` | PU 暗紅 | `#9C484F` |
| `P` | PU 磚紅 | `#B95555` |
| `q` | PU 珊瑚紅 | `#CC6660` |
| `Q` | PU 淺紅 | `#DD8070` |
| `A` | 晴空藍 | `#74B6E1` |
| `a` | 天青 | `#95CCE8` |
| `c` | 淡天青 | `#B6DDEC` |
| `C` | 霧藍 | `#D7EBEF` |
| `L` | 校舍灰藍 | `#638696` |
| `l` | 遠景霧灰 | `#85A8AD` |
| `D` | 沙塵 | `#D6AF91C0` |
| `d` | 淡沙塵 | `#F3D5AC68` |
| `U` | 半透明亮白 | `#FFFFFFB8` |
| `u` | 半透明霧白 | `#FFFFFF50` |
| `E` | 藍袖陰影 | `#3676AD` |
| `O` | 橘袖 | `#ED9446` |
| `o` | 橘袖陰影 | `#B65A33` |
| `N` | 運動服深藍 | `#344D78` |
| `n` | 運動服藍灰 | `#536A91` |

## 檔案用途

| 檔案 | 原始尺寸 | 每格 | 格數 | 用途 |
| --- | --- | --- | --- | --- |
| [characters/boy/run_back.png](characters/boy/run_back.png) | 192×48 | 32×48 | 6 | 阿仁背影，六格循環跑步。 |
| [characters/boy/lean_left.png](characters/boy/lean_left.png) | 64×48 | 32×48 | 2 | 阿仁向左換道，從預備到全幅傾斜。 |
| [characters/boy/lean_right.png](characters/boy/lean_right.png) | 64×48 | 32×48 | 2 | 阿仁向右換道，從預備到全幅傾斜。 |
| [characters/boy/portrait.png](characters/boy/portrait.png) | 64×64 | 64×64 | 1 | 阿仁選角用正面半身頭像。 |
| [characters/girl/run_back.png](characters/girl/run_back.png) | 192×48 | 32×48 | 6 | 小竹背影，六格循環跑步。 |
| [characters/girl/lean_left.png](characters/girl/lean_left.png) | 64×48 | 32×48 | 2 | 小竹向左換道，從預備到全幅傾斜。 |
| [characters/girl/lean_right.png](characters/girl/lean_right.png) | 64×48 | 32×48 | 2 | 小竹向右換道，從預備到全幅傾斜。 |
| [characters/girl/portrait.png](characters/girl/portrait.png) | 64×64 | 64×64 | 1 | 小竹選角用正面半身頭像。 |
| [characters/npc/npc_red/run_back.png](characters/npc/npc_red/run_back.png) | 192×48 | 32×48 | 6 | 阿傑背影，六格循環跑步。 |
| [characters/npc/npc_red/portrait.png](characters/npc/npc_red/portrait.png) | 64×64 | 64×64 | 1 | 阿傑正面半身頭像。 |
| [characters/npc/npc_blue/run_back.png](characters/npc/npc_blue/run_back.png) | 192×48 | 32×48 | 6 | 小晴背影，六格循環跑步。 |
| [characters/npc/npc_blue/portrait.png](characters/npc/npc_blue/portrait.png) | 64×64 | 64×64 | 1 | 小晴正面半身頭像。 |
| [characters/npc/npc_green/run_back.png](characters/npc/npc_green/run_back.png) | 192×48 | 32×48 | 6 | 胖虎背影，六格循環跑步。 |
| [characters/npc/npc_green/portrait.png](characters/npc/npc_green/portrait.png) | 64×64 | 64×64 | 1 | 胖虎正面半身頭像。 |
| [characters/npc/npc_orange/run_back.png](characters/npc/npc_orange/run_back.png) | 192×48 | 32×48 | 6 | 圓圓背影，六格循環跑步。 |
| [characters/npc/npc_orange/portrait.png](characters/npc/npc_orange/portrait.png) | 64×64 | 64×64 | 1 | 圓圓正面半身頭像。 |
| [characters/npc/npc_teacher/run_back.png](characters/npc/npc_teacher/run_back.png) | 192×48 | 32×48 | 6 | 體育老師背影，六格循環跑步。 |
| [characters/npc/npc_teacher/portrait.png](characters/npc/npc_teacher/portrait.png) | 64×64 | 64×64 | 1 | 體育老師正面半身頭像。 |
| [track/pu_track_light.png](track/pu_track_light.png) | 32×32 | 32×32 | 1 | 淺色紅色 PU 跑道，可和另一色交錯拼接。 |
| [track/pu_track_dark.png](track/pu_track_dark.png) | 32×32 | 32×32 | 1 | 深色紅色 PU 跑道，可和另一色交錯拼接。 |
| [track/lane_line.png](track/lane_line.png) | 4×32 | 4×32 | 1 | 透明留邊的白色分道線。 |
| [track/finish_line.png](track/finish_line.png) | 64×16 | 64×16 | 1 | 可重複拼接的黑白終點格。 |
| [track/curb.png](track/curb.png) | 16×16 | 16×16 | 1 | 白色頂面搭配灰色側面的跑道路緣。 |
| [background/sky.png](background/sky.png) | 320×120 | 320×120 | 1 | 抖色漸層與像素積雲。 |
| [background/school_skyline.png](background/school_skyline.png) | 320×64 | 320×64 | 1 | 左右可拼接的校舍與竹林遠景。 |
| [background/grass_light.png](background/grass_light.png) | 32×32 | 32×32 | 1 | 淺色草地，可和另一色交錯拼接。 |
| [background/grass_dark.png](background/grass_dark.png) | 32×32 | 32×32 | 1 | 深色草地，可和另一色交錯拼接。 |
| [ui/joystick_base.png](ui/joystick_base.png) | 64×64 | 64×64 | 1 | 半透明白色方向底座。 |
| [ui/joystick_knob.png](ui/joystick_knob.png) | 32×32 | 32×32 | 1 | 半透明白色搖桿滑塊。 |
| [ui/lap_badge.png](ui/lap_badge.png) | 64×24 | 64×24 | 1 | 無文字圈數徽章框。 |
| [ui/progress_frame.png](ui/progress_frame.png) | 160×12 | 160×12 | 1 | 進度條外框，內槽 152×8。 |
| [ui/progress_fill.png](ui/progress_fill.png) | 8×8 | 8×8 | 1 | 可水平重複的湖水綠進度填色。 |
| [ui/button.png](ui/button.png) | 96×32 | 96×32 | 1 | 無文字按鈕框。 |
| [ui/digits.png](ui/digits.png) | 96×12 | 8×12 | 12 | 字格順序為 0123456789:/。 |
| [effects/dust.png](effects/dust.png) | 64×16 | 16×16 | 4 | 腳步揚塵由團聚向外消散。 |
| [effects/speed_lines.png](effects/speed_lines.png) | 64×64 | 64×64 | 1 | 四周放射的半透明速度線。 |

- [manifest.json](manifest.json)　素材規格與文件索引。
- [preview.html](preview.html)　深淺底色的四倍像素預覽與動作播放。
- [README.md](README.md)　風格、調色盤、用途和重建方式。
- [monsters/README.md](monsters/README.md)　下一階段的怪物資料夾說明。
