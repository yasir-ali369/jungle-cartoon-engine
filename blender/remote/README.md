# Render PC (dost ka PC, RTX 3060) - setup guide

Owner yahin chat mein Claude ke sath kaam karta hai. Dost ka PC sirf **render** karta hai:
GitHub se Claude ki latest script leta hai -> video banata hai -> video + test tasveerein GitHub (branch `renders`) par upload karta hai.
Claude wahan se dekh kar check karta hai aur download link deta hai.

## 1) Ek dafa: GitHub token (owner apne account mein banaye - 3 minute)
1. github.com par login -> upar daayen profile photo -> **Settings**
2. Neeche baayen **Developer settings** -> **Personal access tokens** -> **Fine-grained tokens** -> **Generate new token**
3. Token name: `JZ render PC`, Expiration: **1 year** (khatam ho to R4_NEW_TOKEN.bat)
4. Repository access: **Only select repositories** -> `jungle-cartoon-engine`
5. Permissions -> Repository permissions -> **Contents: Read and write** (baaqi sab No access)
6. **Generate token** -> token copy kar lein (sirf ek dafa dikhta hai). Yeh token sirf isi ek repo ke liye hai.
   Token kabhi chat mein ya kisi aur ko na bhejein.

## 2) Ek dafa: dost ke PC par setup (~15 minute, zyada tar download)
1. Ek khaali folder banayein, jaise `D:\JZRender` (15 GB khaali jagah chahiye).
2. `R1_SETUP.bat` us folder mein rakhein (GitHub se download: blender/remote/R1_SETUP.bat) aur double-click karein.
   - Git na ho to khud install hoga (Windows "allow" poochhe to Yes).
   - Blender 5.3 khud download hoga (~400 MB).
   - GitHub login window aaye to **Token** wala option chun kar token paste karein.
3. "Setup mukammal" aaye to bas.
4. Achha rahe ga ke render ke dauran PC sleep na ho: Settings -> System -> Power -> Sleep = **Never** (dost ki marzi).

## 3) Har dafa render
- **AUTO (behtar):** subah R3_AUTO.bat ek dafa chala dein (ya Startup folder mein shortcut). Har 5 minute GitHub check karta hai; Claude naya JOBID push kare to khud render + upload. Haath se: R2_RENDER.bat.
- Window band karne se render ruk jata hai; dobara double-click = wahin se aage (bane hue frames dobara nahi bante).
- Akhir mein "UPLOAD HO GAYA" likha aaye to Claude ko "render ho gaya" likh dein.

## Claude ke liye (technical)
- `blender/remote/job.txt` = agla kaam (bump JOBID! JOB, SCRIPT, SOUND, FRAMES, HQ). Edit + push to main.
- The render PC force-pushes a single commit to branch `renders` (JOB.txt, blender_log.txt, preview/*.jpg, JOB.mp4) - only the
  latest job is kept (small storage). Check: `git fetch origin renders && git show origin/renders:blender_log.txt`.
  Move a final video to the `videos` branch with engine.publish (or copy) and give the owner the link.
- Scripts read env: JZ_FRAMES (test frames), JZ_HQ (1080p, 64 samples), JZ_NAME (mp4 name). Output folder = argv after `--`.
