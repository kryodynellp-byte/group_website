# Deploying the Kryodyne Group site

## How kryodyne.com is hosted (checked on the server, 1 Dec 2026)

- **Server:** Hostinger VPS `srv1967137` (187.127.131.191), Ubuntu 24.04 with Docker. Other sites run on it too (Projekt Agros, Taskhub, Appzolute, Dwar, Paikabot), so change only Kryodyne files.
- **Web server:** one Caddy container, `paikabot-caddy-1`, serves every site. Its main config `/opt/paikabot/Caddyfile` imports one file per site from `/opt/sites/*.caddy`.
- **Kryodyne config:** `/opt/sites/kryodyne.caddy`. It serves files from `/opt/sites/www/kryodyne.com` (`/srv/sites/www/kryodyne.com` inside the container), redirects `www` to the apex domain, and sends `/api/contact` to the `sites-cms` container.
- **Releases:** `/opt/sites/www/kryodyne.com` is a **symlink** to a release folder in `/opt/sites/www/.releases/kryodyne.com/`. Going live means adding a new release folder and moving the symlink. **No Caddy change or reload is needed.**
- **Old site:** published by the Sites CMS (`/opt/cms`, container `sites-cms`), which also handles the contact form.

The new site is built to fit this config as it stands:
- no JavaScript, to match the same security policy;
- only jpg, png and webp images under `/media/`, because the server blocks anything else there; SVGs live in `/assets/img/`;
- a `404.html` page;
- `/services/` forwards to the new Drone systems page.

## Go live

Run in the Hostinger web terminal as root:

```bash
REL=/opt/sites/www/.releases/kryodyne.com/group-$(date -u +%Y-%m-%dT%H-%M-%SZ) && mkdir -p "$REL" && curl -fsSL https://codeload.github.com/kryodynellp-byte/group_website/tar.gz/refs/heads/claude/zealous-sagan-yctxrl | tar xz -C "$REL" --strip-components=2 --wildcards '*/public/*' && chown -R 1001:65533 "$REL" && ls "$REL"
```

The listing should show `index.html`, `about`, `capabilities`, `contact`, `assets` and `media`. Then switch over:

```bash
ln -sfn ".releases/kryodyne.com/$(basename "$REL")" /opt/sites/www/kryodyne.com && ls -la /opt/sites/www/
```

Open https://kryodyne.com and refresh the page, holding Ctrl while you click refresh.

## Check

1. Click through every page, and check that https://www.kryodyne.com redirects.
2. **Send a test message from the contact form.** The new form adds an "Area of interest" field. If the message fails, or arrives without that field, check what the CMS accepts:

```bash
grep -rn "company_website" /opt/cms/src | head
```

## Roll back (instant)

```bash
ln -sfn .releases/kryodyne.com/2026-09-11T13-11-26-858Z /opt/sites/www/kryodyne.com
```

## Important: don't publish Kryodyne from the Sites CMS

The CMS publishes by creating a new release and moving the same symlink. If anyone presses publish for kryodyne.com in the CMS, it will replace this site with the old content. Until the CMS is retired or updated for Kryodyne, deploy updates to this site with the two "Go live" commands above.

## Updating the site later

1. Edit the files in `src/` and run `python3 build.py`.
2. Commit and push to GitHub.
3. Run the two "Go live" commands again. The old releases stay on the server for rollback.
