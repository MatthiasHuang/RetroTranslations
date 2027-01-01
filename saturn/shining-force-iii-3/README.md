# 光明與黑暗 III 第三部 冰壁的邪神宮

シャイニング・フォースIII シナリオ3 氷壁の邪神宮｜Shining Force III - Scenario 3 - Hyouheki no Jashinguu

SS（Sega Saturn）繁體中文版 **RC1** · `sf3-s3` · `saturn/shining-force-iii-3`

[日中名詞表](glossary.md)（144 筆）・[遊戲載體資料](game.json)・[RC1 補丁](patch/shining-force-iii-3-zh-rc1.patch)

## 適用原版

限日本版 GS-9203，光碟標頭 V1.001（19980825）。請使用自己合法持有的原版，備齊 CUE、資料軌和音軌。全碟檢查碼依軌序串接兩個 BIN 計算，包含音軌前置間隔，不含 CUE。

| 範圍 | 位元組 | 日版 SHA-1 | 中文版 SHA-1 |
|---|---:|---|---|
| 全碟 | 510,412,224 | `b92628ed899aa28f7e321e1187dadb6ab669250a` | `4179799a9e2125435eb4aebdf2eb82fda1092c3b` |
| 01 MODE1/2352（216,239 幀） | 508,594,128 | `6a2646030ff74a98b666726b78003e6505d24285` | `42f84d5d22f4b211bfbd2e3ed658394060340b1a` |
| 02 AUDIO（773 幀，含前置 150 幀） | 1,818,096 | `021edf3c2293243d6b6f52028fed44f569946249` | `021edf3c2293243d6b6f52028fed44f569946249` |

## 使用方法

不想打指令，可以照[打補丁教學](../../docs/how-to-patch.md)用啟動檔操作，遊戲檔案的準備方式相同。

1. 先備份存檔。將原版 CUE 在同一資料夾另存為 `input.cue`。公開套用工具不認得開頭的 `CATALOG 0000000000000`，請只刪除副本的這一行，保留所有 FILE、TRACK、INDEX 行，勿修改或裁切 BIN。
2. 使用專案的 Python 3 公開套用工具。在工具根目錄執行下列命令，將 `input.cue` 換成副本路徑。檢查通過才執行第二行，輸出目錄必須尚不存在。

   ```sh
   python3 tools/apply.py saturn/shining-force-iii-3 "input.cue" --check
   python3 tools/apply.py saturn/shining-force-iii-3 "input.cue" --output "sf3-s3-RC1"
   ```

3. 確認成功訊息的 SHA-1 與上表全碟中文版相符，再以模擬器開啟輸出的 `Shining Force III - Scenario 3 (ZH RC1).cue`，不要單獨載入 BIN 或沿用即時存檔。若版本或軌道不符，請重新核對原版，不要略過檢查。

## 日中對照截圖

左為日版，右為繁體中文 RC1。幀號從冷開機第 1 幀起算。

**標題畫面 · 2300**

![標題畫面](screenshots/01-title.png)

**序幕下方對話 · 3520**

![序幕下方對話](screenshots/02-prologue.png)

**序幕上方回應 · 3830**

![序幕上方回應](screenshots/03-reply.png)

**序幕四行對話框 · 4450**

![序幕四行對話框](screenshots/04-message.png)

**選擇前的對話 · 5380**

![選擇前的對話](screenshots/05-exchange.png)

**第一組人物選項 · 5690**

![第一組人物選項](screenshots/06-prompt.png)

**第二組人物選項 · 6000**

![第二組人物選項](screenshots/07-choice.png)

## 已測項目與已知狀況

- **補丁實測**：公開工具套用至日版後產生合軌 BIN，逐位元比對兩軌與前置間隔均一致。合軌 CUE 與候選分軌 CUE 原文不同；核對索引、還原分軌檔名、目錄碼與換行後，CUE 逐位元相同。
- **模擬器實測**：Beetle Saturn v1.32.1、日本 BIOS sega_101.bin，從冷開機到第 6000 幀的標題、序幕對話及人物選項。後續探索中兩版畫面有不同步的情形，未用作對照或通過依據。
- **未測或未驗證**：Saturn 實機、存讀檔、跨部繼承、戰鬥、其他分支、後續章節、破關與全遊戲相容性。

## 更新紀錄

- **RC1**：以第三部既有繁中候選版製作全碟驗證補丁，整理日中名詞表與對照畫面。未重翻、重建候選光碟或更換開機圖。

## 聲明

本作為非官方中文化，未獲 SEGA 或其他權利人授權或背書。遊戲、名稱、商標及截圖中的遊戲畫面歸各權利人所有。CC BY-NC-SA 4.0 僅涵蓋本專案自製內容；第三方字型及素材依原授權，詳見專案 NOTICE.md 與 licenses 目錄。本包不提供遊戲光碟、BIOS、模擬器或字型檔。
