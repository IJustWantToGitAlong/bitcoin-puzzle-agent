@echo off
setlocal
set "SCRIPT=%~dp0scripts\run_buda_partitioned_test.ps1"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" %*
if errorlevel 1 (
  echo.
  echo The partitioned batch test failed. Check artifacts and logs.
) else (
  echo.
  echo Partitioned batch and aggregation test passed.
)
pause
