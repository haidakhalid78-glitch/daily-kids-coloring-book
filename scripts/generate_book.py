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


def draw_fallback_page(page_number: int, label_text: str, rng: random.Random, theme: str) -> Image.Image:
    """Create original, theme-specific printable line art instead of generic geometry."""
    img = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")
    d = ImageDraw.Draw(img)
    m=220; L,T,R,B=m,m,PAGE_WIDTH-m,PAGE_HEIGHT-m
    d.rounded_rectangle([L,T,R,B],radius=55,outline="black",width=14)
    d.text((L+60,T+55),theme.upper()+"  •  COLORING FUN",fill="black",font=ImageFont.load_default())
    x,y=PAGE_WIDTH//2,PAGE_HEIGHT//2+40
    def e(box,w=20): d.ellipse(box,outline="black",width=w,fill="white")
    def ln(points,w=18): d.line(points,fill="black",width=w,joint="curve")
    def tri(points): d.polygon(points,outline="black",fill="white")
    scene=rng.randrange(3)
    if theme=="Space Adventures":
        if scene==0:
            d.rounded_rectangle([x-170,y-330,x+170,y+340],radius=150,outline="black",width=20,fill="white")
            tri([(x-170,y-240),(x,y-650),(x+170,y-240)])
            tri([(x-160,y+140),(x-360,y+390),(x-155,y+330)])
            tri([(x+160,y+140),(x+360,y+390),(x+155,y+330)])
            e([x-80,y-120,x+80,y+40],14)
            ln([(x-90,y+350),(x-50,y+500),(x,y+410),(x+50,y+500),(x+90,y+350)],14)
        elif scene==1:
            e([x-340,y-340,x+340,y+340],22); d.arc([x-600,y-170,x+600,y+170],0,360,fill="black",width=20)
            for _ in range(8):
                sx=rng.randint(L+150,R-150); sy=rng.randint(T+250,B-250); e([sx-40,sy-40,sx+40,sy+40],8)
        else:
            e([x-250,y-250,x+250,y+250],20)
            for dx in [-100,100]: e([x+dx-35,y-80,x+dx+35,y-10],10)
            d.arc([x-100,y-30,x+100,y+150],0,180,fill="black",width=12)
    elif theme=="Ocean Friends":
        if scene==0:
            e([x-420,y-240,x+340,y+240],22); tri([(x-410,y),(x-650,y-190),(x-650,y+190)])
            e([x+180,y-100,x+240,y-40],10); d.arc([x+30,y-20,x+230,y+110],0,90,fill="black",width=12)
            for _ in range(7):
                sx=rng.randint(L+180,R-180); sy=rng.randint(T+220,B-250); e([sx-32,sy-32,sx+32,sy+32],8)
        elif scene==1:
            e([x-280,y-230,x+280,y+230],20)
            for dx,dy in [(-340,-220),(340,-220),(-340,220),(340,220)]: e([x+dx-110,y+dy-65,x+dx+110,y+dy+65],14)
            e([x-100,y-100,x-35,y-35],10); e([x+35,y-100,x+100,y-35],10)
        else:
            for dx in [-220,0,220]:
                ln([(x+dx,y+420),(x+dx-55,y+80),(x+dx+65,y-150)],14)
                e([x+dx-120,y-200,x+dx+30,y-20],10)
    elif theme=="Dino World":
        e([x-340,y-120,x+220,y+280],22); e([x+100,y-380,x+420,y-60],20)
        tri([(x-300,y-70),(x-650,y-300),(x-480,y+130)])
        for xx in [x-170,x+70]: d.rounded_rectangle([xx,y+210,xx+100,y+500],radius=28,outline="black",width=18,fill="white")
        for i in range(5):
            xx=x-220+i*110; tri([(xx,y-110),(xx+50,y-260),(xx+105,y-110)])
        e([x+300,y-260,x+350,y-210],10)
    elif theme=="Magical Forest":
        if scene==0:
            d.rectangle([x-80,y+10,x+80,y+500],outline="black",width=18,fill="white")
            for xx,yy,r in [(x,y-300,270),(x-220,y-80,190),(x+220,y-80,190)]: e([xx-r,yy-r,xx+r,yy+r],18)
        elif scene==1:
            tri([(x,y-430),(x-280,y+240),(x+280,y+240)])
            d.arc([x-220,y+50,x+220,y+560],180,360,fill="black",width=18)
            e([x-55,y+180,x+55,y+290],12)
        else:
            e([x-260,y-200,x+260,y+320],20)
            e([x-190,y-390,x-10,y-160],18); e([x+10,y-390,x+190,y-160],18)
            e([x-145,y-70,x-75,y],10); e([x+75,y-70,x+145,y],10)
            tri([(x,y+20),(x-60,y+100),(x+60,y+100)])
    elif theme=="Vehicles & Wheels":
        if scene==0:
            d.rounded_rectangle([x-500,y-150,x+500,y+210],radius=85,outline="black",width=20,fill="white")
            tri([(x-300,y-150),(x-120,y-350),(x+230,y-350),(x+390,y-150)])
            for xx in [x-300,x+300]: e([xx-105,y+100,xx+105,y+310],20)
            ln([(x-100,y-310),(x-100,y-160),(x+150,y-160),(x+150,y-310)],12)
        elif scene==1:
            tri([(x,y-500),(x-120,y+180),(x-470,y+360),(x-410,y+430),(x,y+300),(x+410,y+430),(x+470,y+360),(x+120,y+180)])
            ln([(x,y-480),(x,y+280)],14); e([x-65,y-60,x+65,y+70],10)
        else:
            for i in range(3):
                xx=x-390+i*300; d.rectangle([xx,y-250,xx+260,y+170],outline="black",width=18,fill="white")
                e([xx+25,y+100,xx+105,y+180],10); e([xx+155,y+100,xx+235,y+180],10)
    elif theme=="Sweet Treats":
        if scene==0:
            tri([(x-270,y-50),(x+270,y-50),(x,y+500)])
            for xx,yy,r in [(x,y-270,220),(x-160,y-130,160),(x+160,y-130,160)]: e([xx-r,yy-r,xx+r,yy+r],18)
        elif scene==1:
            d.polygon([(x-300,y-160),(x+300,y-160),(x+220,y+360),(x-220,y+360)],outline="black",fill="white")
            for xx in [x-170,x,x+170]: e([xx-100,y-390,xx+100,y-140],14)
        else:
            e([x-300,y-230,x+300,y+360],20); d.arc([x-350,y-460,x+350,y+180],180,360,fill="black",width=20)
            for _ in range(12):
                xx=rng.randint(x-200,x+200); yy=rng.randint(y-150,y+260); e([xx-18,yy-18,xx+18,yy+18],8)
    else:  # Jungle Safari
        if scene==0:
            e([x-330,y-120,x+330,y+350],20)
            d.rounded_rectangle([x-150,y-520,x+150,y+30],radius=60,outline="black",width=18,fill="white")
            e([x-230,y-650,x+230,y-300],20)
            for xx,yy in [(x-120,y-500),(x+120,y-400),(x-210,y+30),(x+210,y+180)]: e([xx-40,yy-40,xx+40,yy+40],12)
            ln([(x-180,y+300),(x-220,y+520)],16); ln([(x+180,y+300),(x+220,y+520)],16)
        elif scene==1:
            e([x-320,y-320,x+320,y+320],22)
            for dx in [-130,130]: e([x+dx-60,y-100,x+dx+60,y+20],12)
            e([x-70,y-5,x+70,y+130],12)
            for dx,dy in [(-390,-250),(390,-250),(-390,250),(390,250)]: e([x+dx-95,y+dy-95,x+dx+95,y+dy+95],14)
        else:
            e([x-330,y-230,x+330,y+300],20)
            e([x-230,y-400,x-20,y-160],16); e([x+20,y-400,x+230,y-160],16)
            d.arc([x-100,y-50,x+350,y+420],270,90,fill="black",width=24)
            e([x-160,y-80,x-90,y-10],10); e([x+90,y-80,x+160,y-10],10)
    for _ in range(6):
        sx=rng.randint(L+110,R-110); sy=rng.choice([rng.randint(T+170,T+380),rng.randint(B-430,B-160)])
        rr=rng.randint(25,45); e([sx-rr,sy-rr,sx+rr,sy+rr],7)
    d.text((L+60,B-100),f"PAGE {page_number:02d}  •  {theme}",fill="black",font=ImageFont.load_default())
    return img


def draw_cover_wrap(concept: dict, page_count: int, out_dir: str):
    """Generate a full-wrap paperback cover using KDP's B&W white-paper spine formula."""
    dpi=300; bleed=.125; trim_w=8.5; trim_h=11.0
    spine=page_count*.002252
    total_w=2*bleed+2*trim_w+spine; total_h=trim_h+2*bleed
    W,H=round(total_w*dpi),round(total_h*dpi)
    canvas=Image.new("RGB",(W,H),(255,239,204)); d=ImageDraw.Draw(canvas)
    back=round(bleed*dpi); spine_x=round((bleed+trim_w)*dpi); front=round((bleed+trim_w+spine)*dpi)
    d.rectangle([back,0,spine_x,H],fill=(255,247,226))
    colors=[(114,198,222),(255,190,105),(183,216,145),(220,177,226),(255,210,130)]
    color=colors[concept["seed"]%len(colors)]
    d.rectangle([front,0,W,H],fill=color)
    try:
        big=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",145)
        med=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",58)
        small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",44)
    except OSError:
        big=med=small=ImageFont.load_default()
    # Front cover title, subtitle and colorful decorative circles.
    fw=W-front
    for i in range(20):
        xx=front+120+((concept["seed"]*(i+3)*7919)%(max(1,fw-240)))
        yy=120+((concept["seed"]*(i+7)*3571)%(H-240))
        rr=28+(i%4)*12; d.ellipse([xx-rr,yy-rr,xx+rr,yy+rr],outline="white",width=8)
    title=concept["title"]; lines=[]; current=""
    for word in title.split():
        test=(current+" "+word).strip()
        if d.textbbox((0,0),test,font=big)[2] < fw-260: current=test
        else:
            if current: lines.append(current)
            current=word
    if current: lines.append(current)
    yy=int(H*.23)
    for line in lines:
        box=d.textbbox((0,0),line,font=big); tw=box[2]-box[0]
        d.text((front+(fw-tw)//2,yy),line,font=big,fill=(35,55,75)); yy+=box[3]-box[1]+30
    sub="24 FUN AND EASY PAGES  •  AGES 4–8"
    box=d.textbbox((0,0),sub,font=med)
    d.text((front+(fw-(box[2]-box[0]))//2,yy+55),sub,font=med,fill=(35,55,75))
    badge="COLOR • CREATE • SMILE"; box=d.textbbox((0,0),badge,font=small); bw=box[2]-box[0]
    d.rounded_rectangle([front+(fw-bw)//2-45,int(H*.80),front+(fw+bw)//2+45,int(H*.80)+100],radius=40,fill="white",outline=(35,55,75),width=7)
    d.text((front+(fw-bw)//2,int(H*.80)+23),badge,font=small,fill=(35,55,75))
    # Back cover text and reserved barcode zone.
    body=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",48) if os.path.isfile("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") else med
    paragraphs=["A playful coloring adventure for curious little artists!","Inside are 24 original, single-sided activity pages with bold outlines and friendly theme-inspired scenes.","Grab your crayons, pencils, and imagination!"]
    yy=int(H*.22); maxw=round(trim_w*dpi)-300
    for para in paragraphs:
        line=""
        for word in para.split():
            test=(line+" "+word).strip()
            if d.textbbox((0,0),test,font=body)[2] < maxw: line=test
            else:
                d.text((back+150,yy),line,font=body,fill=(55,65,75)); yy+=72; line=word
        if line: d.text((back+150,yy),line,font=body,fill=(55,65,75)); yy+=120
    bx=back+round(trim_w*dpi)-round(2.25*dpi); by=H-round(1.45*dpi)
    d.rectangle([bx,by,bx+round(2*dpi),by+round(1.2*dpi)],fill="white")
    os.makedirs(out_dir,exist_ok=True)
    preview=os.path.join(out_dir,f"cover_front_{concept['date']}.png")
    wrap=os.path.join(out_dir,f"cover_wrap_{concept['date']}.pdf")
    canvas.crop((front,0,W,H)).save(preview,dpi=(dpi,dpi))
    canvas.save(wrap,"PDF",resolution=dpi)
    return preview,wrap,{"page_count":page_count,"trim_size":"8.5 x 11 in","paper":"white","spine_in":round(spine,5),"cover_size_in":[round(total_w,5),round(total_h,5)],"bleed_in":bleed}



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
            art_page = draw_fallback_page(page_num, concept["date"], rng, concept["theme"])
            selected_sources.append("fallback_geometric")

        pages.append(art_page)
        pages.append(blank_page.copy())

    concept["selected_pages"] = selected_sources
    unique_artwork_count = len({p for p in selected_sources if p != "fallback_geometric"})
    fallback_page_count = sum(1 for p in selected_sources if p == "fallback_geometric")
    artwork_gate_passed = len(available_images) >= NUM_PAGES and unique_artwork_count >= NUM_PAGES
    concept["illustration_style"] = (
        "Merchant-supplied original or properly licensed artwork"
        if artwork_gate_passed
        else "Programmatic fallback artwork — draft quality only"
    )
    concept["assets_found"] = len(available_images)
    concept["unique_artwork_count"] = unique_artwork_count
    concept["fallback_page_count"] = fallback_page_count
    concept["assets_source_folder"] = source_folder
    concept["automated_artwork_gate_passed"] = artwork_gate_passed
    concept["kdp_ready"] = False
    concept["production_status"] = (
        "ARTWORK_GATE_PASSED_MANUAL_QA_REQUIRED"
        if artwork_gate_passed
        else "DRAFT_NOT_KDP_READY"
    )
    concept["quality_warnings"] = (
        []
        if artwork_gate_passed
        else [
            f"Need {NUM_PAGES} distinct theme-specific artwork files; found {unique_artwork_count}.",
            "Fallback or repeated artwork must not be treated as a commercial-ready interior.",
            "Human page-by-page inspection and current KDP cover-template verification are still required.",
        ]
    )

    pdf_path = os.path.join("output", f"coloring_book_{today.isoformat()}.pdf")
    meta_path = os.path.join("output", f"metadata_{today.isoformat()}.json")

    pages[0].save(
        pdf_path,
        "PDF",
        resolution=300.0,
        save_all=True,
        append_images=pages[1:],
    )

    cover_preview, cover_pdf, cover_specs = draw_cover_wrap(concept, len(pages), "output")
    concept["cover_preview"] = cover_preview
    concept["cover_pdf"] = cover_pdf
    concept["cover_specs"] = cover_specs
    concept["kdp_listing"] = {"title": concept["title"], "subtitle": concept["subtitle"], "description": concept["description"], "keywords": concept["keywords"], "categories_suggestion": ["Juvenile Nonfiction / Activity Books", "Juvenile Nonfiction / Games & Activities / Coloring Books"], "ai_generated_content_disclosure": "Programmatic vector drawings; reassess if AI-generated text or artwork is added."}

    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(concept, f, indent=2, ensure_ascii=False)

    print(
        f"Generato: {pdf_path} | Tema: {concept['theme']} | "
        f"Cartella immagini: {source_folder} ({len(available_images)} file) | Cover: {cover_pdf}"
    )


if __name__ == "__main__":
    main()
