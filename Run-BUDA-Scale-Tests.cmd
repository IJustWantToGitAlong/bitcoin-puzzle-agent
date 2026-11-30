@echo off
setlocal
set "SCRIPT=%~dp0scripts\run_buda_scale_tests.ps1"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" %*
if errorlevel 1 (
  echo.
  echo The scale test failed. Check the summary and logs folders.
) else (
  echo.
  echo All requested scale tests passed.
)
pause
