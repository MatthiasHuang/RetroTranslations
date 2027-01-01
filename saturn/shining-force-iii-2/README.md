# 光明與黑暗 III 第二部 遭狙擊的神子

シャイニング・フォースIII シナリオ2 狙われた神子｜Shining Force III - Scenario 2 - Nerawareta Miko

SEGA Saturn（SS）繁體中文版 **RC1**｜`sf3-s2`｜`saturn/shining-force-iii-2`

[日中名詞表](glossary.md)・[遊戲載體資料](game.json)・[RC1 差分補丁](patch/shining-force-iii-2-zh-rc1.patch)

## 需要的遊戲載體

請自備合法持有的第二部日版 **GS-9188，Rev A（V2.000）**。將 `.cue` 與兩個 `.bin` 放在同一資料夾，保留原檔名與音軌開頭的 150 幀。全碟檢查碼依軌序串接 BIN 計算，不含 CUE。

| 範圍 | 大小（位元組） | 日版 SHA-1 | 中文版 RC1 SHA-1 |
|---|---:|---|---|
| 全碟 | 308,911,680 | `fbf90396a199a3e5c18a2873bfbf15771bc43b47` | `02e511447acd5f23cbe994ffe2c3e3d8a286f471` |
| 01 資料 MODE1/2352 | 307,093,584 | `e21f7ad51af3ef57af9f9f7db58afb2dd642e3ad` | `86aae563442b059d7d7341abc2bda5451348be7f` |
| 02 音訊 AUDIO | 1,818,096 | `021edf3c2293243d6b6f52028fed44f569946249` | `021edf3c2293243d6b6f52028fed44f569946249` |

## 使用方法

不想打指令，可以照[打補丁教學](../../docs/how-to-patch.md)用啟動檔操作，遊戲檔案的準備方式相同。

1. 備份原始光碟檔與遊戲存檔。請使用公開工具套件中的 `tools/apply.py`，不要只選第一軌。
2. 在公開工具套件根目錄執行下列指令。將 `日版.cue` 換成實際路徑。第一行只核對原版；通過後再執行第二行，輸出資料夾必須尚未存在。

```bash
python3 tools/apply.py saturn/shining-force-iii-2 "日版.cue" --check
python3 tools/apply.py saturn/shining-force-iii-2 "日版.cue" --output sf3-s2-rc1
```

3. 確認輸出 BIN 的 SHA-1 符合上表全碟中文版。工具輸出合軌光碟，請保留新的 CUE 與 BIN，不要混用原始分軌 CUE。
4. 使用 Beetle Saturn 時，請將自備的日版 BIOS `sega_101.bin` 放入系統資料夾，再開啟 `sf3-s2-rc1/Shining Force III - Scenario 2 (ZH RC1).cue`。換版前請用遊戲內存檔，不要直接沿用即時存檔。

## 對照截圖

左為日版，右為中文版。每組均取自相同操作時序的同一幀。

![標題畫面](screenshots/01-title.png)

![序幕下方對話](screenshots/02-prologue.png)

![序幕上方回應](screenshots/03-reply.png)

![序幕人物與選項](screenshots/04-prompt.png)

![序幕另一位人物與選項](screenshots/05-choice.png)

![章節標題](screenshots/06-chapter.png)

![開場場景的肖像對話](screenshots/07-dialogue.png)

## 已測與未測項目

- **補丁實測**：公開 `apply.py` 與 `patch.py` 均能辨識並套用。合軌輸出的資料與音訊逐位元符合 RC1，包含音軌前置間隔。合軌 CUE 的檔名與索引寫法不同，轉回分軌布局後與候選 CUE 完全相符。
- **本次模擬器實測**：以 Mednafen Saturn libretro 核心及日版 BIOS 分別冷開機執行日版與候選版，核對至第 10,910 幀的開場對話。僅比對上列場景，不代表其他時點的演出同步或全部文字均已檢查。
- **未測**：Saturn 實機、存讀檔與跨部繼承、戰鬥、後續章節、各分支、破關及全遊戲流程。若遇顯示或操作問題，請記錄版本、設備、場景及重現步驟。

## 更新紀錄

- **RC1**：依第二部既有繁體中文候選光碟製作 `disc-v1` 差分補丁，整理名詞表、全碟檢查碼及日中對照圖；未重翻或重建候選光碟。

## 權利聲明

本專案為非官方、非營利的中文化工作，與 SEGA 或其他權利人無關，亦未獲其背書。遊戲內容、名稱、商標與截圖中的遊戲畫面均屬各自權利人。請勿散布遊戲映像；本包不含完整遊戲、BIOS、存檔或獨立字型檔。

CC BY-NC-SA 4.0 僅適用於本專案自行創作的部分，不涵蓋遊戲及第三方素材。第三方字型依各自授權使用，詳見公開工具套件的 `NOTICE.md` 與 `licenses` 授權文件；本次封裝未新增字型或第三方素材。
