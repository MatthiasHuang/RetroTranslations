# 新增遊戲

一個遊戲一個資料夾，依主機分類。系列作的每一代各自獨立。

```text
<主機>/<遊戲英文名>/
  README.md        版本、使用方法、對照截圖、已知問題、更新紀錄
  game.json        光碟檢查碼與補丁資料，tools/apply.py 會讀取
  glossary.md      中日名詞表
  patch/           最新版補丁
  screenshots/     對照截圖，左邊日版、右邊中文版
```

- 主機資料夾：`ps1`、`saturn`，其他依此類推。
- 資料夾名稱：小寫英文加連字號，例如 `saturn/shining-force-3-scenario-1`。
- 截圖：`01-title.png`、`02-opening.png` 依序編號，兩邊必須是同一個畫面。
- 出新版時：換掉 `patch/` 裡的補丁，更新 `game.json`、遊戲 README 的光碟表（含中文版 SHA-1）和更新紀錄，以及首頁的版本。
- 新增第三方字型或素材時，寫進 `NOTICE.md`，並把授權全文放進 `licenses/`。
- 不要提交遊戲光碟、BIOS、存檔，或可以直接讀出原版內容的檔案。

`tools/apply.py` 支援 PS1 單軌和多軌光碟，以及 Saturn 多軌光碟。多軌請在 `tracks` 依序列出軌道格式、長度和前置間隔（以幀為單位）。只套用第一軌可參考《恐怖新聞》，以整張光碟驗證的 `disc-v1` 格式可參考《瓦肯羅德》。其他格式要先擴充並測試過，才能放上來。
