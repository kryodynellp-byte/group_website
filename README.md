# Kryodyne Group website

Static website for **Kryodyne Group** (kryodyne.com), which brings together:

- **Kryodyne Aerospace & Engineering Private Limited**: precision engineering
- **Kryodyne LLP**: drone systems and electronics manufacturing (EMS)

The site is presented as one group, organised by capability rather than by company. The two companies and their stories appear on the About page.

## Pages

| URL | Source |
|---|---|
| `/` | `src/pages/index.html` |
| `/capabilities/` | `src/pages/capabilities.html` |
| `/capabilities/precision-engineering/` | `src/pages/precision-engineering.html` |
| `/capabilities/drone-systems/` | `src/pages/drone-systems.html` |
| `/capabilities/electronics-manufacturing/` | `src/pages/electronics-manufacturing.html` |
| `/industries/` | `src/pages/industries.html` |
| `/quality/` | `src/pages/quality.html` |
| `/about/` | `src/pages/about.html` |
| `/contact/` | `src/pages/contact.html` (posts to the existing `/api/contact` backend) |
| `/services/` | redirect stub for the old drone site's URL |

## Editing and building

- Shared header and footer: `src/layout.html`
- Styles: `static/assets/site.css` (brand colours are at the top as CSS variables)
- Images and logos: `static/media/`

Build (Python 3, no packages needed):

```bash
python3 build.py
```

This writes the finished site to `public/`. Preview it locally:

```bash
python3 -m http.server 8000 -d public
```

The site uses no JavaScript, so it works under the server's strict security policy.

## Deploying

See [DEPLOY.md](DEPLOY.md): two commands on the server, with instant rollback.

## Content still to confirm

- Replace the recreated **Kryodyne Aerospace & Engineering logo** on the About page with the original artwork file.
- Add Kryodyne Aerospace & Engineering's incorporation year, founders, facility details and machine list (see the `TODO(content)` comment in `src/pages/about.html`).
- Check every capability claim (processes, materials, testing, finishing) against what the companies actually offer today. Remove anything not yet available.
- Add any certifications held (for example ISO 9001 or AS9100D) to the Quality page. None are claimed yet.
- Replace the illustrations with real photos of the shop floor, machines, PCB line and drones when available.
- Confirm the address, phone and email are right for both companies.
