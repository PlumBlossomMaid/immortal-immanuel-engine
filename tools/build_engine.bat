@echo off
rem Build LuaSTG Sub (x86, Release) from this repository.
rem Usage: build_engine.bat [http_proxy]
rem Example: build_engine.bat http://127.0.0.1:7890
setlocal
cd /d "%~dp0.."
set "ROOT=%CD%"

if not "%~1"=="" (
    set "HTTP_PROXY=%~1"
    set "HTTPS_PROXY=%~1"
)

rem Requires CMake 3.21+ (4.x recommended) and MSVC with the x86 toolset.
rem Visual Studio 2022 users: replace "Visual Studio 18 2026" with "Visual Studio 17 2022".
cmake -S "%ROOT%\engine" -B "%ROOT%\engine\build\vs" ^
    -G "Visual Studio 18 2026" -A Win32
if errorlevel 1 exit /b 1

cmake --build "%ROOT%\engine\build\vs" --config Release --target LuaSTG --parallel 2
if errorlevel 1 exit /b 1

echo.
echo BUILD OK: %ROOT%\engine\build\vs\LuaSTG\Release\LuaSTG.exe
