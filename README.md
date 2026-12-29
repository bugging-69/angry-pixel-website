# Angry Pixel Studio website

Static site for angrypixelstudio.com, hosted at STRATO (Hosting Basic).

- `build.py`: all texts, the contact address and the business details. `python3 build.py` makes `dist/`.
- `static/`: pictures, fonts, styles, script and `.htaccess` (security headers, clean links, 404).
- `deploy/upload.py`: uploads `dist/` to the folder `website` at STRATO. It never deletes files it did not upload.
- `deploy/check.py`: checks HTTPS, certificate, headers, and that every file online is the one we uploaded.

Every push to `main` publishes the site. The weekly check runs on Monday, and GitHub reports a failure.

## Connecting STRATO, once

1. Put the SFTP server name and user name in `deploy/server.json`, and the password in the repository secret `STRATO_PASSWORD`. Use an SFTP-only user made for this. Never put the password in a file.
2. Run the workflow "Show server key" and put its lines in `deploy/known_hosts`.
3. Push, or run "Publish website".
4. Once the domain works over HTTPS, add an empty file `deploy/live` to switch on the live checks.

After the KVK registration, fill in `BUSINESS` in `build.py`.
