@echo off
setlocal
REM Jungle Zone - one-time setup of a RENDER PC (e.g. the friend's PC with the RTX card).
REM Put this file in an empty folder (e.g. D:\JZRender) and double-click it.
set "ROOT=%~dp0"
cd /d "%ROOT%"
echo ==================================================
echo  Jungle Zone render PC setup
echo ==================================================
where git >nul 2>&1
if errorlevel 1 call :installgit
where git >nul 2>&1
if errorlevel 1 (
  echo.
  echo Git nahi mila. https://git-scm.com/download/win se install karein, phir yeh file dobara chalayein.
  pause
  exit /b 1
)
if not exist "%ROOT%blender-5.3.0-windows-x64\blender.exe" (
  echo Blender 5.3 download ho raha hai, taqreeban 400 MB...
  curl -L -o "%ROOT%blender.zip" https://download.blender.org/release/Blender5.3/blender-5.3.0-windows-x64.zip
  echo Blender extract ho raha hai...
  tar -xf "%ROOT%blender.zip" -C "%ROOT%"
  del "%ROOT%blender.zip"
)
if not exist "%ROOT%blender-5.3.0-windows-x64\blender.exe" (
  echo Blender download nahi hua. Internet check karke dobara chalayein.
  pause
  exit /b 1
)
if not exist "%ROOT%repo\.git" (
  echo GitHub se scripts aa rahi hain. Agar GitHub login window khule to TOKEN wala option chun kar token paste karein.
  git clone --depth 1 --single-branch --branch main https://github.com/yasir-ali369/jungle-cartoon-engine.git "%ROOT%repo"
)
if not exist "%ROOT%repo\.git" (
  echo GitHub se scripts nahi mil sakin. Token check karein aur dobara chalayein.
  pause
  exit /b 1
)
copy /y "%ROOT%repo\blender\remote\R2_RENDER.bat" "%ROOT%R2_RENDER.bat" >nul
copy /y "%ROOT%repo\blender\remote\R3_AUTO.bat" "%ROOT%R3_AUTO.bat" >nul
copy /y "%ROOT%repo\blender\remote\R4_NEW_TOKEN.bat" "%ROOT%R4_NEW_TOKEN.bat" >nul
echo.
echo Setup mukammal! Subah sirf R3_AUTO.bat chala dein - baqi sab khud hoga.
pause
exit /b 0

:installgit
echo Git install ho raha hai...
winget install --id Git.Git -e --source winget --accept-package-agreements --accept-source-agreements
set "PATH=%PATH%;C:\Program Files\Git\cmd"
exit /b 0
