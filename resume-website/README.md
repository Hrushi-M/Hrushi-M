# Hrushikesh M: personal resume website

A one-page resume site for Hrushikesh M, BCA student in Mysuru working on web development and AI.
It is plain HTML, CSS and a few lines of JavaScript, with no frameworks, build step, external fonts or tracking.

## Features

- Single responsive page covering about, projects, skills, education, achievements and certifications
- Light and dark theme switch (knob right shows a sun for light mode, left shows a moon for dark mode). It starts with the visitor's system setting and remembers their choice
- Logo-only links to Email, LinkedIn and GitHub, plus a resume PDF download
- Theme-matched scrollbar, keyboard focus styles, reduced-motion support and print styles
- SEO and sharing: meta description, Open Graph and Twitter card image, JSON-LD `Person` data
- Security headers for Cloudflare Pages via `_headers`

## Files

| File | Purpose |
| --- | --- |
| `index.html` | The page, with all CSS inline |
| `theme.js` | Light and dark theme switch |
| `photo.jpg` | Profile photo (320 x 320) |
| `og-image.png` | Link preview image (1200 x 630) |
| `favicon.svg` | Browser tab icon |
| `Hrushikesh_M_Resume.pdf` | Downloadable resume |
| `404.html` | Not found page |
| `_headers` | Cloudflare Pages security and cache headers |
| `robots.txt` | Lets search engines index the site |

## Run locally

Open `index.html` in a browser, or serve the folder:

```bash
python3 -m http.server 8000
# then visit http://localhost:8000
```

## Deploy to Cloudflare Pages

**Direct upload:** Cloudflare dashboard, then Workers & Pages, then Create, then Pages, then Upload assets. Upload this folder.

**From GitHub:** push this folder to a repository, then in Pages choose Connect to Git. Leave the build command empty and set the output directory to `/`.

**With Wrangler:**

```bash
npx wrangler pages deploy . --project-name=hrushikesh
```

After the first deploy, replace `https://example.pages.dev/` in `index.html` (the canonical, `og:url` and `og:image` tags) with the real address so link previews work.

## Updating content

- Text lives in `index.html`. Each section is a `<section>` with a heading such as Projects or Skills.
- To add a project, copy one `<article class="card">` block inside `.projects`.
- To change the photo, replace `photo.jpg` with a square image of the same name.
- Colours are CSS variables at the top of the `<style>` block (`--accent` is the teal).

## License

Content and photo © 2026 Hrushikesh M. All rights reserved.
