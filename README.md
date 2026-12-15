# Daily Kids Coloring Book

A GitHub Actions project that generates a dated children's coloring-book interior, a full-wrap cover PDF, a front-cover preview, and listing metadata.

## Current generator
- Creates a US Letter (8.5 × 11 inch) interior at 300 DPI.
- Produces 24 activity pages with blank reverse pages.
- Uses artwork from `assets/<theme_slug>/` when supplied.
- Creates programmatic theme-specific fallback line art when artwork is not supplied. Review every generated page; fallback artwork is not equivalent to hand-illustrated commercial artwork.
- Exports a full-wrap cover PDF, front-cover PNG preview, and JSON metadata.
- Includes title, description, keyword ideas, and suggested categories in metadata.
- Runs daily and can also be started manually.

## Run locally
Python 3.11 or newer is recommended.

```bash
python -m pip install -r requirements.txt
python scripts/generate_book.py
```

Generated files are saved in `output/`.

## Run on GitHub
Open **Actions → Daily Kids Coloring Book → Run workflow**. Download the generated PDF, cover files, and JSON from the completed run's **Artifacts** section.

## Add artwork
Place original or properly licensed PNG, JPG, JPEG, or WebP illustrations in a folder matching the selected theme slug, such as `assets/space_adventures/` or `assets/ocean_friends/`.

Artwork should be high-resolution black line art on a pure white background, with bold closed contours, no gray shading, no text, and generous print-safe margins. Avoid reusing the same image across many pages if the listing promises unique designs.

## Commercial publishing
- `KDP_PRODUCT_LISTING.md` contains a listing draft for the Dino World edition.
- `KDP_PUBLISHING_CHECKLIST.md` contains the required quality, rights, cover, and upload checks.
- The generator does not submit or publish books to Amazon KDP.
- The generated full-wrap cover is a starting point. Verify its exact dimensions, spine, bleed, safe zones, barcode reserve, and template against KDP's current cover calculator/template for the final page count and paper type before upload.

## Important
Generated outputs require human quality assurance. This repository does not guarantee KDP approval, sales, ranking, or income.
