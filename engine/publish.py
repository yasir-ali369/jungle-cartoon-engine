"""Publish a finished episode's full-quality video to the repo's `videos` branch and print a download link.

  python -m engine.publish out/ep003_x            # uses out/ep003_x/ep003_x_master.mp4

Why: the chat can only deliver files up to 30 MB, and GitHub Releases cannot be created from Claude
sessions. The `videos` branch is an orphan branch that only holds videos (main/clones stay small, because
sessions clone main with --depth 1). GitHub's per-file limit is 100 MB, so a master above 95 MB is
re-encoded (2-pass, still full 1080p) to fit. Only the new file is uploaded (partial clone, no old blobs).
The owner opens the printed link (logged in to GitHub, repo is private) and clicks "Download raw file".
"""
import os, subprocess, sys, tempfile

REPO = 'https://github.com/yasir-ali369/jungle-cartoon-engine'
LIMIT_MB = 95.0


def sh(*cmd, cwd=None):
    print('$', ' '.join(cmd))
    subprocess.run(cmd, check=True, cwd=cwd)


def main(outdir, work=None):
    name = os.path.basename(os.path.normpath(outdir))
    master = os.path.join(outdir, name + '_master.mp4')
    if not os.path.exists(master):
        sys.exit('missing ' + master)
    upload = master
    if os.path.getsize(master) / 1e6 > LIMIT_MB:
        from .run import encode_delivery
        dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                             '-of', 'csv=p=0', master]).decode().strip())
        upload = os.path.join(outdir, name + '_full_1080p.mp4')
        encode_delivery(master, upload, dur, LIMIT_MB)
    ep = name.split('_')[0]
    work = work or tempfile.mkdtemp(prefix='videos_')
    if not os.path.exists(os.path.join(work, '.git')):
        r = subprocess.run(['git', 'clone', '--depth', '1', '--filter=blob:none', '--no-checkout', '--branch', 'videos',
                            REPO, work])
        if r.returncode == 0:
            sh('git', 'read-tree', 'HEAD', cwd=work)     # keep earlier videos in the branch (no blob download)
        else:                          # first time: create the orphan branch
            os.makedirs(work, exist_ok=True)
            sh('git', 'init', '-q', '-b', 'videos', cwd=work)
            sh('git', 'remote', 'add', 'origin', REPO, cwd=work)
    dst_rel = '%s/%s' % (ep, os.path.basename(upload).replace('_master', '_full'))
    os.makedirs(os.path.join(work, ep), exist_ok=True)
    sh('cp', upload, os.path.join(work, dst_rel))
    sh('git', 'add', dst_rel, cwd=work)
    msg = '%s full-quality video\n\nCo-Authored-By: Claude <noreply@anthropic.com>' % ep
    sh('git', '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', msg, cwd=work)
    sh('git', 'push', 'origin', 'HEAD:videos', cwd=work)
    link = '%s/blob/videos/%s' % (REPO, dst_rel)
    print('DOWNLOAD LINK:', link)
    return link


if __name__ == '__main__':
    main(sys.argv[1])
