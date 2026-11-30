@echo off
setlocal
set "SCRIPT=%~dp0scripts\run_buda_local.ps1"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" %*
if errorlevel 1 (
  echo.
  echo The local test did not complete successfully. Check the logs folder.
) else (
  echo.
  echo The local test completed successfully.
)
pause
