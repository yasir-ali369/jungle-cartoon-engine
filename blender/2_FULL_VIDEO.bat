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
echo Jungle Zone full video ban rahi hai. Is mein kai din lagte hain (har roz jitni der PC on ho).
echo Window band ho jaye ya PC band karna ho to koi baat nahi: agle din dobara double-click karein, wahin se aage chalegi.
echo Computer sleep na ho.
"%B%" -b -P "%~dp0dune_test.py" -- "%~dp0." >> "%~dp0render_log.txt" 2>&1
echo Agar sab frames ban gaye hon to video taiyar hai (JZ_Ep1_Oasis.mp4 isi folder mein).
pause
