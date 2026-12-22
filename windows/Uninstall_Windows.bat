@echo off
setlocal
echo === Disinstallazione AK820 Studio ===
taskkill /F /IM "AK820 Studio.exe" >nul 2>&1

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$dest = Join-Path $env:LOCALAPPDATA 'Programs\AK820 Studio'; " ^
  "Remove-Item (Join-Path ([Environment]::GetFolderPath('Desktop')) 'AK820 Studio.lnk') -ErrorAction SilentlyContinue; " ^
  "Remove-Item (Join-Path ([Environment]::GetFolderPath('Programs')) 'AK820 Studio.lnk') -ErrorAction SilentlyContinue; " ^
  "Remove-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run' -Name 'AK820Studio' -ErrorAction SilentlyContinue; " ^
  "Remove-Item -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\AK820Studio' -Recurse -ErrorAction SilentlyContinue; " ^
  "Write-Host 'Collegamenti e voci di registro rimossi.'"

echo Rimozione cartella di installazione...
timeout /t 1 /nobreak >nul
start "" /b cmd /c "timeout /t 2 /nobreak >nul & rmdir /s /q "%LOCALAPPDATA%\Programs\AK820 Studio""
echo Disinstallazione completata! (I profili salvati in %%APPDATA%%\AK820 Studio restano preservati.)
pause
