@echo off
REM Purana GitHub token hata kar naya lene ke liye (90 din baad). Double-click -> login window -> Token -> naya token paste.
set "ROOT=%~dp0"
(echo protocol=https& echo host=github.com& echo.) | git credential reject
cd /d "%ROOT%repo"
git fetch --depth 1 origin main
echo Agar upar koi error nahi to naya token save ho gaya.
pause
