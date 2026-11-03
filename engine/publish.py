"""Publish a finished episode's full-quality video to the repo's `videos` branch and print a download link.

  python -m engine.publish out/ep003_x            # uses out/ep003_x/ep003_x_master.mp4

Why: the chat can only deliver files up to 30 MB, and GitHub Releases cannot be created from Claude
sessions. The `videos` branch is an orphan branch that only holds videos (main/clones stay small, because
sessions clone main with --depth 1). GitHub's per-file limit is 100 MB, so a master above 95 MB is
re-encoded (2-pass, still full 1080p) to fit. Only the new file is uploaded (partial clone, no old blobs).
The owner opens the printed link (logged in to GitHub, repo is private) and clicks "Download raw file".

STORAGE (owner's standing wish): after every publish the branch is checked. If it holds more than KEEP_MB, the OLDEST
episode videos are deleted automatically (never the newest ones) by re-creating `videos` as ONE fresh commit without them
and force-pushing it (deleting in a new commit would not free any space). `main` is never touched.
Only `python -m engine.publish --storage` = just print the storage report.
"""
import json, os, re, subprocess, sys, tempfile

REPO = 'https://github.com/yasir-ali369/jungle-cartoon-engine'
LIMIT_MB = 95.0
KEEP_MB = 870.0          # videos branch + ~80 MB `music` branch stay under ~1 GB (GitHub's recommended repo size)
API = 'repos/yasir-ali369/jungle-cartoon-engine/git/trees/videos?recursive=1'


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
    prune(work, keep_ep=ep)
    print('DOWNLOAD LINK:', link)
    return link


def branch_files():
    """[(path, bytes)] of the videos branch, via the GitHub API (no download of the videos)"""
    out = subprocess.check_output(['gh', 'api', API, '--jq', '[.tree[] | select(.type=="blob") | [.path, .size]]'])
    return [(p, int(n)) for p, n in json.loads(out.decode())]


def storage_report():
    files = branch_files()
    tot = sum(n for _, n in files) / 1048576
    print('STORAGE: %.0f MB used on the videos branch (%d videos, limit ~1 GB)' % (tot, sum(1 for p, _ in files if p.endswith('.mp4'))))
    return files, tot


def prune(work, keep_ep=None):
    """delete the oldest episode folders until the branch is under KEEP_MB (one fresh orphan commit, force-push)"""
    try:
        files, tot = storage_report()
    except Exception as e:                    # no API access: never guess, just report
        print('storage check skipped:', e)
        return []
    if tot <= KEEP_MB:
        return []
    eps = sorted({p.split('/')[0] for p, _ in files if re.match(r'ep\d+/', p)}, key=lambda e: int(re.sub(r'\D', '', e)))
    size = {e: sum(n for p, n in files if p.startswith(e + '/')) / 1048576 for e in eps}
    drop = []
    for e in eps:
        if tot <= KEEP_MB or e == keep_ep or len(eps) - len(drop) <= 3:
            break
        drop.append(e)
        tot -= size[e]
    if not drop:
        return []
    for e in drop:
        sh('git', 'rm', '-r', '-q', '--cached', e, cwd=work)
    tree = subprocess.check_output(['git', 'write-tree'], cwd=work).decode().strip()
    msg = 'videos: removed the oldest episodes %s to stay under ~1 GB\n\nCo-Authored-By: Claude <noreply@anthropic.com>' % ', '.join(drop)
    commit = subprocess.check_output(['git', '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com',
                                      'commit-tree', tree, '-m', msg], cwd=work).decode().strip()
    sh('git', 'push', '-f', 'origin', commit + ':refs/heads/videos', cwd=work)
    print('DELETED OLD VIDEOS:', ', '.join(drop))
    storage_report()
    return drop


if __name__ == '__main__':
    if sys.argv[1] == '--storage':
        storage_report()
    else:
        main(sys.argv[1])
