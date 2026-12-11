# 引擎基线报告（东方资志疏 / LuaSTG Sub）

日期：2026-12-10
目标：把游戏从脚本层到引擎层都还原成可读、可编译、可验证的高级语言源码，作为后续移植与改造的固定参考。

## 1. 固定参考版本

| 项 | 值 |
|---|---|
| 上游仓库 | `Legacy-LuaSTG-Engine/LuaSTG-Sub` |
| 版本 tag | `v0.21.9` |
| commit | `8823fdce1f3b538adce94be0072a8497719d48a1` |
| 发布日期 | 2024-10-02 |
| 许可证 | MIT |
| 主语言 | C++（CMake 构建） |
| 本地位置 | `D:\东方资志疏\engine\`（`D:\lstg-engine` 是指向它的 ASCII 联接点） |

选择依据：`game.exe` 的版本资源与 manifest 均为 `0.21.9.0`，程序集名 `ChuiKingShek.LuaSTG.Sub` 在上游 `write-version.lua` / `LuaSTG.manifest` 中已存在，不是私改标记。

## 2. 二进制与上游的差异（已确认部分）

`game.exe` 为 **32 位 x86**，3.8 MB。差异集中在官方预留的 `LuaSTG/LuaSTG/Custom/` 定制层：

1. **`Custom/AppFrameLuaEx.cpp` 被重写**
   - 启动时依次挂载 `scripts.pkg`、`lang.zip`、`assets.pkg`。
   - 从 exe 字符串区（0x2bb0c0 起）可读出其日志措辞：
     `[luastg] 已加载初始化脚本` / `[luastg] 加载初始化脚本失败` /
     `[luastg] 已加载主脚本` / `[luastg] 加载主脚本失败`。
   - 启动脚本固定为 `launch`，主脚本固定为 `core.lua`（上游是 `launch` + `core.lua/main.lua/src/main.lua` 三选一）。
   - 上游的 `config.json` 回退分支在该版本里已不存在对应日志字符串。

2. **`Custom/ResourcePassword.cpp`**
   - 上游默认返回 `"password"`；本作使用本地 key（放在 `Custom/LocalKey.h`，不纳入版本库；公开源码在缺失时直接 `#error`）。

3. **`Custom/Config.h`**
   - 必须定义 `USING_ENCRYPTION`。该宏会把 Lua API `ExtractRes` 整个编译掉，正好解释 exe 中不存在 `ExtractRes` / `无法写入文件` 等字符串。
   - Steam 层：exe 导入表含 `SteamAPI_Init`、`steam_api.dll`，说明原作构建带 Steamworks SDK；`steam_appid.txt` 为 `2861740`。本仓库当前未放 SDK，配置时会提示 `Ignore Steamworks SDK`，先按“忽略 Steam 层”处理。

4. **未解释但影响很小的字符串差异**
   - 少量日志措辞（如 `Particle*` 提示、`已创建SwapChain` 的空格、`Mesh::Resize` 后缀）与 v0.21.9 不完全一致，可能是构建提交略有前后或链接裁剪所致。
   - 按约定：**不追求编译器层面的逐位一致**，以行为、日志语义、画面为准。

## 3. 本机构建环境（已验证）

| 项 | 值 |
|---|---|
| 编译器 | MSVC 19.52（VS 2026 Community） |
| 生成器 | `Visual Studio 18 2026`，`-A Win32` |
| CMake | 便携版 4.5.1，位于 `build\tools\cmake-4.5.1-windows-x86_64\bin\cmake.exe` |
| 依赖 | CPM 缓存于 `build\packages\`（已全部拉取） |
| 代理 | 构建会话需 `HTTP_PROXY` / `HTTPS_PROXY = http://127.0.0.1:7890`（值不要带尾空格） |

### 踩过的坑（复用价值高）

1. **CMake 3.31 在中文工作目录下崩溃**（`0xC0000409`，崩在编译器探测）。构建前必须 `cd /d D:\lstg-engine` 这类 ASCII 目录。
2. **不能用 Ninja 单配置生成器**：`cmake/import-*.cmake` 使用 `install/$<CONFIG>`、`-A ${CMAKE_GENERATOR_PLATFORM}`、`ALL_BUILD`，只适用于 Visual Studio 多配置生成器。
3. **CMake 3.31 不认 VS 2026**（只到 VS 17 2022 生成器，且探测 MSVC 19.5x 会崩），必须用 CMake ≥ 4.2。
4. **CMake 的 `file(DOWNLOAD)` 不读 git 的代理配置**，要显式设置 `HTTP(S)_PROXY` 环境变量；`set "VAR=value" &&` 必须加引号，否则尾空格会进变量。
5. 首次配置会把 CPM 依赖全部拉到 `build/packages/`，耗时约 8 分钟；之后走缓存约 40 秒。

## 4. 后续里程碑

- **M1 可编译**：v0.21.9 原样编译出 `LuaSTG.exe`（进行中）。
- **M2 可启动**：把 `src/`（Lua）与 `assets/` 以散文件或重打包方式喂给新引擎，跑通到主菜单。
- **M3 行为对齐**：与原版 `game.exe` 对比 `engine.log`、启动流程、Stage1 表现、回放一致性（不做二进制逐位对齐）。
- **M4 定制层复原**：把 `Custom/` 的三处改动以补丁形式落在源码里，形成“与原作等价”的引擎。
- **M5 全量参考**：引擎 C++ 源码 + 游戏 Lua 源码 + 资源 + 构建脚本 + 本文档，构成完整可读工程。

## 5. 构建结果与验证（2026-12-11）

**产物**：`D:\lstg-engine\build\vs\LuaSTG\Release\LuaSTG.exe`，4,692,992 字节，x86，构建时间 2026-12-11 00:59。

**为适配本机工具链打的三处构建补丁**（均不影响游戏逻辑）：

1. `cmake/import-xiph.cmake`、`cmake/import-typography.cmake`、`cmake/import-harfbuzz.cmake`、`cmake/packages.z.cmake`
   外部子工程的 configure 命令追加 `-DCMAKE_POLICY_VERSION_MINIMUM=3.5`。CMake 4.x 移除了对 `cmake_minimum_required(<3.5)` 的兼容，libogg 等老库会直接配置失败。
2. `LuaSTG/CMakeLists.txt`
   `target_link_libraries` 追加 `windowsapp`。MSVC 14.52 的 C++/WinRT `hresult_error` 需要 `RoOriginateLanguageException`，该符号在 `WindowsApp.lib` 中。
3. `LuaSTG/LuaSTG/Utility/xorshift.hpp`
   各 RNG 的 `min()/max()` 改为 `static constexpr`。MSVC 14.52 的 `std::uniform_int_distribution` 要求它们能在编译期求值，否则报 C2131。

**启动验证**：把原版 `scripts.pkg`、`assets.pkg`、`lang.zip` 以硬链接放进 `run_pkg\`，窗口模式启动重建引擎，日志依次出现：

```
[luastg] 已加载初始化脚本
[luastg] 已加载主脚本
[luastg] 初始化完成
[lua] [spboss] complete
[lua] Change Stage 'menu' (mode = nil)
[luastg] SetMusicLoopRange 'menu' : ...
```

即：**重建引擎 = 原版 pkg + 复原的 Custom 层，能完整启动到主菜单。**

未覆盖：Steam 层（本机构建提示 `Ignore Steamworks SDK`）、二进制逐位一致（按约定不追求）。

## 6. 目录约定

```
D:\东方资志疏\
├─ src\        游戏 Lua 源码（已解密解包）
├─ assets\     游戏资源（已解密解包）
├─ engine\     LuaSTG Sub v0.21.9 源码（git，detached at tag）
├─ patches\    定制层复原文件与说明
├─ run_pkg\    用原版 pkg 启动重建引擎的验证目录（硬链接，不占额外空间）
├─ tools\      解包器、字符串比对、PE 探测等工具
└─ docs\       本报告及后续架构文档
```
