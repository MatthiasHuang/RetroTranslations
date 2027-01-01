# 光明與黑暗 III 第一部 王都的巨神

シャイニング・フォースIII シナリオ1 王都の巨神（Shining Force III - Scenario 1 - Outo no Kyoshin）  
SEGA Saturn（SS）｜台灣繁體中文補丁 **RC2**｜`sf3-s1`｜`saturn/shining-force-iii-1`

人名、地名與用語請見[日中名詞表](glossary.md)。

## 適用遊戲載體

請從自己合法持有的日版 **Japan (Rev A)** 製作映像。光碟編號 **GS-9175**，光碟標頭版本 **V2.005**（19980330）。只看檔名或編號無法確定版次，請用下表及 `--check` 辨識。準備 `.cue` 和其中列出的全部 `.bin`，分軌或合軌皆須保留完整的原始磁區與音軌。

| 範圍 | 大小（位元組） | 日版 SHA-1 | 中文 RC2 SHA-1 |
|---|---:|---|---|
| 全碟 | 249,535,440 | `b160911a293d45f7c83a11040040f1e6d6556b92` | `126b756febe5943c1de03f6ad75e77d8cb6c238a` |
| 01 資料軌 | 247,717,344 | `4169bfb491046eac26688054c314233656d08c6b` | `42d46943d6b09a74b0c52f7cac844f9b4a518a39` |
| 02 音軌 | 1,818,096 | `021edf3c2293243d6b6f52028fed44f569946249` | `021edf3c2293243d6b6f52028fed44f569946249` |

全碟檢查碼按軌序連續計算，不含 CUE 文字。第一軌 MODE1/2352 共 105,322 幀，第二軌 AUDIO 共 773 幀（含 150 幀前置間隔）。不可單獨選第一軌，也不要轉成 ISO 或移除音軌。

## 使用方法

不想打指令，可以照[打補丁教學](../../docs/how-to-patch.md)用啟動檔操作，遊戲檔案的準備方式相同。

1. 備份原始光碟與遊戲存檔。保留 [game.json](game.json)、[RC2 補丁](patch/shining-force-iii-1-zh-rc2.patch) 及資料夾結構。另備公開工具 `tools/apply.py` 和 Python 3.8 以上版本。
2. 在含公開工具及 `saturn/shining-force-iii-1` 資料夾的目錄執行下列指令。將 `Japan.cue` 換成實際路徑。第一行只檢查原版；通過後再執行第二行，輸出到尚不存在的 `SF3-RC2` 資料夾。

```bash
python3 tools/apply.py saturn/shining-force-iii-1 "Japan.cue" --check
python3 tools/apply.py saturn/shining-force-iii-1 "Japan.cue" --output SF3-RC2
```

3. 若檢查失敗，請先確認版次、檔名與軌道是否齊全，不要對已套用的映像再打補丁。
4. 工具會驗證中文全碟 SHA-1。成功後，請用模擬器開啟 `Shining Force III - Scenario 1 (ZH RC2).cue`，不要只開啟合併後的 BIN。使用 Beetle Saturn 時，請自備日版 BIOS `sega_101.bin` 並放在模擬器系統目錄。換版本時請使用遊戲內存檔，不要沿用即時存檔。

## 日中對照截圖

左邊是日版，右邊是繁體中文 RC2。兩版使用相同按鍵與幀序，各自從開機執行；原始畫面直接並排。

![標題畫面](screenshots/01-title.png)

![序幕下方對話](screenshots/02-prologue.png)

![序幕上方回應](screenshots/03-reply.png)

![人物與選項](screenshots/04-choice.png)

![章節標題](screenshots/05-chapter.png)

![室內場景與人物對話](screenshots/06-arrival.png)

![室內交談・另一視角](screenshots/07-conversation.png)

## 已測與未測項目

- **本次套用實測**：公開工具從乾淨日版套用補丁，輸出合軌 BIN。按 CUE 分段後，資料軌與含前置間隔的音軌都與 RC2 逐位元相同。輸出 CUE 因檔名、合軌索引與換行不同，並非候選 CUE 的原樣複本；換回分軌格式後相符。
- **本次模擬器實測**：Beetle Saturn v1.32.1（libretro、Japan、無卡匣），日版與 RC2 分別冷開機，確認標題、序幕對話、人物選項、章節標題及開場室內對話。只涵蓋所列流程，不表示全部文字或演出都已確認。
- **未測**：Saturn 實機、其他核心、存讀檔與跨版本相容性、戰鬥與後續章節、所有分支、破關及全遊戲流程。若遇異常，請記下補丁版本、設備、場景與重現步驟，並附上截圖。

## 更新紀錄

- **RC2**：整理第一部既有候選光碟的全碟驗證補丁、名詞表與日中對照截圖，未重新翻譯或更換開機圖。

## 發布注意事項

非官方、非商業專案，與原權利人無關，未獲其背書。遊戲內容、名稱、商標與截圖中的遊戲圖像歸 SEGA 及各原權利人所有。CC BY-NC-SA 4.0 僅適用於專案自行製作的部分，不涵蓋遊戲或第三方素材。請勿散布光碟映像、BIOS 或套用後的遊戲。

第三方字型依各自授權，不隨包提供獨立字型檔。依專案 NOTICE，Fusion Pixel Font 12px 採 SIL OFL 1.1；GNU Unifont T 列有 SIL OFL 1.1 與 GPL 2.0 或更新版本（含字型嵌入例外）。圖片字型另依原授權。
