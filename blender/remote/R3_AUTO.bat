@echo off
setlocal
REM Jungle Zone AUTO render: checks GitHub every 5 minutes. When Claude puts a new job (JOBID) in job.txt,
REM it renders it and uploads the result by itself. Start it once (or put a shortcut in the Startup folder).
set "ROOT=%~dp0"
title Jungle Zone AUTO render - window khuli rehne dein
:loop
cd /d "%ROOT%repo"
git fetch -q --depth 1 origin main
git reset -q --hard origin/main
copy /y "%ROOT%repo\blender\remote\R2_RENDER.bat" "%ROOT%R2_RENDER.bat" >nul
set "JOBID="
for /f "usebackq eol=# tokens=1,* delims==" %%a in ("%ROOT%repo\blender\remote\job.txt") do if /i "%%a"=="JOBID" set "JOBID=%%b"
if defined JOBID if not exist "%ROOT%work\done_%JOBID%.txt" (
  echo %date% %time%  naya kaam mila: %JOBID%
  call "%ROOT%R2_RENDER.bat" auto
)
echo %time%  koi naya kaam nahi - 5 minute baad dobara check...
timeout /t 300 /nobreak >nul
goto loop
