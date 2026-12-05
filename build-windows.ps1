$ErrorActionPreference = "Stop"
python -m pip install --upgrade pip
python -m pip install -r requirements-desktop.txt
if (Test-Path dist) { Remove-Item dist -Recurse -Force }
if (Test-Path build) { Remove-Item build -Recurse -Force }
pyinstaller --noconfirm --clean --windowed --name STM32L152RE-Configurator --add-data "index.html;." --add-data "stlink.js;." --add-data "device;device" desktop/main.py
if (!(Test-Path "dist/STM32L152RE-Configurator/STM32L152RE-Configurator.exe")) {
  throw "Build output missing"
}
Compress-Archive -Path "dist/STM32L152RE-Configurator/*" -DestinationPath "dist/STM32L152RE-Configurator-Windows-x64.zip" -Force
Write-Host "Build complete: dist/STM32L152RE-Configurator-Windows-x64.zip"
