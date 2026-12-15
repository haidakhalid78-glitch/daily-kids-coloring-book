import datetime
import json
import os
import random
import re
from PIL import Image, ImageDraw, ImageFont

# Formato KDP standard: 8.5 x 11 pollici a 300 DPI
PAGE_WIDTH = 2550
PAGE_HEIGHT = 3300
NUM_PAGES = 24
ASSETS_DIR = "assets"
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")

THEMES = [
    ("Space Adventures", "Cute rockets, planets, and friendly stars for young explorers"),
    ("Ocean Friends", "Smiling whales, turtles, octopuses, and coral reefs to color"),
    ("Dino World", "Friendly dinosaurs, volcanoes, and tropical leaves for kids"),
    ("Magical Forest", "Mushrooms, owls, foxes, and woodland trails to color"),
    ("Vehicles & Wheels", "Trains, trucks, boats, and airplanes with bold outlines"),
    ("Sweet Treats", "Cupcakes, ice creams, fruits, and happy snacks to color"),
    ("Jungle Safari", "Lions, elephants, giraffes, and palm trees for little artists"),
]


def slugify_theme(theme_title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", theme_title.lower()).strip("_")
    return slug


def get_daily_concept(target_date: datetime.date):
    seed_int = int(target_date.strftime("%Y%m%d"))
    rng = random.Random(seed_int)

    theme_title, theme_desc = THEMES[seed_int % len(THEMES)]
    theme_slug = slugify_theme(theme_title)
    book_title = f"{theme_title} Coloring Book For Kids"
    subtitle = f"Fun and Easy Coloring Pages for Boys and Girls Ages 4-8 | {theme_desc}"
    description = (
        f"Spark your child's creativity with {book_title}, created for {target_date.isoformat()}. "
        f"Inside you will find {NUM_PAGES} single-sided coloring pages designed with bold, "
        f"easy-to-color outlines on crisp white pages. Single-sided printing helps prevent "
        f"bleed-through when kids use markers, crayons, or colored pencils."
    )
    keywords = [
        f"{theme_title.lower()} coloring book",
        "kids coloring book ages 4-8",
        "bold and easy coloring book",
        "single sided coloring book",
        "children activity book",
        "gift for kids coloring",
        "cute animals and shapes",
    ]

    prompts = []
    for i in range(1, NUM_PAGES + 1):
        scene_type = rng.choice([
            "centered character scene",
            "simple pattern and shapes",
            "framed badge illustration",
            "playful landscape scene",
        ])
        prompts.append(
            f"Page {i}: Black and white coloring book page for kids, theme '{theme_title}', "
            f"{scene_type}, thick clean black outlines, pure white background, no shading, no gray."
        )

    return {
        "date": target_date.isoformat(),
        "seed": seed_int,
        "theme": theme_title,
        "theme_slug": theme_slug,
        "title": book_title,
        "subtitle": subtitle,
        "description": description,
        "keywords": keywords,
        "prompts": prompts,
    }


def collect_images_from_dir(target_dir: str, rng: random.Random):
    if not os.path.isdir(target_dir):
        return []

    files = []
    for root, _, filenames in os.walk(target_dir):
        for name in sorted(filenames):
            if name.lower().endswith(IMAGE_EXTENSIONS):
                files.append(os.path.join(root, name))

    rng.shuffle(files)
    return files


def collect_theme_images(assets_dir: str, theme_slug: str, rng: random.Random):
    theme_dir = os.path.join(assets_dir, theme_slug)
    theme_files = collect_images_from_dir(theme_dir, rng)
    if theme_files:
        return theme_files, f"{assets_dir}/{theme_slug}"

    all_files = collect_images_from_dir(assets_dir, rng)
    if all_files:
        return all_files, assets_dir

    return [], "none"


def prepare_asset_page(image_path: str) -> Image.Image:
    page = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")
    art = Image.open(image_path)

    if art.mode in ("RGBA", "LA") or ("transparency" in art.info):
        rgba = art.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, "white")
        art = Image.alpha_composite(bg, rgba).convert("RGB")
    else:
        art = art.convert("RGB")

    margin = 220
    max_w = PAGE_WIDTH - (margin * 2)
    max_h = PAGE_HEIGHT - (margin * 2)

    scale = min(max_w / art.width, max_h / art.height)
    new_w = max(1, int(art.width * scale))
    new_h = max(1, int(art.height * scale))

    resized = art.resize((new_w, new_h), Image.Resampling.LANCZOS)
    offset_x = (PAGE_WIDTH - new_w) // 2
    offset_y = (PAGE_HEIGHT - new_h) // 2

    page.paste(resized, (offset_x, offset_y))
    return page


def draw_title_page(title: str, subtitle: str) -> Image.Image:
    page = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")
    draw = ImageDraw.Draw(page)

    margin = 240
    draw.rectangle(
        [margin, margin, PAGE_WIDTH - margin, PAGE_HEIGHT - margin],
        outline="black",
        width=16,
    )
    draw.rectangle(
        [margin + 40, margin + 40, PAGE_WIDTH - margin - 40, PAGE_HEIGHT - margin - 40],
        outline="black",
        width=6,
    )

    # Cerca un font TTF di sistema su Linux/GitHub Actions, altrimenti usa il default
    font_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    title_font = None
    sub_font = None
    for path in font_candidates:
        if os.path.isfile(path):
            title_font = ImageFont.truetype(path, 76)
            sub_font = ImageFont.truetype(path, 40)
            break

    if title_font is None:
        title_font = ImageFont.load_default()
        sub_font = ImageFont.load_default()

    # Spezza il titolo su più righe per centrarlo dentro la cornice
    words = title.split()
    lines = []
    current = ""
    max_text_w = PAGE_WIDTH - (margin * 2) - 220
    for w in words:
        candidate = f"{current} {w}".strip()
        bbox = draw.textbbox((0, 0), candidate, font=title_font)
        if (bbox[2] - bbox[0]) <= max_text_w:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = w
    if current:
        lines.append(current)

    y_cursor = PAGE_HEIGHT // 2 - 220
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=title_font)
        w_line = bbox[2] - bbox[0]
        h_line = bbox[3] - bbox[1]
        draw.text(((PAGE_WIDTH - w_line) // 2, y_cursor), line, fill="black", font=title_font)
        y_cursor += h_line + 28

    # Sottotitolo centrato sotto il titolo
    sub_words = subtitle.split()
    sub_lines = []
    sub_curr = ""
    for w in sub_words:
        candidate = f"{sub_curr} {w}".strip()
        bbox = draw.textbbox((0, 0), candidate, font=sub_font)
        if (bbox[2] - bbox[0]) <= max_text_w:
            sub_curr = candidate
        else:
            if sub_curr:
                sub_lines.append(sub_curr)
            sub_curr = w
    if sub_curr:
        sub_lines.append(sub_curr)

    y_sub = y_cursor + 60
    for line in sub_lines:
        bbox = draw.textbbox((0, 0), line, font=sub_font)
        w_line = bbox[2] - bbox[0]
        h_line = bbox[3] - bbox[1]
        draw.text(((PAGE_WIDTH - w_line) // 2, y_sub), line, fill="black", font=sub_font)
        y_sub += h_line + 16

    return page


def draw_fallback_page(page_number: int, label_text: str, rng: random.Random) -> Image.Image:
    img = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")
    draw = ImageDraw.Draw(img)

    margin = 220
    left, top = margin, margin
    right, bottom = PAGE_WIDTH - margin, PAGE_HEIGHT - margin

    draw.rectangle([left, top, right, bottom], outline="black", width=14)
    draw.rectangle([left + 36, top + 36, right - 36, bottom - 36], outline="black", width=6)

    cx, cy = PAGE_WIDTH // 2, PAGE_HEIGHT // 2
    shape_choice = (page_number + rng.randint(0, 3)) % 4

    if shape_choice == 0:
        for r, w in [(650, 14), (450, 12), (250, 12), (90, 10)]:
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline="black", width=w)
    elif shape_choice == 1:
        pts = [(cx, cy - 620), (cx + 620, cy), (cx, cy + 620), (cx - 620, cy)]
        draw.polygon(pts, outline="black", width=14)
        draw.ellipse([cx - 280, cy - 280, cx + 280, cy + 280], outline="black", width=12)
    elif shape_choice == 2:
        cols, rows = 2, 3
        cell_w = (right - left - 160) // cols
        cell_h = (bottom - top - 240) // rows
        start_x = left + 80
        start_y = top + 120
        for r in range(rows):
            for c in range(cols):
                x0 = start_x + c * cell_w + 20
                y0 = start_y + r * cell_h + 20
                x1 = start_x + (c + 1) * cell_w - 20
                y1 = start_y + (r + 1) * cell_h - 20
                draw.rectangle([x0, y0, x1, y1], outline="black", width=10)
    else:
        r_main = 680
        draw.ellipse([cx - r_main, cy - r_main, cx + r_main, cy + r_main], outline="black", width=14)
        draw.line([(cx - r_main, cy), (cx + r_main, cy)], fill="black", width=10)
        draw.line([(cx, cy - r_main), (cx, cy + r_main)], fill="black", width=10)

    font = ImageFont.load_default()
    draw.text((left + 60, bottom - 90), f"{label_text} - Page {page_number}", fill="black", font=font)
    return img


def main():
    os.makedirs("output", exist_ok=True)
    today = datetime.datetime.now(datetime.timezone.utc).date()
    concept = get_daily_concept(today)
    rng = random.Random(concept["seed"])

    available_images, source_folder = collect_theme_images(
        ASSETS_DIR, concept["theme_slug"], rng
    )
    selected_sources = []

    pages = []
    blank_page = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")

    # Pagina di titolo iniziale + retro bianco
    pages.append(draw_title_page(concept["title"], concept["subtitle"]))
    pages.append(blank_page.copy())

    for page_num in range(1, NUM_PAGES + 1):
        if available_images:
            chosen_path = available_images[(page_num - 1) % len(available_images)]
            art_page = prepare_asset_page(chosen_path)
            selected_sources.append(chosen_path)
        else:
            art_page = draw_fallback_page(page_num, concept["date"], rng)
            selected_sources.append("fallback_geometric")

        pages.append(art_page)
        pages.append(blank_page.copy())

    concept["selected_pages"] = selected_sources
    concept["assets_found"] = len(available_images)
    concept["assets_source_folder"] = source_folder

    pdf_path = os.path.join("output", f"coloring_book_{today.isoformat()}.pdf")
    meta_path = os.path.join("output", f"metadata_{today.isoformat()}.json")

    pages[0].save(
        pdf_path,
        "PDF",
        resolution=300.0,
        save_all=True,
        append_images=pages[1:],
    )

    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(concept, f, indent=2, ensure_ascii=False)

    print(
        f"Generato: {pdf_path} | Tema: {concept['theme']} | "
        f"Cartella immagini: {source_folder} ({len(available_images)} file)"
    )


if __name__ == "__main__":
    main()
