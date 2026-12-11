# Immortal Immanuel — Engine Source

A reproducible source build of the [LuaSTG Sub](https://github.com/Legacy-LuaSTG-Engine/LuaSTG-Sub) **v0.21.9** engine used by the commercial Touhou fangame **東方资志疏 ~ Immortal Immanuel** (Steam app **2861740**), together with the small custom-layer patch set and the packaging tools needed to mount or repack its data archives.

> **This repository contains no game content.**
> There are no Lua scripts, no artwork, no music, no `.pkg` files and **no decryption key** in here.
> To actually play the game you must own a legitimate copy.

**Languages:** English (this file) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md)

---

## Buy the game

- **Steam:** <https://store.steampowered.com/app/2861740/>

The game data (`scripts.pkg`, `assets.pkg`, `lang.zip`) ships with the commercial release only. This project never redistributes it.

## What is in here

| Path | Contents |
|---|---|
| `engine/` | LuaSTG Sub v0.21.9 source tree (C++17, CMake, Win32) with the game's custom layer restored. Third-party dependencies are vendored, so a fresh clone is buildable. |
| `patches/` | The custom-layer reconstruction (`Custom/AppFrameLuaEx.cpp`, `Custom/ResourcePassword.cpp`, `Config.h`) plus a single diff against upstream v0.21.9. |
| `tools/` | `build_engine.bat`, `pack_pkg.py` (plain / WinZip AE-2 AES-256 writer), `unpack_pkg.py` (BYO key), and a few read-only inspection helpers. |
| `docs/` | `engine-parity.md` — how the shipped `game.exe` differs from upstream v0.21.9, and the build notes. |
| `LICENSE` | MIT license of the upstream engine. |

## Requirements

- Windows 10/11, x64 host
- Visual Studio 2022 or 2026 with the **x86** C++ toolset
- CMake **3.21+** (4.x recommended; CMake 3.x may fail to detect newer MSVC toolsets)
- Python 3.9+ with `pycryptodome` (only for the packaging tools)
- Internet access on the first configure — CPM downloads a few third-party packages

## Build

```bat
tools\build_engine.bat
```

Optional: pass an HTTP proxy as the first argument, e.g. `tools\build_engine.bat http://127.0.0.1:7890`.

The script configures `engine/` with the `Visual Studio 18 2026` generator and `-A Win32`, then builds the `LuaSTG` target. Output:

```
engine\build\vs\LuaSTG\Release\LuaSTG.exe
```

If you use Visual Studio 2022, edit the generator name in `tools/build_engine.bat` to `Visual Studio 17 2022`. Do **not** use single-config generators such as Ninja: the upstream `cmake/import-*.cmake` scripts depend on the multi-config layout (`install/$<CONFIG>`, `-A ${CMAKE_GENERATOR_PLATFORM}`).

## You must supply the package key yourself

Publishing the archive password would not be lawful, so the key is **deliberately removed** from this source tree. As shipped, the build stops with a compile error:

```
LuaSTG/LuaSTG/Custom/ResourcePassword.cpp(…): error C1189:
#error: "No package password is bundled with this source tree. You must obtain the key
through a legitimate channel (for example, from a copy of the game you legitimately own)
and provide it yourself, either by defining ZZS_LOCAL_KEY or by creating Custom/LocalKey.h.
Do not redistribute the key."
```

Obtain the key through a lawful channel — for example, from a copy of the game that you legitimately own — and provide it yourself, in either of two ways:

1. **Header file** — create `engine/LuaSTG/LuaSTG/Custom/LocalKey.h`:

   ```cpp
   #pragma once
   #define ZZS_LOCAL_KEY "your-key-here"
   ```

   `LocalKey.h` is listed in `.gitignore`; keep it out of version control and out of any release.

2. **Compiler definition** — add `-DZZS_LOCAL_KEY="your-key-here"` to the compile flags.

Without the key the engine cannot read `scripts.pkg` / `assets.pkg`, and nothing in the game will load. This is intentional.

## Run

1. Build `LuaSTG.exe` as above (with your own key).
2. Copy it into your game installation folder — the one that already contains `scripts.pkg`, `assets.pkg` and `lang.zip`.
3. Launch it. The default configuration is a 1280×960 window; the engine reads `userdata/setting.json` for key bindings and display mode.

On first start the engine mounts `scripts.pkg`, `lang.zip` and `assets.pkg`, runs `launch`, then `core.lua`, and reaches the title screen. Logs are written to `userdata/engine.log`.

## Tools

```bat
:: Repack game scripts as a plain (unencrypted) ZIP -- no key needed
python tools\pack_pkg.py <src-dir> <out.pkg>

:: Same, in the original WinZip AE-2 / AES-256 format (local use)
python tools\pack_pkg.py <src-dir> <out.pkg> --key <key>

:: Unpack an archive (BYO key; plain ZIPs need none)
python tools\unpack_pkg.py <pkg-file> <out-dir> --key <key>
```

The packer verifies its own output by reading every entry back. `--key` can also be supplied through the `ZZS_PKG_KEY` environment variable.

## Compatibility notes

- **Steam layer:** the original `game.exe` links Steamworks (`appid 2861740`). This build ignores it — no achievements, stats or cloud saves. Add the Steamworks SDK and enable `USING_STEAM_API` if you need them.
- **Binary identity:** this is *not* a byte-for-byte reconstruction. Different compiler versions produce different code; the goal is behavioural parity (startup sequence, stages, replays, saves).
- **Archive format:** `scripts.pkg` / `assets.pkg` are WinZip AE-2 AES-256 ZIPs; `lang.zip` is unencrypted. Any standard ZIP tool can inspect the container, but the payload needs the key.

## Legal

- This is an **unofficial, non-commercial** source reconstruction, made for study, preservation and interoperability. It is **not affiliated with or endorsed by** the game's author or publisher.
- **No game assets, scripts, music, artwork or keys are distributed here.** All rights to the game remain with their respective authors. Purchase the game to obtain its content.
- The `#error` guard exists specifically so that this repository cannot be used as a turnkey piracy tool. If you build it, you are responsible for obtaining the key lawfully and for complying with the laws of your jurisdiction.
- Engine source is MIT-licensed (see `LICENSE`); vendored third-party libraries keep their own licenses in their respective directories.

## License

Engine code: MIT — Copyright © 2020-2024 璀境石 and contributors, see [`LICENSE`](LICENSE).
