# 东方资志疏 — 引擎源码

《**東方资志疏 ~ Immortal Immanuel**》（Steam App **2861740**）所用 [LuaSTG Sub](https://github.com/Legacy-LuaSTG-Engine/LuaSTG-Sub) **v0.21.9** 引擎的可复现源码构建，附带原作的定制层补丁与资源包打包/解包工具。

> **本仓库不包含任何游戏内容。**
> 没有 Lua 脚本、没有美术、没有音乐、没有 `.pkg` 文件，也**没有解密密钥**。
> 想实际游玩，请自行购买正版。

**语言：** [English](README.md) · 简体中文（本文件） · [繁體中文](README.zh-TW.md)

---

## 购买正版

- **Steam：** <https://store.steampowered.com/app/2861740/>

游戏数据（`scripts.pkg`、`assets.pkg`、`lang.zip`）只随商业版本发行，本项目不转发、不分发。

## 仓库内容

| 路径 | 内容 |
|---|---|
| `engine/` | LuaSTG Sub v0.21.9 源码树（C++17 / CMake / Win32），已复原原作的定制层；第三方依赖已内置，克隆后可直接构建。 |
| `patches/` | 定制层复原文件（`Custom/AppFrameLuaEx.cpp`、`Custom/ResourcePassword.cpp`、`Config.h`）以及对上游 v0.21.9 的完整 diff。 |
| `tools/` | `build_engine.bat`、`pack_pkg.py`（普通 ZIP / WinZip AE-2 AES-256 写入）、`unpack_pkg.py`（需自备口令），以及几个只读的检查脚本。 |
| `docs/` | `engine-parity.md`——原版 `game.exe` 与上游 v0.21.9 的差异、构建记录与踩坑。 |
| `LICENSE` | 上游引擎的 MIT 许可证。 |

## 环境要求

- Windows 10/11，x64 主机
- Visual Studio 2022 或 2026，需安装 **x86** C++ 工具集
- CMake **3.21 以上**（推荐 4.x；CMake 3.x 可能识别不了新版 MSVC 工具集）
- Python 3.9+ 与 `pycryptodome`（仅打包/解包工具需要）
- 首次配置需要联网（CPM 会拉取几个第三方依赖）

## 编译

```bat
tools\build_engine.bat
```

可选：第一个参数传代理地址，例如 `tools\build_engine.bat http://127.0.0.1:7890`。

脚本会用 `Visual Studio 18 2026` 生成器 + `-A Win32` 配置 `engine/`，然后构建 `LuaSTG` 目标。产物：

```
engine\build\vs\LuaSTG\Release\LuaSTG.exe
```

如果用 Visual Studio 2022，请把 `tools/build_engine.bat` 里的生成器改成 `Visual Studio 17 2022`。**不要**使用 Ninja 这类单配置生成器：上游 `cmake/import-*.cmake` 依赖多配置布局（`install/$<CONFIG>`、`-A ${CMAKE_GENERATOR_PLATFORM}`）。

## 编译提示：key 需要你自己合法取得并手工填写

公开资源包口令是不合法的，所以**发布版故意移除了 key**。按现状直接编译会停在编译错误上：

```
LuaSTG/LuaSTG/Custom/ResourcePassword.cpp(…): error C1189:
#error: "No package password is bundled with this source tree. You must obtain the key
through a legitimate channel (for example, from a copy of the game you legitimately own)
and provide it yourself, either by defining ZZS_LOCAL_KEY or by creating Custom/LocalKey.h.
Do not redistribute the key."
```

请通过**合法渠道**取得 key（例如你自己合法持有的游戏副本），然后二选一填进去：

1. **头文件**——新建 `engine/LuaSTG/LuaSTG/Custom/LocalKey.h`：

   ```cpp
   #pragma once
   #define ZZS_LOCAL_KEY "你的key"
   ```

   `LocalKey.h` 已写入 `.gitignore`，请勿提交、也不要随任何发布包分发。

2. **编译宏**——在编译参数里加 `-DZZS_LOCAL_KEY="你的key"`。

没有 key 时引擎读不了 `scripts.pkg` / `assets.pkg`，游戏内容一个都加载不出来——这是有意为之。

## 运行

1. 按上面的方式编译出 `LuaSTG.exe`（需已填入自己的 key）。
2. 把它放进**你自己的游戏安装目录**——即已经含有 `scripts.pkg`、`assets.pkg`、`lang.zip` 的那个目录。
3. 启动即可。默认 1280×960 窗口；键位与显示模式读取 `userdata/setting.json`。

首次启动时，引擎依次挂载 `scripts.pkg`、`lang.zip`、`assets.pkg`，执行 `launch`，再执行 `core.lua`，最后进入标题画面。日志写在 `userdata/engine.log`。

## 工具

```bat
:: 把游戏脚本重打包成普通（未加密）ZIP —— 不需要 key
python tools\pack_pkg.py <源码目录> <输出.pkg>

:: 同上，但输出与原版一致的 WinZip AE-2 / AES-256 格式（本地自用）
python tools\pack_pkg.py <源码目录> <输出.pkg> --key <key>

:: 解包（自备 key；普通 ZIP 不需要）
python tools\unpack_pkg.py <包文件> <输出目录> --key <key>
```

打包器会把产物逐条读回校验。`--key` 也可以用环境变量 `ZZS_PKG_KEY` 提供。

## 兼容性说明

- **Steam 层**：原版 `game.exe` 链接了 Steamworks（appid 2861740）。本构建忽略该层——没有成就、统计与云存档。需要时自行放入 Steamworks SDK 并开启 `USING_STEAM_API`。
- **二进制一致**：这不是逐字节还原。不同编译器版本产出的机器码必然不同，目标是对齐行为（启动流程、关卡、回放、存档）。
- **包格式**：`scripts.pkg` / `assets.pkg` 是 WinZip AE-2 AES-256 ZIP，`lang.zip` 未加密。普通 ZIP 工具能看到容器结构，但内容需要口令。

## 法律声明

- 本项目是**非官方、非商业**的源码复原，仅用于学习、保存与互操作性研究，**与游戏作者、发行方无任何隶属或授权关系**。
- **本仓库不分发任何游戏资源、脚本、音乐、美术或密钥**。游戏的全部权利归其各自作者所有；请购买正版以获取游戏内容。
- `#error` 这道门正是为了让本仓库无法被当作"开箱即用的盗版工具"使用。若你选择编译，取得 key 的合法性以及是否符合你所在地区的法律，由你自行负责。
- 引擎源码为 MIT 许可（见 `LICENSE`）；内置的第三方库各自保留其目录下的许可证。

## 许可证

引擎代码：MIT —— Copyright © 2020-2024 璀境石 及贡献者，详见 [`LICENSE`](LICENSE)。
