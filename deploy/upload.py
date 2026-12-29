"""Upload dist/ to STRATO over SFTP.

Only talks to the server whose key is in deploy/known_hosts. Pages are swapped in
one by one, and only files that an earlier upload placed there are ever deleted.
"""
import json, os, posixpath, sys
from pathlib import Path

import paramiko

ROOT = Path(__file__).resolve().parent
DIST = ROOT.parent / 'dist'
MANIFEST = '.upload-manifest.json'
ALIAS = 'strato'  # name used in known_hosts


def connect():
    server = json.loads((ROOT / 'server.json').read_text())
    host, user, password = server['host'], server['user'], os.environ['STRATO_PASSWORD']
    if not (host and user):
        sys.exit('Fill in deploy/server.json first.')
    keys = ROOT / 'known_hosts'
    known = keys.exists() and paramiko.HostKeys(str(keys)).lookup(ALIAS)
    if not known:
        sys.exit('deploy/known_hosts has no key for the server. Run the "Show server key" workflow first.')
    t = paramiko.Transport((host, server.get('port', 22)))
    t.get_security_options().key_types = [k for k in t.get_security_options().key_types
                                          if any(k == n or (n == 'ssh-rsa' and k.startswith('rsa-')) for n in known.keys())]
    t.start_client(timeout=30)
    key = t.get_remote_server_key()
    if known.get(key.get_name()) != key:
        t.close()
        sys.exit('The server key does not match deploy/known_hosts. Nothing was sent.')
    t.auth_password(user, password)
    return t


def main():
    files = sorted(p.relative_to(DIST).as_posix() for p in DIST.rglob('*') if p.is_file())
    if 'index.html' not in files or '.htaccess' not in files:
        sys.exit('dist/ is incomplete. Run python3 build.py first.')
    # pictures and styles first, pages last, so a page never points at a missing file
    files.sort(key=lambda f: (f.endswith('.html'), f))
    t = connect()
    sftp = paramiko.SFTPClient.from_transport(t)
    try:
        # everything lives in one folder, and the domain points to that folder
        target = os.environ.get('STRATO_DIR') or 'website'
        try:
            sftp.stat(target)
        except FileNotFoundError:
            sftp.mkdir(target, 0o755)
        sftp.chdir(target)
        try:
            with sftp.open(MANIFEST) as f:
                old = set(json.loads(f.read()))
        except FileNotFoundError:
            old = set()
            foreign = [n for n in sftp.listdir('.') if n not in ('.', '..')]
            if foreign and os.environ.get('ALLOW_NON_EMPTY') != 'yes':
                sys.exit(f'First upload, but the folder already has {len(foreign)} items. '
                         'Check which folder this is before you continue. Nothing was sent.')
        made = set()
        # written before the upload, so an interrupted first run can be repeated
        with sftp.open(MANIFEST, 'w') as f:
            f.write(json.dumps(sorted(old | set(files))))
        for name in files:
            folder = posixpath.dirname(name)
            parts = folder.split('/') if folder else []
            for i in range(len(parts)):
                d = '/'.join(parts[:i + 1])
                if d not in made:
                    try:
                        sftp.stat(d)
                    except FileNotFoundError:
                        sftp.mkdir(d, 0o755)
                    made.add(d)
            tmp = name + '.new'
            sftp.put(str(DIST / name), tmp)
            sftp.chmod(tmp, 0o644)
            sftp.posix_rename(tmp, name)
        gone = sorted(old - set(files))
        for name in gone:
            try:
                sftp.remove(name)
            except FileNotFoundError:
                pass
        with sftp.open(MANIFEST, 'w') as f:
            f.write(json.dumps(files))
        print(f'Uploaded {len(files)} files, removed {len(gone)} old ones.')
    finally:
        t.close()


if __name__ == '__main__':
    main()
