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
echo Character design sheet ban rahi hai (10-20 min)... yeh window khud band ho jayegi.
"%B%" -b -P "%~dp0design_test.py" -- "%~dp0." >> "%~dp0render_log.txt" 2>&1
echo Design sheet mukammal.
