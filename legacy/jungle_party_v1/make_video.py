import sys, subprocess, time
from multiprocessing import Pool
FPS = 30
def work(i):
    from story import all_items, camera
    from render import render
    t = i / FPS
    return render(t, all_items(t), camera(t)).tobytes()
if __name__ == '__main__':
    from story import DUR
    n = int(DUR * FPS)
    out = sys.argv[1]
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1280x720',
                           '-r', str(FPS), '-i', '-', '-i', 'audio.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
                          stdin=subprocess.PIPE)
    t0 = time.time()
    with Pool(2) as pool:
        for k, buf in enumerate(pool.imap(work, range(n), chunksize=4)):
            ff.stdin.write(buf)
            if k % 150 == 0:
                print(k, n, round(time.time() - t0, 1), flush=True)
    ff.stdin.close(); ff.wait()
    print('done', time.time() - t0)
