@echo off
setlocal
rem Configurable via environment variables (see README "配置"):
rem   CANVAS_PYTHON  - Python interpreter with requests installed (default: python on PATH)
rem   OPENCLAW_SJTU  - path to your openclaw-sjtu clone (default: .\openclaw-sjtu)
if not defined CANVAS_PYTHON set "CANVAS_PYTHON=python"
if not defined OPENCLAW_SJTU set "OPENCLAW_SJTU=%~dp0openclaw-sjtu"
set "CANVAS_SCRIPT=%OPENCLAW_SJTU%\scripts\canvas_manager.py"
set "CANVAS_DEFAULT_ROOT=%~dp0"
"%CANVAS_PYTHON%" --version >NUL 2>NUL
if errorlevel 1 (
  echo Missing Python interpreter. Set CANVAS_PYTHON to your sjtu Conda python.exe.
  pause
  exit /b 2
)
if not exist "%CANVAS_SCRIPT%" (
  echo Missing reviewed Canvas manager script. Set OPENCLAW_SJTU to your openclaw-sjtu clone.
  pause
  exit /b 2
)
"%CANVAS_PYTHON%" -B "%CANVAS_SCRIPT%" --help >NUL
if errorlevel 1 (
  echo Canvas manager failed its startup check; see the message above.
  pause
  exit /b
)
"%CANVAS_PYTHON%" -B "%CANVAS_SCRIPT%" %*
if errorlevel 1 pause
exit /b
