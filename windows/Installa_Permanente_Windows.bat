@echo off
setlocal
cd /d "%~dp0\.."

echo ============================================================
echo   AK820 Studio - Installazione Permanente Windows (senza UAC)
echo ============================================================
echo.

if not exist "AK820 Studio.exe" (
  echo [!] File "AK820 Studio.exe" non trovato nella cartella corrente.
  echo     Esegui prima "windows\Build_Portable_EXE.bat" oppure scarica AK820-Studio-Windows-Setup.exe da GitHub Releases.
  pause
  exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference = 'Stop'; " ^
  "$src = (Get-Location).Path; " ^
  "$dest = Join-Path $env:LOCALAPPDATA 'Programs\AK820 Studio'; " ^
  "$assets = Join-Path $dest 'assets'; " ^
  "New-Item -ItemType Directory -Force -Path $assets | Out-Null; " ^
  "Copy-Item (Join-Path $src 'AK820 Studio.exe') (Join-Path $dest 'AK820 Studio.exe') -Force; " ^
  "Copy-Item (Join-Path $src 'assets\icon.ico') (Join-Path $assets 'icon.ico') -Force; " ^
  "Copy-Item (Join-Path $src 'windows\Disinstalla_Windows.bat') (Join-Path $dest 'Disinstalla.bat') -Force; " ^
  "$exe = Join-Path $dest 'AK820 Studio.exe'; " ^
  "$ico = Join-Path $assets 'icon.ico'; " ^
  "$ws = New-Object -ComObject WScript.Shell; " ^
  "foreach ($d in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))) { " ^
  "  $sc = $ws.CreateShortcut((Join-Path $d 'AK820 Studio.lnk')); " ^
  "  $sc.TargetPath = $exe; $sc.WorkingDirectory = $dest; $sc.IconLocation = $ico; " ^
  "  $sc.Description = 'AK820 Studio - AJAZZ AK820 Pro RGB & TFT Controller'; $sc.Save(); " ^
  "}; " ^
  "$reg = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\AK820Studio'; " ^
  "New-Item -Path $reg -Force | Out-Null; " ^
  "Set-ItemProperty -Path $reg -Name 'DisplayName' -Value 'AK820 Studio'; " ^
  "Set-ItemProperty -Path $reg -Name 'DisplayVersion' -Value '1.2.0'; " ^
  "Set-ItemProperty -Path $reg -Name 'Publisher' -Value 'Daniele Dituri'; " ^
  "Set-ItemProperty -Path $reg -Name 'InstallLocation' -Value $dest; " ^
  "Set-ItemProperty -Path $reg -Name 'DisplayIcon' -Value $ico; " ^
  "Set-ItemProperty -Path $reg -Name 'UninstallString' -Value ('\"' + (Join-Path $dest 'Disinstalla.bat') + '\"'); " ^
  "Set-ItemProperty -Path $reg -Name 'NoModify' -Value 1 -Type DWord; " ^
  "Set-ItemProperty -Path $reg -Name 'NoRepair' -Value 1 -Type DWord; " ^
  "Write-Host 'Installato con successo in:' $dest"

echo.
echo [OK] AK820 Studio installato!
echo  - Trovi l'icona sul Desktop, nel Menu Start e in Impostazioni ^> App installate.
echo  - I tuoi profili vengono salvati in %%APPDATA%%\AK820 Studio\user_state.json.
echo  - Puoi attivare "Avvia con Windows" direttamente nelle Impostazioni dell'app!
echo.
pause
