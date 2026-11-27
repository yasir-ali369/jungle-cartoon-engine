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
echo Blender test (14 test tasveerein, 20-30 min) chal raha hai... yeh window khud band ho jayegi.
set "JZ_FRAMES=1500,3070,4000,4600,5281,5401,5821,6301,6500,6701,6960,7231,8401"
"%B%" -b -P "%~dp0dune_test.py" -- "%~dp0." >> "%~dp0render_log.txt" 2>&1
echo Test mukammal.
