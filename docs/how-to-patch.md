# 第一次套用繁體中文補丁

## 先準備

- 自己的日版原版光碟映像。請把 `.cue` 和它指向的 `.bin` 放在一起，保留原檔名。《亞克傳承 III》要準備兩張。
- 《恐怖新聞》有兩軌，《瓦肯羅德》有五軌。合併或分軌的 `.bin` 都可以，音軌不能少。請拖入 `.cue`，不要逐軌拖入。
- 《瓦肯羅德》要用 Saturn 模擬器。使用 Beetle Saturn 時，請自行準備日版 BIOS `sega_101.bin`，放在 RetroArch 的系統資料夾。
- Python 3.8 以上。可以先試著啟動，缺少時再依下方說明安裝。
- 原版所在磁碟要能寫入，並留出比整套光碟映像稍大的空間。程式會建立新資料夾，不會改寫原版。

在專案首頁按 **Code → Download ZIP**。下載後先**解壓縮整個 ZIP**，再打開看得到 `tools` 和 `ps1` 的資料夾。不要只取出啟動檔。

## Windows

1. 連按兩下 **patch-windows.bat**。如果看不到副檔名，找 **patch-windows**。
2. 如果 SmartScreen 顯示「Windows 已保護您的電腦」，請先確認下載來源可信。確認後，若有此選項，按 **其他資訊 → 仍要執行**。如果跳出的是「開啟檔案 - 安全性警告」，按 **執行**。
3. 若提示缺少 Python，從 [Python 官方網站](https://www.python.org/downloads/windows/) 下載適合電腦的安裝程式。若有 **Add python.exe to PATH** 選項請勾選。安裝完成後重新開啟啟動檔。

也可以直接把原版 `.cue` 拖到 **patch-windows.bat** 圖示上，程式會辨識遊戲。

## Mac

1. 連按兩下 **patch-mac.command**。
2. 若 macOS 因無法驗證開發者而阻擋，確認來源可信後，前往 **系統設定 → 隱私權與安全性**，找到剛才被擋的檔案，按 **仍要打開**，依提示確認。
3. 若檔案沒有執行權限，按 **Command + 空白鍵**，搜尋並開啟「終端機」。輸入 `bash`，**再按一次空白鍵**，把 **patch-mac.command** 拖進視窗，按 Return。
4. 若沒有合適的 Python，從 [Python 官方網站](https://www.python.org/downloads/macos/) 下載 macOS 安裝程式，安裝後重新開啟終端機再試。

## Linux（含 Steam Deck）

1. Steam Deck 請先按 **Steam → 電源 → 切換至桌面**。一般 Linux 桌面直接從下一步開始。
2. 在解壓縮後的資料夾空白處按右鍵，選「在此開啟終端機」（SteamOS 可用 Konsole）。
3. 輸入 `bash patch-linux.sh`，按 Enter。這個方式不需要把檔案設為可執行。
4. 若提示缺少 Python，請用發行版的官方套件管理員安裝 Python 3，例如 Ubuntu 可輸入 `sudo apt install python3`。這不是 SteamOS 的指令；Steam Deck 請先確認已更新系統，不要為了套補丁解除系統唯讀保護。

## 選遊戲、拖入光碟、開始玩

1. 看到清單後，輸入遊戲前面的數字，按 Enter。若已自動辨識，就不必選。
2. 每次提示時，把**一張**原版光碟的 `.cue` 拖進視窗，再按 Enter。也可改拖單軌的 `.bin`，同一張不要兩個都拖。多張光碟順序不限。
3. 等到看到「完成！請用模擬器開啟」。新資料夾在第一個輸入檔旁邊。請用模擬器開啟畫面列出的**新檔案**：《亞克傳承 III》開 `.m3u`，其他遊戲開 `.cue`。資料夾裡的 `.bin` 和 `.cue` 都要保留。

## 常見問題

- **光碟版本不符？** 確認選對遊戲、沒有重複拖入同一張，且使用未修改的日版。程式比對的是光碟內容的 SHA-1，改檔名不會改變版本。
- **輸出已存在？** 把先前產生的資料夾移走或重新命名，再試一次。程式不會覆蓋舊檔。
- **空間不足？** 在第一個輸入檔所在的磁碟騰出空間，或把整套原版檔案一起複製到空間足夠的位置再試。
- **只有 CHD？** 不能直接拖入。先用 MAME 的 `chdman` 還原。例如在有該工具的終端機中執行 `chdman extractcd -i "game.chd" -o "game.cue" -ob "game.bin"`，請換成自己的檔名。還原後請選 `.cue`。軌道格式、間隔和檢查碼都必須與支援的版本相符。
- **只想檢查光碟？** 在解壓縮後的資料夾開啟終端機。Windows 可在檔案總管網址列輸入 `cmd` 再按 Enter；Mac 可在終端機輸入 `cd` 加一個空白，拖入該資料夾再按 Return。以下以二代為例，把引號內換成原版檔案完整路徑；Windows 可把 `python3` 換成 `py -3` 或 `python`。三代請改用 `ps1/arc-the-lad-3`，並在 `--check` 前放兩個分別加引號的光碟路徑。這不會產生中文版。

  ```text
  python3 tools/apply.py ps1/arc-the-lad-2 "Arc the Lad II (Japan).cue" --check
  ```
