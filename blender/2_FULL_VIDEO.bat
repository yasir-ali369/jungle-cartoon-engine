@echo off
setlocal
set "B="
for /d %%D in ("%~dp0blender*") do if exist "%%D\blender.exe" set "B=%%D\blender.exe"
for /d %%D in ("D:\blender*" "D:\JungleZone3D\blender*") do if not defined B if exist "%%D\blender.exe" set "B=%%D\blender.exe"
if not defined B for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender*") do if exist "%%D\blender.exe" set "B=%%D\blender.exe"
if not defined B for /f "delims=" %%P in ('where blender 2^>nul') do set "B=%%P"
if not defined B (
  echo Blender nahi mila. Pehle blender.org se Blender install karein. > "%~dp0render_log.txt"
  echo Blender nahi mila. Pehle blender.org se Blender install karein.
  pause
  exit /b 1
)
echo Jungle Zone Blender video ban rahi hai... (1-2 ghante). Window band na karein. Computer sleep na ho.
"%B%" -b -P "%~dp0dune_test.py" -- "%~dp0." >> "%~dp0render_log.txt" 2>&1
echo Video mukammal: JungleZone_Blender_Test.mp4
pause
