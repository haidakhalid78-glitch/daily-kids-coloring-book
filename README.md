# Daily Kids Coloring Book

A GitHub Actions project that generates a dated children's coloring-book PDF and matching metadata.

## What it does
- Creates a US Letter PDF at 300 DPI.
- Produces a title page and 24 activity pages, with blank reverse pages.
- Uses images from `assets/<theme_slug>/` when supplied.
- Creates geometric fallback activity pages when no matching artwork exists.
- Exports listing metadata and 24 illustration prompts as JSON.
- Runs daily and can also be started manually.

## Run locally
Python 3.11 or newer is recommended.

```bash
python -m pip install -r requirements.txt
python scripts/generate_book.py
```

Generated files are saved in `output/`.

## Run on GitHub
Open **Actions → Daily Kids Coloring Book → Run workflow**. The scheduled workflow runs daily at 07:17 UTC. Download the PDF and JSON from the completed run's **Artifacts** section.

## Add artwork
Place original or properly licensed PNG, JPG, JPEG, or WebP illustrations in a folder matching the selected theme slug, such as `assets/space_adventures/` or `assets/ocean_friends/`.

The generator uses images for the day's selected theme. If none exist, it creates geometric fallback activity pages; these are placeholders, not finished character illustrations.

## Publishing checks
This project does not create a separate cover, verify image licensing, or submit/publish a book. Review every PDF for print quality, age suitability, originality, page count, and marketplace requirements before selling it.
