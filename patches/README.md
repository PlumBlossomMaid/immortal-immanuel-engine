# 引擎定制层复原补丁

原作 `game.exe` 与上游 LuaSTG Sub v0.21.9 的差异集中在 `LuaSTG/LuaSTG/Custom/` 目录。本目录给出可直接覆盖的复原文件。

## 应用方法

```bat
copy /y "D:\东方资志疏\patches\custom\AppFrameLuaEx.cpp"   "D:\东方资志疏\engine\LuaSTG\LuaSTG\Custom\AppFrameLuaEx.cpp"
copy /y "D:\东方资志疏\patches\custom\ResourcePassword.cpp" "D:\东方资志疏\engine\LuaSTG\LuaSTG\Custom\ResourcePassword.cpp"
```

然后编辑 `engine\LuaSTG\LuaSTG\Custom\Config.h`，取消这一行的注释：

```cpp
#define USING_ENCRYPTION
```

## 每处改动的依据

### AppFrameLuaEx.cpp

从 `game.exe` 的字符串区（0x2bb0c0 起）可读出原作实际使用的常量与日志：

```
scripts.pkg
lang.zip
assets.pkg
launch
[luastg] 已加载初始化脚本
[luastg] 加载初始化脚本失败
core.lua
[luastg] 已加载主脚本
[luastg] 加载主脚本失败
<LOCAL_KEY>
```

因此复原为：启动时挂载三个包（`lang.zip` 不加密），执行 `launch`，再执行 `core.lua`。

### ResourcePassword.cpp

上游默认返回 `"password"`；本作需要一个 `scripts.pkg` / `assets.pkg` 的 WinZip AES-256 口令。

公开源码**不包含口令**：`ResourcePassword.cpp` 在找不到 `ZZS_LOCAL_KEY` 时会直接 `#error`，要求构建者通过合法渠道（例如自己合法持有的游戏副本）取得口令后自行提供。本地研究构建把口令写在 `Custom/LocalKey.h`（已被 `.git/info/exclude` 排除），不要提交、不要随 Release 分发。

### Config.h：USING_ENCRYPTION

该宏控制 `LuaBinding/LW_FileManager.cpp` 中 `ExtractRes` 这个 Lua API 是否注册：

```cpp
#ifndef USING_ENCRYPTION
    { "ExtractRes", ... },
#endif
```

原作 exe 中不存在 `ExtractRes` / `无法写入文件` / `无法读取文件` 字符串，说明该宏处于开启状态。

## 构建适配补丁（2026-12-11）

以下三处只影响“能不能用本机新版工具链编出来”，不改变游戏行为，已直接改在 `engine/` 工作树里：

| 文件 | 改动 | 原因 |
|---|---|---|
| `cmake/import-xiph.cmake`、`cmake/import-typography.cmake`、`cmake/import-harfbuzz.cmake`、`cmake/packages.z.cmake` | 外部子工程 configure 命令追加 `-DCMAKE_POLICY_VERSION_MINIMUM=3.5` | CMake 4.x 移除了对 `cmake_minimum_required(<3.5)` 的兼容，libogg 等会配置失败 |
| `LuaSTG/CMakeLists.txt` | `target_link_libraries(LuaSTG ...)` 追加 `windowsapp` | MSVC 14.52 的 C++/WinRT `hresult_error` 需要 `RoOriginateLanguageException`（在 `WindowsApp.lib`） |
| `LuaSTG/LuaSTG/Utility/xorshift.hpp` | 各 RNG 的 `min()/max()` 改为 `static constexpr` | MSVC 14.52 的 `std::uniform_int_distribution` 要求编译期求值，否则 C2131 |

## 尚未复原的部分

- **Steamworks**：原作 exe 导入了 `SteamAPI_Init` / `steam_api.dll`，`steam_appid.txt` 为 `2861740`。当前仓库没有 Steamworks SDK，构建时输出 `Ignore Steamworks SDK`。按“忽略免 Steam 补丁”的约定，先不启用；如后续需要成就/统计，再放 SDK 并打开 `USING_STEAM_API`、把 `STEAM_APP_ID` 改为 `2861740`。
- **构建工具集**：原作使用 2024 年的 MSVC（约 14.4x）。本机用 14.52 编译，按约定不追求二进制逐位一致，只对齐行为。
