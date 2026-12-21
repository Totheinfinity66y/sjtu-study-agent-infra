@echo off
setlocal
rem Configurable: OBSIDIAN_EXE (default: per-user Obsidian install location)
if not defined OBSIDIAN_EXE set "OBSIDIAN_EXE=%LOCALAPPDATA%\Programs\Obsidian\Obsidian.exe"
if not exist "%OBSIDIAN_EXE%" (
  echo Obsidian not found. Set OBSIDIAN_EXE to your Obsidian.exe path.
  pause
  exit /b 2
)
start "" "%OBSIDIAN_EXE%" --user-data-dir="%~dp0obsidian-profile"
