# 把竹仁跑跑放上網路（GitHub Pages，免費）

放上網路之後，同學用手機點連結就能玩，也可以「加到主畫面」變成像 App 一樣的圖示。

## 一、第一次設定（大約 10 分鐘）

1. 到 https://github.com 註冊或登入帳號。
2. 右上角「＋」→「New repository」。
   - Repository name 填 `zhuren-run`（之後網址會用到這個名字）
   - 選 **Public**
   - 按「Create repository」
3. 在新的 repository 頁面，點「uploading an existing file」。
4. 把電腦裡 `竹仁跑跑` 資料夾**裡面**的東西全部拖進去（是裡面的檔案和資料夾，不是 `竹仁跑跑` 這個資料夾本身）：
   - `index.html`、`manifest.json`
   - `assets`、`img`、`docs`、`tools` 資料夾
   - 拖曳時 `index.html` 一定要在最外層
5. 按下方綠色的「Commit changes」。
6. 到 repository 上方的「Settings」→ 左邊選單「Pages」。
   - Source 選「Deploy from a branch」
   - Branch 選 `main`，資料夾選 `/ (root)`，按「Save」
7. 等 1～2 分鐘，重新整理頁面，上方就會出現網址：
   `https://你的帳號.github.io/zhuren-run/`

## 二、讓分享預覽圖正常顯示

分享到 LINE、FB 時要顯示大圖，`index.html` 裡的網址必須是完整網址。

1. 打開 `index.html`，找到這兩行：
   ```
   <meta property="og:url" content="https://你的帳號.github.io/zhuren-run/">
   <meta property="og:image" content="https://你的帳號.github.io/zhuren-run/img/og_preview.jpg">
   ```
2. 把「你的帳號」換成你的 GitHub 帳號，再重新上傳 `index.html`。
3. 想確認預覽圖有沒有成功，可以到 FB 的「分享偵錯工具」（Sharing Debugger）貼上網址檢查。

## 三、之後更新遊戲

- 在 repository 頁面按「Add file」→「Upload files」，把改過的檔案拖進去覆蓋，再按「Commit changes」，1～2 分鐘後網站就會更新。
- 手機看到的如果還是舊版，把瀏覽器關掉重開，或是清除快取。

## 四、改了美術之後要做的事

在電腦的終端機裡，進到 `竹仁跑跑` 資料夾，依序執行：

```bash
python3 tools/cartoon/make_chars.py   # 重新產生人物和怪物（改了人物才需要）
python3 tools/cartoon/make_world.py   # 重新產生道具、特效、背景（改了場景才需要）
python3 tools/make_webp.py            # 轉成比較小的 WebP（每次改完圖都要跑）
python3 tools/make_share.py           # 重新產生分享圖和 App 圖示（換了頭像才需要）
```

需要先安裝 Python 3 和 Pillow（`pip3 install pillow`）。人物和場景的程式還需要 `rsvg-convert`，Mac 可以用 `brew install librsvg` 安裝。

## 五、換成真的錄音

目前的音效和音樂都是程式即時合成的。想換成真的錄音：

1. 把 mp3 放進 `assets/audio/`，檔名用音效的名字，例如 `hit.mp3`、`ko.mp3`、`swing.mp3`。所有名字都列在 `index.html` 第 2 章的 `LIB` 裡。
2. 在 `index.html` 第 2 章最上面，把名字加進 `AUDIO_FILES`，例如：
   ```js
   const AUDIO_FILES = ['hit', 'ko', 'swing'];
   ```
