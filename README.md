# RetroTranslations

復古遊戲的繁體中文化（台灣用語），由 AI 協助翻譯與製作。製作：馬修肥宅漢化組。

*Unofficial Traditional Chinese (Taiwan) fan translations of retro games, made with AI assistance. Patches only: you need your own original disc.*

## 遊戲列表

| 主機 | 遊戲 | 版本 | 說明 |
|---|---|---|---|
| PS1 | 亞克傳承（Arc the Lad） | V1.0 | [前往](ps1/arc-the-lad-1/) |
| PS1 | 亞克傳承 II（Arc the Lad II） | V1.0 | [前往](ps1/arc-the-lad-2/) |
| PS1 | 亞克傳承 III（Arc the Lad III） | V1.0 | [前往](ps1/arc-the-lad-3/) |
| PS1 | 恐怖新聞（Kyoufu Shinbun） | V1.1 | [前往](ps1/kyoufu-shinbun/) |
| SS | 瓦肯羅德（Wachenröder） | V1.0 | [前往](saturn/wachenroder/) |
| SS | 光明與黑暗 III 第一部 王都的巨神（Shining Force III - Scenario 1 - Outo no Kyoshin） | RC2 | [前往](saturn/shining-force-iii-1/) |
| SS | 光明與黑暗 III 第二部 遭狙擊的神子（Shining Force III - Scenario 2 - Nerawareta Miko） | RC1 | [前往](saturn/shining-force-iii-2/) |
| SS | 光明與黑暗 III 第三部 冰壁的邪神宮（Shining Force III - Scenario 3 - Hyouheki no Jashinguu） | RC1 | [前往](saturn/shining-force-iii-3/) |
| SFC | 半熟英雄（Hanjuku Hero） | V1.0 | [前往](sfc/hanjuku-hero/) |

每個遊戲資料夾都有：說明、補丁、原文與中文的名詞表、原版與中文版的對照截圖。

## 怎麼使用

先準備你自己的原版遊戲檔（要哪個地區、哪個版本，以各遊戲頁面為準），電腦要有免費的 Python 3.8 以上：

| 遊戲載體 | 主機 | 要準備的檔案 | 拖進視窗的檔案 |
|---|---|---|---|
| 光碟 | PS1、SS | `.cue` 和全部 `.bin` | `.cue` |
| 卡帶 | SFC、FC、MD 等 | 解壓縮後的單一遊戲檔，例如 `.sfc`、`.nes`、`.md` | 那一個遊戲檔 |

目前有哪些主機的遊戲，以上面的列表為準。

1. 按本頁的 **Code → Download ZIP**，把整個 ZIP 解壓縮。
2. 開啟你的系統用的啟動檔：

   | 系統 | 啟動檔 | 開啟方式 |
   |---|---|---|
   | Windows | `patch-windows.bat` | 連按兩下 |
   | Mac | `patch-mac.command` | 連按兩下 |
   | Linux、Steam Deck | `patch-linux.sh` | 在終端機輸入 `bash patch-linux.sh` |

3. 選遊戲，再照上表把檔案拖進視窗。中文版會放在原版旁邊的新資料夾，原版檔案不會被更動。

**[詳細教學](docs/how-to-patch.md)**：安裝 Python、系統安全警告怎麼處理、常見問題。

## 注意事項

- 這裡不提供遊戲載體映像、BIOS 或下載連結，請勿在 Issues 索取。
- 補丁必須搭配遊戲頁面指定的同一版原版，地區或版本不同就無法套用。
- 目前只在模擬器上測過。安裝程式只在 Mac 實際跑過，Windows 和 Linux 尚未實測。《亞克傳承》三作和《瓦肯羅德》尚未從頭玩到結局。歡迎開 Issue 回報問題，請附上截圖、版本號和場景。

## 授權

本專案製作的譯文、名詞表、補丁、說明和工具採用 [CC BY-NC-SA 4.0](LICENSE)：可以分享和改作，但要標示出處、不得商用、並以相同方式授權。

以下不屬於本專案，也不在上述授權範圍內，詳見 [NOTICE.md](NOTICE.md)：

- 遊戲本身、商標，以及截圖中的遊戲畫面，權利屬於原權利人。
- 補丁中使用的字型，依字型各自的授權。

本專案為非官方作品，與原廠無關。

想新增遊戲，請看 [docs/adding-a-game.md](docs/adding-a-game.md)。
