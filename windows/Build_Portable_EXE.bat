@echo off
setlocal
cd /d "%~dp0\.."

echo === Build AK820 Studio Portable EXE (Windows, senza terminale) ===
python -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
  echo Installazione PyInstaller...
  python -m pip install --upgrade pyinstaller pillow
)

python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name "AK820 Studio" ^
  --icon "assets\icon.ico" ^
  --add-data "static;static" ^
  --add-data "assets\icon.ico;assets" ^
  --hidden-import "hid_win32" ^
  --hidden-import "knob_hook" ^
  --hidden-import "tray_win32" ^
  --hidden-import "updater" ^
  --hidden-import "version" ^
  app.py

if exist "dist\AK820 Studio.exe" (
  copy /Y "dist\AK820 Studio.exe" "AK820 Studio.exe" >nul
  echo.
  echo SUCCESSO! File portable creato: AK820 Studio.exe
)
pause
