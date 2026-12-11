# 東方資志疏 — 引擎原始碼

《**東方资志疏 ~ Immortal Immanuel**》（Steam App **2861740**）所用 [LuaSTG Sub](https://github.com/Legacy-LuaSTG-Engine/LuaSTG-Sub) **v0.21.9** 引擎的可重現原始碼建置，附帶原作的自訂層補丁與資源包封裝／解封裝工具。

> **本儲存庫不包含任何遊戲內容。**
> 沒有 Lua 腳本、沒有美術、沒有音樂、沒有 `.pkg` 檔案，也**沒有解密金鑰**。
> 想實際遊玩，請自行購買正版。

**語言：** [English](README.md) · [简体中文](README.zh-CN.md) · 繁體中文（本檔案）

---

## 購買正版

- **Steam：** <https://store.steampowered.com/app/2861740/>

遊戲資料（`scripts.pkg`、`assets.pkg`、`lang.zip`）僅隨商業版本發行，本專案不轉發、不分發。

## 儲存庫內容

| 路徑 | 內容 |
|---|---|
| `engine/` | LuaSTG Sub v0.21.9 原始碼樹（C++17 / CMake / Win32），已還原原作的自訂層；第三方相依套件已內建，複製後可直接建置。 |
| `patches/` | 自訂層還原檔案（`Custom/AppFrameLuaEx.cpp`、`Custom/ResourcePassword.cpp`、`Config.h`）以及對上游 v0.21.9 的完整 diff。 |
| `tools/` | `build_engine.bat`、`pack_pkg.py`（一般 ZIP / WinZip AE-2 AES-256 寫入）、`unpack_pkg.py`（需自備口令），以及數個唯讀檢查腳本。 |
| `docs/` | `engine-parity.md`——原版 `game.exe` 與上游 v0.21.9 的差異、建置紀錄與踩坑。 |
| `LICENSE` | 上游引擎的 MIT 授權。 |

## 環境需求

- Windows 10/11，x64 主機
- Visual Studio 2022 或 2026，需安裝 **x86** C++ 工具集
- CMake **3.21 以上**（建議 4.x；CMake 3.x 可能辨識不了新版 MSVC 工具集）
- Python 3.9+ 與 `pycryptodome`（僅封裝／解封裝工具需要）
- 首次設定需要連網（CPM 會下載數個第三方相依套件）

## 建置

```bat
tools\build_engine.bat
```

選用：第一個參數可傳代理位址，例如 `tools\build_engine.bat http://127.0.0.1:7890`。

腳本會以 `Visual Studio 18 2026` 產生器 + `-A Win32` 設定 `engine/`，再建置 `LuaSTG` 目標。產物：

```
engine\build\vs\LuaSTG\Release\LuaSTG.exe
```

若使用 Visual Studio 2022，請把 `tools/build_engine.bat` 裡的產生器改成 `Visual Studio 17 2022`。**不要**使用 Ninja 這類單一組態產生器：上游 `cmake/import-*.cmake` 依賴多組態佈局（`install/$<CONFIG>`、`-A ${CMAKE_GENERATOR_PLATFORM}`）。

## 編譯提示：金鑰請自行透過合法管道取得並手動填入

公開資源包口令並不合法，因此**發佈版刻意移除了金鑰**。依現狀直接編譯會停在編譯錯誤：

```
LuaSTG/LuaSTG/Custom/ResourcePassword.cpp(…): error C1189:
#error: "No package password is bundled with this source tree. You must obtain the key
through a legitimate channel (for example, from a copy of the game you legitimately own)
and provide it yourself, either by defining ZZS_LOCAL_KEY or by creating Custom/LocalKey.h.
Do not redistribute the key."
```

請透過**合法管道**取得金鑰（例如你自己合法持有的遊戲副本），然後二選一填入：

1. **標頭檔**——新建 `engine/LuaSTG/LuaSTG/Custom/LocalKey.h`：

   ```cpp
   #pragma once
   #define ZZS_LOCAL_KEY "你的金鑰"
   ```

   `LocalKey.h` 已列入 `.gitignore`，請勿提交、也不要隨任何發佈包散佈。

2. **編譯巨集**——在編譯參數加入 `-DZZS_LOCAL_KEY="你的金鑰"`。

沒有金鑰時引擎讀不了 `scripts.pkg` / `assets.pkg`，遊戲內容一個都載不進來——這是刻意設計。

## 執行

1. 依上述方式編譯出 `LuaSTG.exe`（需已填入自己的金鑰）。
2. 將它放進**你自己的遊戲安裝目錄**——也就是已含有 `scripts.pkg`、`assets.pkg`、`lang.zip` 的那個目錄。
3. 啟動即可。預設為 1280×960 視窗；按鍵與顯示模式讀取 `userdata/setting.json`。

首次啟動時，引擎依序掛載 `scripts.pkg`、`lang.zip`、`assets.pkg`，執行 `launch`，再執行 `core.lua`，最後進入標題畫面。日誌寫在 `userdata/engine.log`。

## 工具

```bat
:: 把遊戲腳本重新封裝成一般（未加密）ZIP —— 不需要金鑰
python tools\pack_pkg.py <原始碼目錄> <輸出.pkg>

:: 同上，但輸出與原版一致的 WinZip AE-2 / AES-256 格式（本機自用）
python tools\pack_pkg.py <原始碼目錄> <輸出.pkg> --key <key>

:: 解封裝（自備金鑰；一般 ZIP 不需要）
python tools\unpack_pkg.py <包檔案> <輸出目錄> --key <key>
```

封裝器會把產物逐筆讀回驗證。`--key` 也可以用環境變數 `ZZS_PKG_KEY` 提供。

## 相容性說明

- **Steam 層**：原版 `game.exe` 連結了 Steamworks（appid 2861740）。本建置忽略該層——沒有成就、統計與雲端存檔。需要時自行放入 Steamworks SDK 並開啟 `USING_STEAM_API`。
- **二進位一致**：這不是逐位元組還原。不同編譯器版本產生的機器碼必然不同，目標是對齊行為（啟動流程、關卡、回放、存檔）。
- **封裝格式**：`scripts.pkg` / `assets.pkg` 是 WinZip AE-2 AES-256 ZIP，`lang.zip` 未加密。一般 ZIP 工具能看到容器結構，但內容需要口令。

## 法律聲明

- 本專案是**非官方、非商業**的原始碼還原，僅供學習、保存與互通性研究，**與遊戲作者、發行方無任何隸屬或授權關係**。
- **本儲存庫不分發任何遊戲資源、腳本、音樂、美術或金鑰**。遊戲的全部權利歸其各自作者所有；請購買正版以取得遊戲內容。
- `#error` 這道關卡正是為了讓本儲存庫無法被當作「開箱即用的盜版工具」使用。若你選擇編譯，取得金鑰的合法性以及是否符合你所在地的法律，由你自行負責。
- 引擎原始碼為 MIT 授權（見 `LICENSE`）；內建的第三方函式庫各自保留其目錄下的授權。

## 授權

引擎程式碼：MIT —— Copyright © 2020-2024 璀境石 及貢獻者，詳見 [`LICENSE`](LICENSE)。
