@echo off
setlocal EnableExtensions
REM Jungle Zone - render the current job (blender\remote\job.txt) and upload the result to GitHub (branch "renders").
REM Can be stopped any time (close the window); double-click again = it continues where it stopped.
set "ROOT=%~dp0"
set "B=%ROOT%blender-5.3.0-windows-x64\blender.exe"
cd /d "%ROOT%repo" || (echo repo folder nahi mila - pehle R1_SETUP.bat chalayein & pause & exit /b 1)
if /i not "%~1"=="auto" (
  echo Latest scripts GitHub se aa rahi hain...
  git fetch -q --depth 1 origin main
  git reset -q --hard origin/main
)
set "JOB="
set "SCRIPT="
set "SOUND="
set "FRAMES="
set "HQ="
set "JOBID="
for /f "usebackq eol=# tokens=1,* delims==" %%a in ("%ROOT%repo\blender\remote\job.txt") do set "%%a=%%b"
if not defined JOB (echo job.txt mein JOB nahi - Claude se poochein & pause & exit /b 1)
set "W=%ROOT%work\%JOB%"
if not exist "%W%" mkdir "%W%"
if defined SOUND if exist "%ROOT%repo\blender\%SOUND%" copy /y "%ROOT%repo\blender\%SOUND%" "%W%\soundtrack.wav" >nul
set "JZ_FRAMES=%FRAMES%"
set "JZ_HQ=%HQ%"
set "JZ_NAME=%JOB%"
echo.
echo ==================================================
echo  Render: %JOB%   (window band na karein)
echo ==================================================
"%B%" -b -P "%ROOT%repo\blender\%SCRIPT%" -- "%W%" >> "%W%\render_log.txt" 2>&1
echo Render khatam. GitHub par upload ho raha hai...
set "U=%ROOT%upload"
if exist "%U%" rmdir /s /q "%U%"
mkdir "%U%"
copy /y "%W%\blender_log.txt" "%U%\" >nul
if exist "%W%\%JOB%.mp4" copy /y "%W%\%JOB%.mp4" "%U%\" >nul
if exist "%W%\preview" xcopy /y /q "%W%\preview\*.jpg" "%U%\preview\" >nul
echo %JOB%> "%U%\JOB.txt"
cd /d "%U%"
git init -q
git checkout -q -b renders
git add -A
git -c user.name="JZ Render PC" -c user.email="render@junglezone.invalid" commit -q -m "render %JOB%"
git remote add origin https://github.com/yasir-ali369/jungle-cartoon-engine.git
git push -f -q origin renders
if errorlevel 1 (
  echo UPLOAD NAHI HUA - internet/token check karein, phir R2_RENDER.bat dobara chalayein - render dobara nahi hoga.
) else (
  echo UPLOAD HO GAYA. Claude ko bata dein: "render ho gaya".
  if defined JOBID echo done> "%ROOT%work\done_%JOBID%.txt"
)
if /i not "%~1"=="auto" pause
