@echo off
setlocal
cd /d "%~dp0"
echo ================================================================
echo  JUNGLE ZONE - purani TEST files saaf karna
echo ================================================================
echo Yeh sirf purane test folders aur files DELETE karega (wapas nahi aayengi):
echo   - purane test frames: frames, frames_v2 ... frames_v14, frames_oasis_v1 ... frames_oasis_v10
echo   - purane design sheets: design_v9, design_v10, design_v11
echo   - purane preview videos, QA reports, purana soundtrack.wav, __pycache__
echo.
echo Yeh SAFE rahenge: chal rahi video (frames_oasis_v11), design_v12, music_library, Blender,
echo   saari .bat files, dune_test.py, design_test.py, soundtrack_oasis.mp3, JungleZone_Blender_Test.mp4
echo.
echo Band karna ho to yeh window band kar dein. Delete karne ke liye koi bhi key dabayein.
pause >nul
if exist "__pycache__" rd /s /q "__pycache__"
if exist "design_v9" rd /s /q "design_v9"
if exist "design_v10" rd /s /q "design_v10"
if exist "design_v11" rd /s /q "design_v11"
if exist "frames" rd /s /q "frames"
if exist "frames_v2" rd /s /q "frames_v2"
if exist "frames_v3" rd /s /q "frames_v3"
if exist "frames_v4" rd /s /q "frames_v4"
if exist "frames_v5" rd /s /q "frames_v5"
if exist "frames_v6" rd /s /q "frames_v6"
if exist "frames_v7" rd /s /q "frames_v7"
if exist "frames_v8" rd /s /q "frames_v8"
if exist "frames_v13" rd /s /q "frames_v13"
if exist "frames_v14" rd /s /q "frames_v14"
if exist "frames_oasis_v1" rd /s /q "frames_oasis_v1"
if exist "frames_oasis_v2" rd /s /q "frames_oasis_v2"
if exist "frames_oasis_v3" rd /s /q "frames_oasis_v3"
if exist "frames_oasis_v4" rd /s /q "frames_oasis_v4"
if exist "frames_oasis_v5" rd /s /q "frames_oasis_v5"
if exist "frames_oasis_v6" rd /s /q "frames_oasis_v6"
if exist "frames_oasis_v7" rd /s /q "frames_oasis_v7"
if exist "frames_oasis_v8" rd /s /q "frames_oasis_v8"
if exist "frames_oasis_v9" rd /s /q "frames_oasis_v9"
if exist "frames_oasis_v10" rd /s /q "frames_oasis_v10"
if exist "preview_frames_oasis_v7.mp4" del /q "preview_frames_oasis_v7.mp4"
if exist "preview_frames_oasis_v8.mp4" del /q "preview_frames_oasis_v8.mp4"
if exist "qa_frames_oasis_v6.txt" del /q "qa_frames_oasis_v6.txt"
if exist "qa_frames_oasis_v7.txt" del /q "qa_frames_oasis_v7.txt"
if exist "qa_frames_oasis_v8.txt" del /q "qa_frames_oasis_v8.txt"
if exist "soundtrack.wav" del /q "soundtrack.wav"
echo.
echo Saaf ho gaya.
pause
