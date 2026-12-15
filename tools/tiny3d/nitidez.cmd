@echo off
rem Agranda la textura de frente de Tiny con IA (Real-ESRGAN, gratis; usa la placa de video).
rem Programa: %LOCALAPPDATA%\realesrgan (realesrgan-ncnn-vulkan-20220424-windows.zip de
rem https://github.com/xinntao/Real-ESRGAN/releases, v0.2.5.0). Modelo realesrgan-x4plus.
rem Uso (después de busto_vistas.py):  tools\run_limited.ps1 tools\tiny3d\nitidez.cmd
rem Después: python tools\build_assets.py (deja frente.jpg al doble de la ficha).
set EXE=%LOCALAPPDATA%\realesrgan\realesrgan-ncnn-vulkan.exe
set BUSTO=%~dp0..\..\art_source\tiny3d\busto
"%EXE%" -i "%BUSTO%\textura_frente.png" -o "%BUSTO%\textura_frente_x4.png" -n realesrgan-x4plus -s 4 -m "%LOCALAPPDATA%\realesrgan\models"
