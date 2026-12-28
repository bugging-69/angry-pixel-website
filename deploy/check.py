"""Check the live website: HTTPS, certificate, security headers, pages and unexpected changes.

Usage: python3 deploy/check.py [https://angrypixelstudio.com]
"""
import datetime, http.client, socket, ssl, sys
from pathlib import Path
from urllib.parse import urlsplit

DIST = Path(__file__).resolve().parent.parent / 'dist'
SITE = urlsplit(sys.argv[1] if len(sys.argv) > 1 else 'https://angrypixelstudio.com')
HEADERS = ['strict-transport-security', 'content-security-policy', 'x-content-type-options',
           'x-frame-options', 'referrer-policy', 'permissions-policy']
problems = []


def get(path, scheme=SITE.scheme):
    cls = http.client.HTTPSConnection if scheme == 'https' else http.client.HTTPConnection
    c = cls(SITE.hostname, SITE.port if scheme == SITE.scheme else None, timeout=20)
    c.request('GET', path, headers={'User-Agent': 'site-check'})
    r = c.getresponse()
    body = r.read()
    c.close()
    return r.status, {k.lower(): v for k, v in r.getheaders()}, body


def check(ok, text):
    print('ok   ' if ok else 'FAIL ', text)
    if not ok:
        problems.append(text)


def main():
    if SITE.scheme == 'https':
        with socket.create_connection((SITE.hostname, SITE.port or 443), 20) as s:
            with ssl.create_default_context().wrap_socket(s, server_hostname=SITE.hostname) as tls:
                end = ssl.cert_time_to_seconds(tls.getpeercert()['notAfter'])
        days = int((end - datetime.datetime.now().timestamp()) // 86400)
        check(days >= 14, f'certificate is valid for {days} more days')
        status, h, _ = get('/', 'http')
        check(status in (301, 302, 307, 308) and h.get('location', '').startswith('https://'), 'http goes to https')
    status, h, _ = get('/')
    check(status == 200, 'home page loads')
    for name in HEADERS:
        check(name in h, f'security header {name}')
    for f in sorted(p for p in DIST.rglob('*') if p.is_file() and not p.name.startswith('.')):
        name = f.relative_to(DIST).as_posix()
        status, _, body = get('/' + name)
        check(status == 200 and body == f.read_bytes(), f'/{name} is the file we uploaded')
    for page in ('press', 'privacy', 'star-eater'):
        check(get('/' + page)[0] == 200, f'/{page} works without .html')
    check(get('/this-page-does-not-exist')[0] == 404, 'unknown page gives 404')
    for hidden in ('/.htaccess', '/.upload-manifest.json'):
        check(get(hidden)[0] in (403, 404), f'{hidden} is hidden')
    check(get('/img/')[0] in (403, 404), 'folder contents are hidden')


try:
    main()
except (OSError, http.client.HTTPException) as e:
    check(False, f'site could not be checked: {e}')
print(f'\n{len(problems)} problem(s) found.' if problems else '\nEverything is fine.')
sys.exit(bool(problems))
