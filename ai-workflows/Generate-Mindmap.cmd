@echo off
setlocal
rem Configurable: NODE_EXE (default: node on PATH), requires Node.js >= 22
if not defined NODE_EXE set "NODE_EXE=node"
"%NODE_EXE%" "%~dp0scripts\render.mjs" "%~1" --open
if errorlevel 1 (
  echo Markmap generation failed. See the error above.
  pause
  exit /b 1
)
echo HTML, SVG and PNG saved under vault\20-Exports.
pause
