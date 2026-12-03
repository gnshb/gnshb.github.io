# gnshb.github.io

My personal website. Pages are Markdown files, [Hugo](https://gohugo.io) turns them into a static site, and GitHub Pages publishes it whenever `main` changes.

## Everyday use

1. **Install Hugo** (once), version 0.166 or newer:
   - macOS: `brew install hugo`
   - Windows: `winget install Hugo.Hugo.Extended`
   - Anywhere with Python: `pip install hugo`
2. **Preview**: run `hugo server` and open <http://localhost:1313>. The page reloads every time you save.
3. **Publish**: run `./publish.sh "What changed"`. It checks that the site builds, strips hidden metadata (location, camera, dates) from every image, then commits and pushes. Always publish with this script rather than a plain `git push`, so no image goes out with metadata; `./strip-metadata.sh` does the stripping on its own. On `main`, GitHub rebuilds the live site within a couple of minutes.

You can also edit files directly on github.com; pushing to `main` from anywhere publishes the site.

## Where things live

| To change…                      | Edit                                   |
| ------------------------------- | -------------------------------------- |
| Name, tagline, links, menu      | `hugo.yaml`                            |
| Home page (the "about" text)    | `content/_index.md`                    |
| Research                        | `content/research/`, one file per entry |
| Projects                        | `content/projects/`, one file per entry |
| Photos                          | `content/photos/`, one folder per place |
| Colours, fonts, spacing         | the top of `assets/css/main.css`       |
| Photo, CV, PDFs, images         | add files to `static/`                 |

Files in `static/` are served from the root of the site, so `static/cv.pdf` becomes `/cv.pdf`. To show a photo in the sidebar, add it (e.g. `static/images/me.jpg`) and set `photo: /images/me.jpg` in `hugo.yaml`.

You shouldn't need to open `layouts/` (the HTML templates) for everyday changes.

## Writing

Each page is a Markdown file with a short header, called front matter, between two `---` lines.

### Research and project entries

Every entry is its own file. Copy an existing one, or run `hugo new content research/my-paper.md` to start from a template:

```yaml
---
title: Title of the paper
date: 2026-05-01            # entries are sorted newest first; the year is shown
period: 2025 – now          # optional: shown instead of the date
authors: Ganesh Balaji, A. Coauthor   # optional; your name is bolded automatically
venue: arXiv preprint       # optional
role: master's thesis      # optional: shown in italics under the date
summary: One or two sentences about it.
tags: [python, geometry]    # optional
featured: true              # optional: also show it on the home page
links:                      # optional, any labels you like (shown alphabetically)
  pdf: /papers/paper.pdf
  repo: https://github.com/gnshb/example
---

Optional write-up. If you write anything here, the entry gets a page of its own
and its title becomes a link.
```

- To put an entry first regardless of date, give it `weight: 1` (then `weight: 2`, and so on).
- To hide an entry without deleting it, add `draft: true`.
- The home page is just its text by default. To preview sections under it, list them in `homeSections` in `hugo.yaml`; each shows its `featured` entries, or its three newest if none are featured.

### Dates in the margin

The News, Education and Experience lists use Markdown definition lists: the date on one line, then the text on the next line after `: `. The date goes in the margin.

```markdown
Sep 2026
: Started a research project on …
```

### Math

Write LaTeX between `$...$` (inline) or `$$...$$` (display). Math is rendered when the site is built, so pages load no JavaScript for it. For a literal dollar sign, write `\$`. If some LaTeX doesn't parse, it shows up in red on the page; hover over it to see the error.

### Code

Fenced code blocks with a language name get syntax colouring:

````markdown
```python
print("hello")
```
````

## Photos

The photos page shows one pile of photos per place. Each place is a folder in `content/photos/` holding the pictures and an `index.md`:

```yaml
---
title: name of the place
when: march 2025            # optional, shown under the name
group: personal             # or `astronomy`: its own section further down
weight: 1                   # personal places: order, smallest first
date: 2025-04-19            # astronomy trips: sorted by this, newest first
---

what you remember when you think of this place.
```

- Name each picture with a number and a short description, e.g. `02-berlin_wall.jpg`. The number sets the order; the description ("berlin wall") is shown when you hover over the photo and is read out by screen readers.
- The first three pictures make the pile. To put a different one on top, name it `0.jpg`. The pile takes the shape of its top photo. Clicking it opens a pop-up with all of them, laid out like prints on a table.
- Personal places are ordered by `weight`; astronomy trips by `date`, newest first. The sections and their headings are listed under `groups` in `content/photos/_index.md`.
- Only resized copies are published, never your original files, and `publish.sh` strips metadata from the originals before they are committed.

## The tree, and night and day

The tree on the right of every page (wide screens only) is a set of drawings in `static/images/tree/`, each in a `night/` and a `day/` version: the canopy, a section of trunk for each resident, bare bark, and the roots. A page shows as many whole sections as fit its length, top to bottom in filename order. They are generated by `python3 tools/draw-tree.py`; edit that script to change what lives on the tree.

The sky above the tree is the theme switch. The site opens at night; clicking the sky sets the moon, brings up the sun and changes the colours to day, and the choice is remembered in the visitor's browser. The colours for both are at the top of `assets/css/main.css`.

## Adding a page

Create a Markdown file such as `content/teaching.md` with a `title`, then add it to the menu in `hugo.yaml`:

```yaml
- { name: teaching, pageRef: /teaching, weight: 5 }
```

## Adding a blog

1. Create `content/blog/_index.md`:

   ```yaml
   ---
   title: Blog
   linkTitle: posts          # the home page link then reads "all posts →"
   dateFormat: Jan 2006      # show month and year next to each post
   ---

   An optional line of introduction.
   ```

2. Add posts as `content/blog/my-first-post.md`, each with a `title`, a `date`, and optionally a `summary`.
3. In `hugo.yaml`, uncomment the `blog` line in the menu, and add `blog` to `homeSections` if you want recent posts on the home page.

The list page, post pages, and an RSS feed at `/blog/index.xml` are generated automatically. Any other folder in `content/` (notes, talks, teaching) works the same way.

## Publishing

`.github/workflows/deploy.yml` builds the site with Hugo on every push to `main` and deploys it to GitHub Pages. Pull requests are built but not deployed, so errors show up before anything goes live.

GitHub Pages must be set to deploy from Actions: in the repository's **Settings → Pages**, under **Build and deployment**, set **Source** to **GitHub Actions**.

## How it's built

- `layouts/`: the HTML templates. `baseof.html` is the frame around every page; `home.html`, `section.html` (lists) and `page.html` (single pages) fill it in; `_partials/` holds the pieces (sidebar, menu, entries, the tree).
- `assets/css/main.css`: all the styles, with colour, type and layout settings at the top. `katex.css` is vendored and doesn't need editing.
- `static/fonts/`: KaTeX's math fonts. Text uses the fonts already on the reader's device.
- `archetypes/default.md`: the template used by `hugo new content`.
