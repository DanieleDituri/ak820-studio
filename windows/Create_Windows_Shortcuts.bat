@echo off
setlocal
cd /d "%~dp0\.."

echo === Creazione collegamenti Windows per AK820 Studio ===
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$root = (Get-Location).Path; " ^
  "$exe = Join-Path $root 'AK820 Studio.exe'; " ^
  "$icon = Join-Path $root 'assets\icon.ico'; " ^
  "$pyw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source; " ^
  "$ws = New-Object -ComObject WScript.Shell; " ^
  "foreach ($dir in @([Environment]::GetFolderPath('Desktop'), (Join-Path ([Environment]::GetFolderPath('Programs')) 'AK820 Studio'))) { " ^
  "  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }; " ^
  "  $sc = $ws.CreateShortcut((Join-Path $dir 'AK820 Studio.lnk')); " ^
  "  if (Test-Path $exe) { $sc.TargetPath = $exe; $sc.Arguments = ''; } " ^
  "  elseif ($pyw) { $sc.TargetPath = $pyw; $sc.Arguments = '\"' + (Join-Path $root 'app.py') + '\"'; } " ^
  "  else { $sc.TargetPath = 'wscript.exe'; $sc.Arguments = '\"' + (Join-Path $root 'Launch AK820 Studio.vbs') + '\"'; }; " ^
  "  $sc.WorkingDirectory = $root; " ^
  "  if (Test-Path $icon) { $sc.IconLocation = $icon }; " ^
  "  $sc.Description = 'AK820 Studio - Gestione RGB e Schermino AJAZZ AK820 Pro'; " ^
  "  $sc.Save(); " ^
  "}"

echo.
echo Collegamenti creati sul Desktop e nel Menu Start (senza terminale visibile)!
pause
