@echo off
setlocal

for /f "delims=" %%P in ('where python 2^>nul') do (
  "%%P" -c "import sys; raise SystemExit(0 if sys.version_info[0] >= 3 else 1)" >nul 2>nul
  if not errorlevel 1 (
    set "ALBUM_PYTHON=%%P"
    goto run_python
  )
)

where py >nul 2>nul
if not errorlevel 1 (
  py -3 -c "import sys; raise SystemExit(0 if sys.version_info[0] >= 3 else 1)" >nul 2>nul
  if not errorlevel 1 (
    py -3 "%~dp0make_player.py"
    goto done
  )
  py -3.13 -c "import sys; raise SystemExit(0 if sys.version_info[0] >= 3 else 1)" >nul 2>nul
  if not errorlevel 1 (
    py -3.13 "%~dp0make_player.py"
    goto done
  )
)

if exist "C:\Users\kwanhki\.venvs\album-analysis\Scripts\python.exe" (
  "C:\Users\kwanhki\.venvs\album-analysis\Scripts\python.exe" "%~dp0make_player.py"
  goto done
)

echo Python 3 was not found.
goto done

:run_python
"%ALBUM_PYTHON%" "%~dp0make_player.py"

:done
pause
