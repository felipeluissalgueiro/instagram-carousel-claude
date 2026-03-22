#!/usr/bin/env python3
"""
generate_slides.py — Gerador de carrossel Instagram 1080×1350px
Uso: python generate_slides.py <input_json> <output_dir>
"""

import base64, json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

# ─── Config ───────────────────────────────────────────────────────────────────
SCRIPT_DIR = Path(__file__).parent

with open(SCRIPT_DIR / "config.json", "r", encoding="utf-8") as _f:
    CONFIG = json.load(_f)

BRAND_NAME  = CONFIG["brand"]["name"]
FONTS_DIR   = SCRIPT_DIR
DEFAULT_PHOTO = SCRIPT_DIR / CONFIG["cover_photo"]

FONT_HEADLINE = SCRIPT_DIR / CONFIG["fonts"]["headline"]
FONT_BODY     = SCRIPT_DIR / CONFIG["fonts"]["body"]

W, H = 1080, 1350
SL, SR, ST, SB = 54, 120, 180, 180

NAVY    = "#060F1E"
NAVY2   = "#0A1E3F"
CARD    = "#0D2A54"
TEAL    = "#267788"
DOURADO = "#B08D57"
BEIGE   = "#D8CBB5"
CINZA   = "#E3E6EB"
CHUMBO  = "#2C2C2C"
WHITE   = "#FFFFFF"

LABEL_CORES = {
    "teal":   TEAL,
    "dourado": DOURADO,
}

# ─── Utilitários ─────────────────────────────────────────────────────────────
def b64_font(p):
    return "data:font/truetype;base64," + base64.b64encode(open(p, "rb").read()).decode()

def b64_img(p):
    d = base64.b64encode(open(p, "rb").read()).decode()
    ext = Path(p).suffix.lstrip(".").lower()
    mime = "jpeg" if ext in ("jpg", "jpeg") else "png"
    return f"data:image/{mime};base64,{d}"

def noise_b64():
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256">'
           '<filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.68" '
           'numOctaves="4" stitchTiles="stitch"/>'
           '<feColorMatrix type="saturate" values="0"/></filter>'
           '<rect width="256" height="256" filter="url(#n)"/></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

def dots_grid_b64():
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40">'
           '<circle cx="20" cy="20" r="1.2" fill="white" opacity="0.35"/>'
           '</svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

def safe(d, key, default=""):
    return d.get(key) or default

def nav(n, total=8):
    return "".join(
        f'<div class="dot {"a" if i == n else "i"}"></div>'
        for i in range(1, total + 1)
    )

# ─── CSS base ────────────────────────────────────────────────────────────────
def base_css(bg=NAVY, noise_op=0.072, light=False):
    counter_color = "rgba(44,44,44,0.55)"    if light else "rgba(227,230,235,0.38)"
    brand_color   = "rgba(44,44,44,0.52)"    if light else "rgba(227,230,235,0.30)"
    dot_i_color   = "rgba(44,44,44,0.22)"    if light else "rgba(200,210,220,0.28)"
    GARAMOND = _GARAMOND
    INTER    = _INTER
    NOISE    = _NOISE
    DOTS_GRID = _DOTS_GRID
    return f"""
@font-face {{ font-family:'EBGaramond'; src:url('{GARAMOND}') format('truetype'); font-weight:100 900; }}
@font-face {{ font-family:'Inter';      src:url('{INTER}')    format('truetype'); font-weight:100 900; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:{W}px; height:{H}px; overflow:hidden; background:{bg}; }}
.slide {{ width:{W}px; height:{H}px; position:relative; overflow:hidden; background:{bg}; }}
.noise {{
    position:absolute; inset:0; z-index:999;
    background-image:url('{NOISE}'); background-repeat:repeat; background-size:256px 256px;
    opacity:{noise_op}; mix-blend-mode:soft-light; pointer-events:none;
}}
.dots-pattern {{
    position:absolute; inset:0; z-index:2;
    background-image:url('{DOTS_GRID}'); background-repeat:repeat; background-size:40px 40px;
    opacity:0.18; pointer-events:none;
    -webkit-mask-image:radial-gradient(ellipse 80% 80% at 80% 80%, black 0%, transparent 70%);
    mask-image:radial-gradient(ellipse 80% 80% at 80% 80%, black 0%, transparent 70%);
}}
.counter {{
    position:absolute; top:{ST-10}px; right:{SR}px;
    font-family:'Inter'; font-size:19px; font-weight:400;
    color:{counter_color}; z-index:50;
}}
.dots-nav {{
    position:absolute; bottom:{SB-10}px; left:50%; transform:translateX(-50%);
    display:flex; gap:9px; align-items:center; z-index:50;
}}
.dot {{ border-radius:50%; }}
.dot.a {{ width:10px; height:10px; background:{DOURADO}; }}
.dot.i {{ width:7px;  height:7px;  background:{dot_i_color}; }}
.brand {{
    position:absolute; bottom:{SB-12}px; left:{SL}px;
    font-family:'Inter'; font-size:17px; font-weight:400;
    color:{brand_color}; letter-spacing:0.04em; z-index:50;
}}
"""

# ─── Builders de slides ───────────────────────────────────────────────────────

def build_capa(s, n, photo_b64):
    """tipo: capa — foto full-bleed, headline EB Garamond 118px weight 800."""
    headline_before = safe(s, "headline_before")
    headline_accent = safe(s, "headline_accent")
    subtitulo       = safe(s, "subtitulo")
    sub_html = f"<div class='sub'>{subtitulo}</div>" if subtitulo else ""

    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
{base_css(NAVY, 0.055)}
.photo {{ position:absolute; inset:0; width:100%; height:100%;
    object-fit:cover; object-position:center 30%; z-index:1; }}
.grad-top {{ position:absolute; top:0; left:0; width:100%; height:72%;
    background:linear-gradient(to bottom,
        rgba(6,15,30,0.92) 0%, rgba(6,15,30,0.80) 30%,
        rgba(6,15,30,0.45) 60%, transparent 100%); z-index:2; }}
.grad-bot {{ position:absolute; bottom:0; left:0; width:100%; height:28%;
    background:linear-gradient(to top, rgba(6,15,30,0.72) 0%, transparent 100%); z-index:2; }}
.vignette {{ position:absolute; inset:0; z-index:3;
    background:radial-gradient(ellipse 90% 80% at 50% 50%, transparent 50%, rgba(4,10,22,0.38) 100%); }}
.header {{ position:absolute; top:{ST}px; left:{SL}px; right:{SR}px;
    display:flex; align-items:center; justify-content:space-between; z-index:50; }}
.brand-h {{ font-family:'Inter'; font-size:19px; font-weight:400;
    color:rgba(227,230,235,0.52); letter-spacing:0.09em; text-transform:uppercase; }}
.c {{ color:rgba(227,230,235,0.42); font-family:'Inter'; font-size:19px; }}
.filete-h {{ position:absolute; top:{ST+32}px; left:{SL}px;
    width:44px; height:2px; background:{DOURADO}; border-radius:1px; z-index:50; opacity:0.85; }}
.headline {{ position:absolute; top:{ST+54}px; left:{SL}px; right:{SR+10}px; z-index:50;
    font-family:'EBGaramond'; font-weight:800; font-size:118px;
    line-height:1.02; letter-spacing:-0.025em; color:#fff; }}
.acc {{ color:{DOURADO}; font-style:italic; }}
.sub {{ position:absolute; top:{ST+470}px; left:{SL}px; right:{SR+20}px; z-index:50;
    font-family:'Inter'; font-size:30px; font-weight:300;
    color:rgba(227,230,235,0.68); line-height:1.5; }}
</style></head><body><div class='slide'>
<img class='photo' src='{photo_b64}'/>
<div class='grad-top'></div><div class='grad-bot'></div><div class='vignette'></div>
<div class='header'>
  <span class='brand-h'>{BRAND_NAME}</span>
  <span class='c'>{n} / 8</span>
</div>
<div class='filete-h'></div>
<div class='headline'>{headline_before}<span class='acc'>{headline_accent}</span></div>
{sub_html}
<div class='dots-nav'>{nav(n)}</div>
<div class='noise'></div>
</div></body></html>"""


def build_corpo(s, n):
    """tipo: corpo — fundo navy, filete vertical, label, título EB Garamond 92px, corpo Inter 35px, cliffhanger."""
    label_txt    = safe(s, "label")
    label_cor    = LABEL_CORES.get(safe(s, "label_cor", "teal"), TEAL)
    titulo_bef   = safe(s, "titulo_before")
    titulo_acc   = safe(s, "titulo_accent")
    titulo_aft   = safe(s, "titulo_after", "")
    corpo_txt    = safe(s, "corpo", "").replace("\n", "<br>")
    cliff_txt    = safe(s, "cliffhanger")
    bg_word      = titulo_acc.rstrip(".!?,;") if titulo_acc else "texto"

    cliff_html = f"<div class='cliff'>{cliff_txt}</div>" if cliff_txt else ""

    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
{base_css(NAVY)}
.atmos {{
    position:absolute; inset:0; z-index:1;
    background:
        radial-gradient(ellipse 500px 500px at -80px 200px, rgba(38,119,136,0.14) 0%, transparent 70%),
        radial-gradient(ellipse 400px 400px at 1160px 1200px, rgba(176,141,87,0.08) 0%, transparent 65%),
        linear-gradient(155deg, rgba(15,38,78,0.55) 0%, rgba(4,10,22,0.80) 100%);
}}
.bg-word {{
    position:absolute; bottom:-60px; right:-60px; z-index:2;
    font-family:'EBGaramond'; font-size:520px; font-weight:800; line-height:1;
    color:rgba(38,119,136,0.055); letter-spacing:-0.05em;
    user-select:none; white-space:nowrap;
}}
.filete {{
    position:absolute; top:{ST}px; left:{SL}px;
    width:5px; height:400px;
    background:linear-gradient(to bottom, {label_cor} 0%, rgba(38,119,136,0.06) 100%);
    border-radius:3px; z-index:50;
}}
.label {{
    position:absolute; top:{ST}px; left:{SL+22}px;
    font-family:'Inter'; font-size:20px; font-weight:500;
    color:{label_cor}; letter-spacing:0.14em; text-transform:uppercase; z-index:50;
}}
.title {{
    position:absolute; top:{ST+40}px; left:{SL+22}px; right:{SR}px; z-index:50;
    font-family:'EBGaramond'; font-weight:700; font-size:92px;
    line-height:1.04; letter-spacing:-0.02em; color:#fff;
}}
.acc {{ color:{DOURADO}; font-style:italic; }}
.body {{
    position:absolute; top:{ST+320}px; left:{SL+22}px; right:{SR+10}px; z-index:50;
    font-family:'Inter'; font-size:35px; font-weight:300;
    line-height:1.58; color:rgba(227,230,235,0.75);
}}
.sep {{
    position:absolute; bottom:{SB+115}px; left:{SL+22}px;
    width:100%; height:1px; z-index:50;
    background:linear-gradient(to right, rgba(38,119,136,0.40), transparent 50%);
}}
.cliff {{
    position:absolute; bottom:{SB+56}px; left:{SL+22}px; right:{SR}px; z-index:50;
    font-family:'EBGaramond'; font-size:37px; font-style:italic; font-weight:500;
    color:rgba(227,230,235,0.48); letter-spacing:0.01em;
}}
</style></head><body><div class='slide'>
<div class='atmos'></div>
<div class='bg-word'>{bg_word}</div>
<div class='dots-pattern'></div>
<div class='filete'></div>
<div class='label'>{label_txt}</div>
<div class='title'>{titulo_bef}<span class='acc'>{titulo_acc}</span>{titulo_aft}</div>
<div class='body'>{corpo_txt}</div>
<div class='sep'></div>
{cliff_html}
<div class='counter'>{n} / 8</div>
<div class='dots-nav'>{nav(n)}</div>
<div class='brand'>{BRAND_NAME}</div>
<div class='noise'></div>
</div></body></html>"""


def build_cards(s, n):
    """tipo: cards — 3 cards com número dourado EB Garamond 76px, texto Inter 31px."""
    label_txt  = safe(s, "label")
    label_cor  = LABEL_CORES.get(safe(s, "label_cor", "dourado"), DOURADO)
    titulo_bef = safe(s, "titulo_before")
    titulo_acc = safe(s, "titulo_accent")
    titulo_aft = safe(s, "titulo_after", "")
    titulo_dir = safe(s, "titulo")
    cards_data = s.get("cards", [])
    bg_word    = titulo_acc.rstrip(".!?,;") if titulo_acc else (titulo_dir[:3] if titulo_dir else "×")

    titulo_html = titulo_dir if titulo_dir else f"{titulo_bef}<span class='acc'>{titulo_acc}</span>{titulo_aft}"

    cards_html = ""
    for c in cards_data:
        num = safe(c, "num")
        txt = safe(c, "desc") or safe(c, "txt")
        cards_html += f"""
        <div style='
            background:linear-gradient(135deg, {CARD} 0%, rgba(8,18,44,0.95) 100%);
            border:1px solid rgba(38,119,136,0.28);
            border-radius:10px; padding:26px 32px;
            display:flex; align-items:center; gap:26px;
            box-shadow:0 4px 24px rgba(0,0,0,0.30), inset 0 1px 0 rgba(255,255,255,0.04);
            position:relative; overflow:hidden;'>
            <div style='position:absolute;left:0;top:0;width:3px;height:100%;
                background:linear-gradient(to bottom,{TEAL},transparent);border-radius:10px 0 0 10px;'></div>
            <span style='font-family:EBGaramond;font-size:76px;font-weight:800;
                color:{DOURADO};min-width:112px;line-height:1;text-align:center;
                text-shadow:0 0 30px rgba(176,141,87,0.35);'>{num}</span>
            <span style='font-family:Inter;font-size:31px;font-weight:300;
                color:rgba(227,230,235,0.82);line-height:1.42;'>{txt}</span>
        </div>"""

    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
{base_css(NAVY)}
.atmos {{
    position:absolute; inset:0; z-index:1;
    background:
        radial-gradient(ellipse 600px 400px at 1150px 0px, rgba(176,141,87,0.09) 0%, transparent 65%),
        radial-gradient(ellipse 400px 500px at -60px 900px, rgba(38,119,136,0.10) 0%, transparent 65%),
        linear-gradient(155deg, rgba(12,30,65,0.60) 0%, rgba(4,10,22,0.85) 100%);
}}
.bg-word {{
    position:absolute; top:50px; right:-80px; z-index:2;
    font-family:'EBGaramond'; font-size:440px; font-weight:800; line-height:1;
    color:rgba(176,141,87,0.045); letter-spacing:-0.05em; user-select:none;
}}
.filete {{
    position:absolute; top:{ST}px; left:{SL}px;
    width:5px; height:360px;
    background:linear-gradient(to bottom, {label_cor}, rgba(176,141,87,0.08));
    border-radius:3px; z-index:50;
}}
.label {{
    position:absolute; top:{ST}px; left:{SL+22}px;
    font-family:'Inter'; font-size:20px; font-weight:500;
    color:{label_cor}; letter-spacing:0.14em; text-transform:uppercase; z-index:50;
}}
.title {{
    position:absolute; top:{ST+40}px; left:{SL+22}px; right:{SR}px; z-index:50;
    font-family:'EBGaramond'; font-weight:700; font-size:82px;
    line-height:1.04; letter-spacing:-0.02em; color:#fff;
}}
.acc {{ color:{DOURADO}; font-style:italic; }}
.cards {{
    position:absolute; top:{ST+215}px; left:{SL}px; right:{SR}px; z-index:50;
    display:flex; flex-direction:column; gap:16px;
}}
</style></head><body><div class='slide'>
<div class='atmos'></div>
<div class='bg-word'>{bg_word}</div>
<div class='dots-pattern'></div>
<div class='filete'></div>
<div class='label'>{label_txt}</div>
<div class='title'>{titulo_html}</div>
<div class='cards'>{cards_html}</div>
<div class='counter'>{n} / 8</div>
<div class='dots-nav'>{nav(n)}</div>
<div class='brand'>{BRAND_NAME}</div>
<div class='noise'></div>
</div></body></html>"""


def build_hero_num(s, n):
    """tipo: hero_num — número EB Garamond 348px weight 800 dourado com glow, arcos decorativos."""
    label_txt  = safe(s, "label")
    label_cor  = LABEL_CORES.get(safe(s, "label_cor", "dourado"), DOURADO)
    hero_num   = safe(s, "numero") or safe(s, "hero_num")
    hero_unit  = safe(s, "unidade") or safe(s, "hero_unit", "")
    titulo_txt = safe(s, "titulo")
    corpo_txt  = safe(s, "corpo", "").replace("\n", "<br>")
    cliff_txt  = safe(s, "cliffhanger")

    cliff_html = f"<div class='cliff'>{cliff_txt}</div>" if cliff_txt else ""
    titulo_html = f"<div class='titulo'>{titulo_txt}</div>" if titulo_txt else ""

    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
{base_css(NAVY)}
.atmos {{
    position:absolute; inset:0; z-index:1;
    background:
        radial-gradient(ellipse 700px 700px at 50% 380px, rgba(176,141,87,0.10) 0%, transparent 65%),
        radial-gradient(ellipse 500px 400px at -100px 1200px, rgba(38,119,136,0.10) 0%, transparent 65%),
        linear-gradient(175deg, rgba(14,34,72,0.55) 0%, rgba(4,10,22,0.88) 100%);
}}
.bg-num {{
    position:absolute; top:80px; left:-40px; z-index:2;
    font-family:'EBGaramond'; font-size:780px; font-weight:800; line-height:1;
    color:rgba(38,119,136,0.055); letter-spacing:-0.06em; user-select:none;
}}
.arc {{
    position:absolute; top:-180px; left:-180px; z-index:3;
    width:700px; height:700px; border-radius:50%;
    border:2px solid rgba(176,141,87,0.12);
}}
.arc2 {{
    position:absolute; top:-80px; left:-80px; z-index:3;
    width:500px; height:500px; border-radius:50%;
    border:1px solid rgba(38,119,136,0.10);
}}
.filete {{
    position:absolute; top:{ST}px; left:{SL}px;
    width:5px; height:330px;
    background:linear-gradient(to bottom, {label_cor}, rgba(176,141,87,0.08));
    border-radius:3px; z-index:50;
}}
.label {{
    position:absolute; top:{ST}px; left:{SL+22}px;
    font-family:'Inter'; font-size:16px; font-weight:500;
    color:{label_cor}; letter-spacing:0.14em; text-transform:uppercase; z-index:50;
}}
.hero-num {{
    position:absolute; top:{ST+36}px; left:{SL+14}px; z-index:50;
    font-family:'EBGaramond'; font-size:348px; font-weight:800; line-height:0.9;
    color:{DOURADO}; letter-spacing:-0.04em;
    text-shadow:0 0 80px rgba(176,141,87,0.45), 0 0 160px rgba(176,141,87,0.18);
}}
.unit {{ font-size:152px; vertical-align:top; margin-top:12px; display:inline-block; }}
.titulo {{
    position:absolute; top:{ST+360}px; left:{SL+22}px; right:{SR}px; z-index:50;
    font-family:'EBGaramond'; font-size:52px; font-weight:500;
    line-height:1.2; color:rgba(227,230,235,0.85);
}}
.body {{
    position:absolute; top:{ST+440}px; left:{SL+22}px; right:{SR+10}px; z-index:50;
    font-family:'Inter'; font-size:35px; font-weight:300;
    line-height:1.55; color:rgba(227,230,235,0.78);
}}
.sep {{
    position:absolute; bottom:{SB+115}px; left:{SL+22}px;
    width:200px; height:1px; z-index:50;
    background:linear-gradient(to right, rgba(176,141,87,0.45), transparent);
}}
.cliff {{
    position:absolute; bottom:{SB+56}px; left:{SL+22}px; right:{SR}px; z-index:50;
    font-family:'EBGaramond'; font-size:37px; font-style:italic;
    color:rgba(227,230,235,0.48);
}}
</style></head><body><div class='slide'>
<div class='atmos'></div>
<div class='bg-num'>{hero_num}</div>
<div class='arc'></div><div class='arc2'></div>
<div class='dots-pattern'></div>
<div class='filete'></div>
<div class='label'>{label_txt}</div>
<div class='hero-num'>{hero_num}<span class='unit'>{hero_unit}</span></div>
{titulo_html}
<div class='body'>{corpo_txt}</div>
<div class='sep'></div>
{cliff_html}
<div class='counter'>{n} / 8</div>
<div class='dots-nav'>{nav(n)}</div>
<div class='brand'>{BRAND_NAME}</div>
<div class='noise'></div>
</div></body></html>"""


def build_corpo_claro(s, n):
    """tipo: corpo_claro — bg CINZA, card navy interno com número dourado 110px."""
    label_txt  = safe(s, "label")
    label_cor  = LABEL_CORES.get(safe(s, "label_cor", "teal"), TEAL)
    titulo_bef = safe(s, "titulo_before")
    titulo_acc = safe(s, "titulo_accent")
    titulo_aft = safe(s, "titulo_after", "")
    card_num   = safe(s, "card_num")
    card_texto = safe(s, "card_texto") or safe(s, "card_titulo")
    card_desc  = safe(s, "card_desc")
    cliff_txt  = safe(s, "cliffhanger")

    cliff_html = (f"<div class='cliff'>{cliff_txt}</div>") if cliff_txt else ""
    card_desc_html = f"<div class='card-desc'>{card_desc}</div>" if card_desc else ""

    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
{base_css(CINZA, noise_op=0.040, light=True)}
.bg-depth {{
    position:absolute; inset:0; z-index:1;
    background:
        radial-gradient(ellipse 600px 500px at 1100px 100px, rgba(38,119,136,0.07) 0%, transparent 65%),
        radial-gradient(ellipse 500px 400px at -50px 1300px, rgba(10,30,63,0.08) 0%, transparent 65%),
        linear-gradient(160deg, rgba(255,255,255,0.60) 0%, rgba(210,218,228,0.40) 100%);
}}
.arc-bg {{
    position:absolute; top:-300px; right:-300px; z-index:2;
    width:900px; height:900px; border-radius:50%;
    border:1px solid rgba(38,119,136,0.10);
}}
.filete {{
    position:absolute; top:{ST}px; left:{SL}px;
    width:5px; height:330px;
    background:linear-gradient(to bottom, {label_cor}, rgba(38,119,136,0.08));
    border-radius:3px; z-index:50;
}}
.label {{
    position:absolute; top:{ST}px; left:{SL+22}px;
    font-family:'Inter'; font-size:20px; font-weight:500;
    color:{label_cor}; letter-spacing:0.14em; text-transform:uppercase; z-index:50;
}}
.title {{
    position:absolute; top:{ST+40}px; left:{SL+22}px; right:{SR}px; z-index:50;
    font-family:'EBGaramond'; font-weight:700; font-size:92px;
    line-height:1.04; letter-spacing:-0.02em; color:{CHUMBO};
}}
.acc {{ color:{label_cor}; font-style:italic; }}
.card {{
    position:absolute; top:{ST+295}px; left:{SL}px; right:{SR}px; z-index:50;
    background:linear-gradient(145deg, {NAVY2} 0%, rgba(4,10,22,0.96) 100%);
    border-radius:14px; padding:38px 40px;
    border:1px solid rgba(38,119,136,0.22);
    box-shadow:0 8px 40px rgba(10,30,63,0.22), inset 0 1px 0 rgba(255,255,255,0.04);
}}
.card-inner-line {{
    width:50px; height:2px; background:{DOURADO};
    margin-bottom:20px; border-radius:1px; opacity:0.8;
}}
.card-num {{
    font-family:'EBGaramond'; font-size:110px; font-weight:800;
    color:{DOURADO}; line-height:0.95;
    text-shadow:0 0 40px rgba(176,141,87,0.30);
}}
.card-text {{
    font-family:'Inter'; font-size:31px; font-weight:300;
    color:rgba(227,230,235,0.88); line-height:1.5; margin-top:16px;
}}
.card-desc {{
    font-family:'Inter'; font-size:26px; font-weight:300;
    color:rgba(227,230,235,0.65); line-height:1.5; margin-top:10px;
}}
.cliff {{
    position:absolute; bottom:{SB+56}px; left:{SL+22}px; right:{SR}px; z-index:50;
    font-family:'EBGaramond'; font-size:35px; font-style:italic;
    color:rgba(44,44,44,0.65); border-top:1px solid rgba(38,119,136,0.25); padding-top:16px;
}}
</style></head><body><div class='slide'>
<div class='bg-depth'></div>
<div class='arc-bg'></div>
<div class='filete'></div>
<div class='label'>{label_txt}</div>
<div class='title'>{titulo_bef}<span class='acc'>{titulo_acc}</span>{titulo_aft}</div>
<div class='card'>
    <div class='card-inner-line'></div>
    <div class='card-num'>{card_num}</div>
    <div class='card-text'>{card_texto}</div>
    {card_desc_html}
</div>
{cliff_html}
<div class='counter' style='position:absolute;top:{ST-10}px;right:{SR}px;font-family:Inter;font-size:19px;font-weight:400;z-index:50;color:rgba(44,44,44,0.55);'>{n} / 8</div>
<div class='dots-nav'>{nav(n)}</div>
<div class='brand'>{BRAND_NAME}</div>
<div class='noise'></div>
</div></body></html>"""


def build_checklist(s, n):
    """tipo: checklist — bg WHITE, checkmarks circulares, texto Inter 31px."""
    label_txt  = safe(s, "label")
    label_cor  = LABEL_CORES.get(safe(s, "label_cor", "dourado"), DOURADO)
    titulo_bef = safe(s, "titulo_before")
    titulo_acc = safe(s, "titulo_accent")
    titulo_aft = safe(s, "titulo_after", "")
    titulo_dir = safe(s, "titulo")
    items      = s.get("items", [])

    titulo_html = titulo_dir if titulo_dir else f"{titulo_bef}<span class='acc'>{titulo_acc}</span>{titulo_aft}"

    items_html = ""
    for i, item in enumerate(items):
        bold = safe(item, "bold")
        desc = safe(item, "desc")
        border = "border-bottom:1px solid rgba(10,30,63,0.07);" if i < len(items) - 1 else ""
        items_html += f"""
        <div style='display:flex;align-items:flex-start;gap:18px;padding:15px 0;{border}'>
            <div style='width:34px;height:34px;border-radius:50%;
                background:linear-gradient(135deg,{TEAL},{NAVY2});
                display:flex;align-items:center;justify-content:center;
                flex-shrink:0;margin-top:2px;
                box-shadow:0 2px 8px rgba(38,119,136,0.30);'>
                <span style='color:#fff;font-size:18px;font-weight:700;line-height:1;'>✓</span>
            </div>
            <span style='font-family:Inter;font-size:31px;font-weight:300;
                color:{CHUMBO};line-height:1.42;'>
                <strong style='font-weight:600;'>{bold}</strong> {desc}
            </span>
        </div>"""

    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
{base_css(WHITE, noise_op=0.030, light=True)}
.bg-depth {{
    position:absolute; inset:0; z-index:1;
    background:
        radial-gradient(ellipse 700px 500px at 1100px -50px, rgba(38,119,136,0.06) 0%, transparent 65%),
        radial-gradient(ellipse 500px 600px at -80px 1300px, rgba(176,141,87,0.05) 0%, transparent 65%),
        linear-gradient(170deg, rgba(255,255,255,0.80) 0%, rgba(235,240,246,0.60) 100%);
}}
.arc1 {{
    position:absolute; top:-350px; right:-350px; z-index:2;
    width:800px; height:800px; border-radius:50%;
    border:1px solid rgba(10,30,63,0.06);
}}
.arc2 {{
    position:absolute; top:-200px; right:-200px; z-index:2;
    width:500px; height:500px; border-radius:50%;
    border:1px solid rgba(38,119,136,0.08);
}}
.filete {{
    position:absolute; top:{ST}px; left:{SL}px;
    width:5px; height:310px;
    background:linear-gradient(to bottom, {label_cor}, rgba(176,141,87,0.08));
    border-radius:3px; z-index:50;
}}
.label {{
    position:absolute; top:{ST}px; left:{SL+22}px;
    font-family:'Inter'; font-size:20px; font-weight:500;
    color:{label_cor}; letter-spacing:0.14em; text-transform:uppercase; z-index:50;
}}
.title {{
    position:absolute; top:{ST+40}px; left:{SL+22}px; right:{SR}px; z-index:50;
    font-family:'EBGaramond'; font-weight:700; font-size:82px;
    line-height:1.04; letter-spacing:-0.02em; color:{CHUMBO};
}}
.acc {{ color:{label_cor}; font-style:italic; }}
.checklist {{
    position:absolute; top:{ST+245}px; left:{SL+22}px; right:{SR}px; z-index:50;
}}
</style></head><body><div class='slide'>
<div class='bg-depth'></div>
<div class='arc1'></div><div class='arc2'></div>
<div class='filete'></div>
<div class='label'>{label_txt}</div>
<div class='title'>{titulo_html}</div>
<div class='checklist'>{items_html}</div>
<div class='counter' style='position:absolute;top:{ST-10}px;right:{SR}px;font-family:Inter;font-size:19px;font-weight:400;z-index:50;color:rgba(44,44,44,0.55);'>{n} / 8</div>
<div class='dots-nav'>{nav(n)}</div>
<div class='brand'>{BRAND_NAME}</div>
<div class='noise'></div>
</div></body></html>"""


def build_citacao(s, n):
    """tipo: citacao — bg BEIGE, textura linho, aspas gigantes, filete dourado vertical, quote EB Garamond 68px italic."""
    quote_txt    = safe(s, "citacao") or safe(s, "quote_before", "")
    quote_before = quote_txt.replace("\n", "<br>")
    quote_accent = safe(s, "quote_accent")
    attr         = safe(s, "autor") or safe(s, "attr")
    cliff_txt    = safe(s, "cliffhanger")

    cliff_html = f"<div class='cliff'>{cliff_txt}</div>" if cliff_txt else ""

    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
{base_css(BEIGE, noise_op=0.075, light=True)}
.linen {{
    position:absolute; inset:0; z-index:1;
    background:
        repeating-linear-gradient(90deg, rgba(139,108,68,0.04) 0px, rgba(139,108,68,0.04) 1px, transparent 1px, transparent 8px),
        repeating-linear-gradient(0deg,  rgba(139,108,68,0.02) 0px, rgba(139,108,68,0.02) 1px, transparent 1px, transparent 12px);
}}
.atmos {{
    position:absolute; inset:0; z-index:2;
    background:
        radial-gradient(ellipse 600px 500px at -100px 200px, rgba(176,141,87,0.15) 0%, transparent 65%),
        radial-gradient(ellipse 500px 600px at 1150px 1200px, rgba(10,30,63,0.07) 0%, transparent 65%);
}}
.aspas {{
    position:absolute; top:-30px; left:{SL - 20}px; z-index:10;
    font-family:'EBGaramond'; font-size:320px; font-weight:700;
    color:rgba(10,30,63,0.10); font-style:italic; user-select:none; line-height:1;
}}
.filete {{
    position:absolute; top:{ST+60}px; left:{SL}px;
    width:4px; height:400px;
    background:linear-gradient(to bottom, {DOURADO} 0%, rgba(176,141,87,0.12) 100%);
    border-radius:3px; z-index:50;
}}
.quote {{
    position:absolute; top:{ST+70}px; left:{SL+22}px; right:{SR+10}px; z-index:50;
    font-family:'EBGaramond'; font-size:68px; font-weight:600; font-style:italic;
    line-height:1.22; letter-spacing:-0.01em; color:{NAVY2};
}}
.acc {{ color:{TEAL}; }}
.sep-attr {{
    position:absolute; top:{ST+520}px; left:{SL+22}px;
    width:52px; height:2px; background:{DOURADO}; z-index:50; opacity:0.75;
}}
.attr {{
    position:absolute; top:{ST+538}px; left:{SL+22}px; z-index:50;
    font-family:'Inter'; font-size:20px; font-weight:400;
    color:rgba(10,30,63,0.52); letter-spacing:0.08em; text-transform:uppercase;
}}
.cliff {{
    position:absolute; bottom:{SB+56}px; left:{SL+22}px; right:{SR}px; z-index:50;
    font-family:'Inter'; font-size:26px; font-weight:300;
    color:rgba(10,30,63,0.62); border-top:1px solid rgba(10,30,63,0.18); padding-top:16px;
}}
</style></head><body><div class='slide'>
<div class='linen'></div>
<div class='atmos'></div>
<div class='aspas'>"</div>
<div class='filete'></div>
<div class='quote'>{quote_before}<span class='acc'>{quote_accent}</span></div>
<div class='sep-attr'></div>
<div class='attr'>{attr}</div>
{cliff_html}
<div class='counter' style='position:absolute;top:{ST-10}px;right:{SR}px;font-family:Inter;font-size:19px;font-weight:400;z-index:50;color:rgba(10,30,63,0.32);'>{n} / 8</div>
<div class='dots-nav'>{nav(n)}</div>
<div class='brand' style='color:rgba(10,30,63,0.52);'>{BRAND_NAME}</div>
<div class='noise'></div>
</div></body></html>"""


def build_cta(s, n):
    """tipo: cta — fundo navy, 3 arcos concêntricos, CTA EB Garamond 110px weight 800."""
    label_txt  = safe(s, "label")
    cta_before = safe(s, "cta_before") or safe(s, "titulo_before")
    cta_accent = safe(s, "cta_accent") or safe(s, "titulo_accent")
    cta_after  = safe(s, "titulo_after", "")
    subtexto   = safe(s, "subtexto") or safe(s, "corpo")
    handle     = safe(s, "handle")

    brand_parts = BRAND_NAME.split("|")
    brand_first = brand_parts[0].strip() if len(brand_parts) > 1 else BRAND_NAME
    brand_rest  = brand_parts[1].strip() if len(brand_parts) > 1 else ""

    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
{base_css(NAVY)}
.atmos {{
    position:absolute; inset:0; z-index:1;
    background:
        radial-gradient(ellipse 800px 600px at 50% 600px, rgba(38,119,136,0.12) 0%, transparent 65%),
        radial-gradient(ellipse 500px 400px at 1100px -50px, rgba(176,141,87,0.10) 0%, transparent 65%),
        linear-gradient(175deg, rgba(14,34,72,0.60) 0%, rgba(4,10,22,0.88) 100%);
}}
.arc1 {{
    position:absolute; bottom:-320px; left:50%; transform:translateX(-50%); z-index:2;
    width:900px; height:900px; border-radius:50%;
    border:1px solid rgba(38,119,136,0.10);
}}
.arc2 {{
    position:absolute; bottom:-150px; left:50%; transform:translateX(-50%); z-index:2;
    width:600px; height:600px; border-radius:50%;
    border:1px solid rgba(176,141,87,0.10);
}}
.arc3 {{
    position:absolute; bottom:30px; left:50%; transform:translateX(-50%); z-index:2;
    width:340px; height:340px; border-radius:50%;
    border:1px solid rgba(38,119,136,0.08);
}}
.filete {{
    position:absolute; top:{ST}px; left:{SL}px;
    width:5px; height:450px;
    background:linear-gradient(to bottom, {DOURADO}, rgba(176,141,87,0.08));
    border-radius:3px; z-index:50;
}}
.label {{
    position:absolute; top:{ST}px; left:{SL+22}px;
    font-family:'Inter'; font-size:20px; font-weight:500;
    color:{DOURADO}; letter-spacing:0.14em; text-transform:uppercase; z-index:50;
}}
.cta {{
    position:absolute; top:{ST+44}px; left:{SL+22}px; right:{SR}px; z-index:50;
    font-family:'EBGaramond'; font-size:110px; font-weight:800;
    line-height:1.01; letter-spacing:-0.025em; color:#fff;
}}
.acc {{ color:{DOURADO}; font-style:italic;
    text-shadow:0 0 50px rgba(176,141,87,0.40); }}
.sub {{
    position:absolute; top:{ST+355}px; left:{SL+22}px; right:{SR+10}px; z-index:50;
    font-family:'Inter'; font-size:32px; font-weight:300;
    color:rgba(227,230,235,0.68); line-height:1.55;
}}
.handle-cta {{
    position:absolute; top:{ST+515}px; left:{SL+22}px; z-index:50;
    font-family:'Inter'; font-size:28px; font-weight:500;
    color:{TEAL}; letter-spacing:0.04em;
}}
.sep {{
    position:absolute; bottom:{SB+100}px; left:{SL}px;
    width:100%; height:1px; z-index:50;
    background:linear-gradient(to right, rgba(176,141,87,0.35), transparent 50%);
}}
.brand-cta {{
    position:absolute; bottom:{SB+52}px; left:{SL+22}px; z-index:50;
    font-family:'EBGaramond'; font-size:44px; font-weight:600;
    color:rgba(227,230,235,0.60); letter-spacing:0.01em;
}}
.brand-cta span {{ color:{DOURADO}; }}
</style></head><body><div class='slide'>
<div class='atmos'></div>
<div class='arc1'></div><div class='arc2'></div><div class='arc3'></div>
<div class='dots-pattern'></div>
<div class='filete'></div>
<div class='label'>{label_txt}</div>
<div class='cta'>{cta_before}<span class='acc'>{cta_accent}</span>{cta_after}</div>
<div class='sub'>{subtexto}</div>
<div class='handle-cta'>{handle}</div>
<div class='sep'></div>
<div class='brand-cta'>{brand_first} <span>{brand_rest}</span></div>
<div class='counter'>{n} / 8</div>
<div class='dots-nav'>{nav(n)}</div>
<div class='noise'></div>
</div></body></html>"""


# ─── Dispatcher ──────────────────────────────────────────────────────────────
BUILDERS = {
    "capa":         build_capa,
    "corpo":        build_corpo,
    "cards":        build_cards,
    "hero_num":     build_hero_num,
    "corpo_claro":  build_corpo_claro,
    "checklist":    build_checklist,
    "citacao":      build_citacao,
    "cta":          build_cta,
}

def build_slide(s, n, photo_b64):
    tipo = safe(s, "tipo")
    fn   = BUILDERS.get(tipo)
    if fn is None:
        raise ValueError(f"tipo desconhecido: '{tipo}' (slide {n})")
    if tipo == "capa":
        return fn(s, n, photo_b64)
    return fn(s, n)


# ─── Render ───────────────────────────────────────────────────────────────────
def render(html, path):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H})
        page.set_content(html, wait_until="networkidle")
        page.wait_for_timeout(1200)
        page.screenshot(path=str(path), clip={"x": 0, "y": 0, "width": W, "height": H})
        browser.close()
    kb = Path(path).stat().st_size // 1024
    return kb


# ─── Nomes dos arquivos por tipo ──────────────────────────────────────────────
TIPO_SLUG = {
    "capa":        "capa",
    "corpo":       "corpo",
    "cards":       "cards",
    "hero_num":    "hero_num",
    "corpo_claro": "corpo_claro",
    "checklist":   "checklist",
    "citacao":     "citacao",
    "cta":         "cta",
}

# ─── Main ─────────────────────────────────────────────────────────────────────
def main():
    if len(sys.argv) < 3:
        print("Uso: python generate_slides.py <input_json> <output_dir>")
        sys.exit(1)

    input_json = sys.argv[1]
    output_dir = Path(sys.argv[2])
    output_dir.mkdir(parents=True, exist_ok=True)

    # Carrega JSON
    with open(input_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    post_slug = safe(data, "post_slug", "carrossel")
    slides    = data.get("slides", [])

    # Foto de capa
    cover_path = safe(data, "cover_photo_path")
    if cover_path:
        cover_abs = SCRIPT_DIR / cover_path if not Path(cover_path).is_absolute() else Path(cover_path)
    else:
        cover_abs = None

    if cover_abs and cover_abs.exists():
        photo_b64 = b64_img(str(cover_abs))
    else:
        if cover_path:
            print(f"  [aviso] cover_photo_path não encontrado: {cover_path}")
            print(f"          usando foto padrão.")
        if DEFAULT_PHOTO.exists():
            photo_b64 = b64_img(str(DEFAULT_PHOTO))
        else:
            print(f"  [erro] Foto padrão não encontrada: {DEFAULT_PHOTO}")
            print(f"         Coloque uma foto em fotos/cover.jpg ou atualize config.json.")
            sys.exit(1)

    # Carrega assets globais
    global _GARAMOND, _INTER, _NOISE, _DOTS_GRID
    _GARAMOND  = b64_font(str(FONT_HEADLINE))
    _INTER     = b64_font(str(FONT_BODY))
    _NOISE     = noise_b64()
    _DOTS_GRID = dots_grid_b64()

    print(f"Renderizando {len(slides)} slides...\n")

    for s in slides:
        n        = s.get("n", slides.index(s) + 1)
        tipo     = safe(s, "tipo", "corpo")
        slug     = TIPO_SLUG.get(tipo, tipo)
        filename = f"slide_{n:02d}_{slug}.png"
        out_path = output_dir / filename

        print(f"  {filename}...", end="", flush=True)
        try:
            html = build_slide(s, n, photo_b64)
            kb   = render(html, out_path)
            print(f"     OK ({kb}KB)")
        except Exception as e:
            print(f"     ERRO: {e}")

    print(f"\nSlides salvos em: {output_dir}")


if __name__ == "__main__":
    main()
