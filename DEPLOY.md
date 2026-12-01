# Deploying the Kryodyne Group site to the existing Hostinger VPS

## What we already know about the live server

Checked from the outside on 1 Dec 2026:

| Finding | Evidence | What it means |
|---|---|---|
| Web server is **Caddy** | `server: Caddy` response header | This is a VPS you control, not Hostinger shared hosting (that would show LiteSpeed/hPanel). Caddy also renews HTTPS certificates automatically. |
| `www.kryodyne.com` → `kryodyne.com` (301) | `location: https://kryodyne.com/` | The new site uses `https://kryodyne.com` as its canonical address too, so search rankings carry over. |
| Static HTML site | plain `.html`, `/assets/site.css`, `/media/*` | The new site is also plain static files, so it drops into the same place. |
| Contact form posts to **`/api/contact`** | `<form action="/api/contact">` | A small backend runs behind Caddy. **Keep it running.** The new form sends the same fields (`name`, `email`, `phone`, `message`, `page`, honeypot `company_website`) plus a new `interest` field. |
| Strict security headers, `script-src 'none'` | CSP header | The new site has no JavaScript, so the same policy keeps working. |

## Step 1 — Find the VPS in Hostinger

1. Log in at hpanel.hostinger.com, then go to **VPS** in the left menu. Open the server and note its **IP address** and **SSH details** (root user or the user you created).
2. Confirm the domain points at that VPS: **Domains → kryodyne.com → DNS / Nameservers**. The `A` records for `@` and `www` should show the VPS IP. You can also check from any computer:

```bash
dig +short kryodyne.com
```

```bash
dig +short www.kryodyne.com
```

If the IP shown is the VPS IP from step 1, this is the server to deploy to. If the domain is managed somewhere other than Hostinger (for example Cloudflare), the A records are there instead.

## Step 2 — Look at the current setup (read-only)

```bash
ssh root@VPS_IP
```

Then, on the server:

```bash
systemctl status caddy --no-pager
```

```bash
cat /etc/caddy/Caddyfile
```

```bash
ss -ltnp
```

Write down:
- the `root *` folder the current site is served from (the **old site**),
- the `reverse_proxy` address used for `/api/*` or `/api/contact` (the **form backend**), and the service running it (`ss -ltnp` shows the process on that port),
- any other domains or blocks in the Caddyfile. Leave those untouched.

## Step 3 — Back up

```bash
cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.bak-$(date +%F)
```

```bash
tar czf /root/kryodyne-old-site-$(date +%F).tgz -C OLD_SITE_ROOT .
```

Replace `OLD_SITE_ROOT` with the folder from step 2.

## Step 4 — Upload the new site

From a computer that has this repository and SSH access to the VPS:

```bash
deploy/deploy.sh root@VPS_IP
```

This builds the site, uploads it to `/var/www/kryodyne-group/releases/<timestamp>/` and points `/var/www/kryodyne-group/current` at it. The old site's folder is not touched.

No local Python? The ready-built site is already in `public/`. Upload that folder's contents with any SFTP client (FileZilla, WinSCP) to `/var/www/kryodyne-group/current/`.

## Step 5 — Point Caddy at the new site

Edit `/etc/caddy/Caddyfile`, using `deploy/Caddyfile.example` as the guide:

- change the site's `root` to `/var/www/kryodyne-group/current`,
- **keep** the existing `/api/...` `reverse_proxy` line exactly as it was,
- add the `redir /services/ ...` lines so old links go to the new Drone systems page,
- add the `handle_errors` block for the new 404 page.

Then validate and reload. A reload has no downtime, and Caddy refuses a broken config:

```bash
caddy validate --config /etc/caddy/Caddyfile && systemctl reload caddy
```

## Step 6 — Check

- Open https://kryodyne.com and https://www.kryodyne.com (it should redirect), and click through every page.
- Open https://kryodyne.com/services/. It should land on Drone systems.
- **Send a test message from the contact form** and confirm it arrives. If the backend rejects unknown fields, either remove the "Area of interest" `<select>` from `src/pages/contact.html` or update the backend to accept or forward `interest`.

## Rollback

```bash
cp /etc/caddy/Caddyfile.bak-YYYY-MM-DD /etc/caddy/Caddyfile && systemctl reload caddy
```

This serves the old site again immediately, because its folder was never changed.

## Hosting both companies on one domain

Both companies share one site at kryodyne.com. They appear together under **About** (`/about/#kryodyne-aerospace` and `/about/#kryodyne-llp`), and the capabilities are presented as one group offering. Nothing extra is needed on the server. If a company later needs its own address, for example `aerospace.kryodyne.com`, add a DNS `A` record for it and a matching block in the Caddyfile.
