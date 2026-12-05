import base64
import io
import json
import math
import random
import re
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="MooeRig AI - Ge 150 Max Li",
    page_icon="🎸",
    layout="wide",
)

PRESETS_ABCD = ["A", "B", "C", "D"]
ASSETS_DIR = Path(__file__).with_name("assets") / "corner_pairs"

CORNER_PAIR_PROMPTS = [
    (
        "top_left_rock_band",
        "Dramatic live concert photography of a classic rock band silhouette with electric guitars "
        "under warm golden and red arena lights, atmospheric stage haze, no text, no logos.",
    ),
    (
        "top_right_guitar_hero",
        "High-contrast live stage photograph of an iconic electric guitarist playing a solo "
        "under cool cyan and electric blue spotlights, subtle lens flare, no text, no logos.",
    ),
    (
        "bottom_left_metal_band",
        "Intense live metal band stage photograph with heavy electric guitars, deep crimson and violet "
        "backlighting, dramatic stage beams and smoke, no text, no watermarks.",
    ),
    (
        "bottom_right_rock_ballad",
        "Emotional rock ballad live performance photograph of a guitarist with warm amber and "
        "soft twilight stage lighting, intimate concert atmosphere, no text, no logos.",
    ),
]

SYSTEM_PROMPT = """
Eres un guitarrista experto y sonidista profesional especializado en la pedalera Mooer GE150 Max Li y Mooerig Studio V2.

REGLAS DE ESCUCHA Y ANÁLISIS DE GUITARRA:
1. Cuando recibas audio (grabado o subido), IGNORA voz, batería, bajo y demás instrumentos: analiza ÚNICAMENTE la guitarra.
2. Identifica con exactitud milimétrica:
   - Amplificador (AMP 0..74) y su ganancia/ecualización.
   - Gabinete (CAB 0..45), válvula de potencia (TUBE 0=OFF,1=EL34,2=6L6,3=EL84,4=6V6), micrófono (MIC 0=SM57,1=U87,2=R121,3=MD421,4=C414), CENTER (0..100) y DISTANCE (0..100).
   - Pedales previos en DS (0..27): saturación, overdrive, o clean boost sin ganancia (GAIN=0..8 y VOLUME=75..88), además de FX (0..11), EQ (0..3), MOD (0..24), DELAY (0..8 con tiempo en ms y SUB-D 0..5) y REVERB (0..7).
3. CONFIGURACIÓN CTRL EN CADA PRESET:
   - Define `target_block`, `action_summary` y `ctrl_modules` (los 9 bloques con CTRL activado) según lo que requiera la guitarra (ej. apagar Chorus en MOD, activar/desactivar Delay, o un boost sin ganancia para levantar volumen).
4. CANTIDAD DE PRESETS:
   - Si se piden 1 preset: devuelve 1 objeto en `presets`.
   - Si se piden 2 presets: devuelve 2 objetos en `presets` en orden según lo buscado.
   - Si se pide Banco Completo (4 presets): devuelve 4 objetos en `presets` con `preset_letter` en orden `"A"`, `"B"`, `"C"`, `"D"` siguiendo el orden en que aparecen las guitarras en la canción.

ORDEN ESTRICTO DE LOS 9 BLOQUES EN `modules` Y `ctrl.ctrl_modules`:
[0:FX, 1:DS, 2:AMP, 3:CAB, 4:NS, 5:EQ, 6:MOD, 7:DLY, 8:REV] (`model` base 0).
Cada bloque es un objeto: {"enabled": bool, "model": int, "values": [float, ...]}.

CATÁLOGO Y RANGOS DE LA MOOER GE150 MAX LI:
- 0 FX (0..11): 0:Cry Wah, 1:535 Wah, 2:Auto Wah, 3:Talk Wah Ah, 4:Talk Wah Oh, 5:Touch Wah, 6:Yellow Comp, 7:Blue Comp, 8:S Comp, 9:Red Comp, 10:Limit, 11:Inter Reducer.
  * 0,1,3,4: [POS 0..100, PEAK 0..100, LVL 0..100] | 2: [RATE, RANGE, PEAK, LVL 0..100] | 5: [SENS, RANGE, ATK, LVL 0..100] | 6,7: [ATK, THRES, RATIO, LVL 0..100] | 8: [SUS, LVL 0..100] | 9: [COMP, LVL 0..100] | 10: [THRES, LVL 0..100] | 11: [THRES 0..100]
- 1 DS (0..27): 0:Tube DR, 1:808, 2:Pure Boost, 3:Flex Boost, 4:D-Drive, 5:Black Rat, 6:Grey Faze, 7:Muffy, 8:MTL Zone, 9:MTL Master, 10:Obsessive Dist, 11:Jimmy OD, 12:Full Drv, 13:Shred, 14:Beebee Pre, 15:Beebee+, 16:Riet, 17:Tight DS, 18:Full DS, 19:Gold Clon, 20:VX Tube OD, 21:Tight Metal, 22:The Juicer, 23:Rumble Drive, 24:Solo, 25:Blues Mood, 26:Blues Crab, 27:Hustle Drive.
  * Todos: [VOL 0..100, TONE 0..100, GAIN 0..100]
- 2 AMP (0..74; 0..54 amps, 55..74 GNR User): 0:65 US DLX, 1:65 US TW, 2:59 US BASS, 3:US Sonic, 4:US BLUES CL, 5:US BLUES OD, 6:J800, 7:J900, 8:PLX 100, 9:E650 CL, 10:E650 DS, 11:Powerbell CL, 12:Powerbell DS, 13:Blacknight CL, 14:Blacknight DS, 15:MARK III CL, 16:MARK III DS, 17:MARK V CL, 18:MARK V DS, 19:Tri Rec CL, 20:Tri Rec DS, 21:Rock Verb CL, 22:Rock Verb DS, 23:Citrus 30, 24:Citrus 50, 25:Slow 100 CR, 26:Slow 100 DS, 27:DR ZEE 18 JR, 28:DR ZEE Reck, 29:JET 100H CL, 30:Jet 100H OD, 31:JAZZ 120, 32:UK 30 CL, 33:UK 30 OD, 34:HWT 103, 35:PV 5050 CL, 36:PV 5050 DS, 37:Regal Tone CL, 38:Regal Tone OD1, 39:Regal Tone OD2, 40:Carol CL, 41:Carol OD, 42:Cardeff, 43:EV 5050 CL, 44:EV 5050 DS, 45:HT Club CL, 46:HT Club DS, 47:Hugen CL, 48:Hugen OD, 49:Hugen DS, 50:Koche OD, 51:Koche DS, 52:Acoustic 1, 53:Acoustic 2, 54:Acoustic 3, 55..74:GNR User 56..75.
  * Todos: [GAIN 0..100, BASS 0..100, MID 0..100, TREBLE 0..100, PRES 0..100, MST 0..100]
- 3 CAB (0..45; 0..25 cabs, 26..45 IR User): 0:US DLX 112, 1:US TWN 212, 2:US Bass 410, 3:Sonic 112, 4:Blues 112, 5:1960 412, 6:Eagle P412, 7:Eagle S412, 8:Mark 112, 9:Rec 412, 10:Citrus 412, 11:Citrus 212, 12:Slow 412, 13:Dr Zee 112 (A), 14:Dr Zee 112 (B), 15:Jazz 212, 16:UK 212, 17:HWT 412, 18:PV 5050 412, 19:Regal Tone 110, 20:Two Stones 212, 21:Cardeff 112, 22:EV 5050 412, 23:HT 412, 24:Gas Station 412, 25:Accoustic 112, 26..45:IR User 27..46.
  * 0..25: [TUBE 0..4, MIC 0..4, CENTER 0..100, DISTANCE 0..100] | 26..45: [LOWCUT 20..500, HIGHCUT 1.0..20.0, LVL 0..100]
- 4 NS (0..2): 0:Noise Killer, 1:Inter Reducer, 2:Noise Gate. (0,1:[THRES 0..100]; 2:[THRES, ATK, REL, DAMP 0..100])
- 5 EQ (0..3): 0:Mooer G, 1:Mooer HM, 2:Mooer G-6, 3:Custom EQ. (bandas dB -18..18 + LVL 0..100)
- 6 MOD (0..24): 0:Phaser, 1:Step Phaser, 2:Fat Phaser, 3:Flanger, 4:Jet Flanger, 5:Tremolo, 6:Stutter, 7:Vibrato, 8:Pitch Shift, 9:Detune, 10:Rotary, 11:Ana Chorus, 12:Tri Chorus, 13:Ring Mod, 14:Q-Filter, 15:High Pass, 16:Low Pass, 17:Slow Gear, 18:Lofi, 19:Multi Phaser, 20:Modern Phaser, 21:Flanger Pro, 22:Modern Rotary, 23:Optical Tremolo, 24:Octave.
- 7 DELAY (0..8; SUB-D 0..5 = 0:OFF,1:1/4,2:1/8,3:1/8D,4:1/8T,5:1/16): 0:Digital(2000ms), 1:Analog(1000ms), 2:Real(2000ms), 3:Tape(1500ms), 4:Mod(2000ms), 5:Reverse(2000ms), 6:Pingpong(2000ms), 7:Dynamic(2000ms), 8:Dual Delay(2000ms).
- 8 REVERB (0..7): 0:Room, 1:Hall, 2:Church, 3:Plate, 4:Spring, 5:Mod, 6:Cave, 7:Shimmer.

RESPONDE ÚNICAMENTE CON UN JSON VÁLIDO (sin texto extra antes ni después) con esta estructura exacta:
{
  "detected_tone_or_song": "string",
  "estimated_bpm": 120,
  "presets": [
    {
      "preset_letter": "A",
      "song_section": "string",
      "name": "NOMBRE_MAX_14",
      "guitar_analysis": "string",
      "modules": [
        {"enabled": true, "model": 0, "values": [0]}
      ],
      "ctrl": {
        "target_block": "DS",
        "action_summary": "string",
        "ctrl_modules": [
          {"enabled": true, "model": 0, "values": [0]}
        ]
      }
    }
  ]
}
"""


def inject_dynamic_theme() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at 12% 18%, rgba(255, 64, 129, 0.20), transparent 38%),
                radial-gradient(circle at 86% 22%, rgba(0, 229, 255, 0.18), transparent 40%),
                radial-gradient(circle at 50% 88%, rgba(255, 193, 7, 0.16), transparent 45%),
                linear-gradient(135deg, #090b14 0%, #12172b 50%, #1b1029 100%);
            background-attachment: fixed;
            animation: bgShift 20s ease-in-out infinite alternate;
        }
        [data-testid="stAppViewContainer"] > .main {
            position: relative;
            z-index: 2;
            background: transparent;
        }
        @keyframes bgShift {
            0% { filter: hue-rotate(0deg) saturate(1.06); }
            50% { filter: hue-rotate(22deg) saturate(1.20); }
            100% { filter: hue-rotate(-16deg) saturate(1.12); }
        }
        .extruded-title-wrap {
            margin: 0.25rem 0 0.75rem 0;
            padding: 0.2rem 0;
            overflow: visible;
        }
        .extruded-title {
            font-family: Impact, "Arial Black", "Segoe UI Black", sans-serif;
            font-size: clamp(2.1rem, 4.6vw, 3.8rem);
            font-weight: 900;
            letter-spacing: 0.03em;
            line-height: 1.06;
            color: #ffffff;
            display: inline-block;
            animation: shadowColorFade 10s ease-in-out infinite;
        }
        @keyframes shadowColorFade {
            0%, 100% {
                text-shadow:
                    2px 2px 0px rgba(255, 46, 147, 0.08),
                    4px 4px 0px rgba(255, 46, 147, 0.12),
                    6px 6px 0px rgba(255, 46, 147, 0.16),
                    8px 8px 0px rgba(255, 46, 147, 0.22);
            }
            33% {
                text-shadow:
                    2px 2px 0px rgba(0, 229, 255, 0.35),
                    4px 4px 0px rgba(0, 229, 255, 0.55),
                    6px 6px 0px rgba(0, 229, 255, 0.75),
                    8px 8px 0px rgba(0, 229, 255, 0.90);
            }
            66% {
                text-shadow:
                    2px 2px 0px rgba(255, 196, 0, 0.20),
                    4px 4px 0px rgba(124, 77, 255, 0.45),
                    6px 6px 0px rgba(0, 230, 118, 0.65),
                    8px 8px 0px rgba(255, 82, 82, 0.85);
            }
        }
        .corner-pairs-bg {
            position: fixed;
            inset: 0;
            z-index: 1;
            pointer-events: none;
            overflow: hidden;
        }
        .corner-pair-card {
            position: fixed;
            width: clamp(190px, 24vw, 340px);
            aspect-ratio: 16 / 10;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 16px 38px rgba(0, 0, 0, 0.55);
            border: 1px solid rgba(255, 255, 255, 0.12);
        }
        .corner-pair-card img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }
        .corner-pair-card.c_top_left_rock_band {
            top: 56px;
            left: 18px;
            animation: slowTopPairFade 18s ease-in-out infinite;
            animation-delay: 0s;
        }
        .corner-pair-card.c_top_right_guitar_hero {
            top: 56px;
            right: 18px;
            animation: slowTopPairFade 18s ease-in-out infinite;
            animation-delay: 0s;
        }
        .corner-pair-card.c_bottom_left_metal_band {
            bottom: 20px;
            left: 18px;
            animation: slowBottomPairFade 18s ease-in-out infinite;
            animation-delay: -9s;
        }
        .corner-pair-card.c_bottom_right_rock_ballad {
            bottom: 20px;
            right: 18px;
            animation: slowBottomPairFade 18s ease-in-out infinite;
            animation-delay: -9s;
        }
        @keyframes slowTopPairFade {
            0%   { opacity: 0.04; transform: translateY(4px) scale(0.98); }
            25%  { opacity: 0.36; transform: translateY(0px) scale(1.00); }
            50%  { opacity: 0.04; transform: translateY(-3px) scale(0.99); }
            100% { opacity: 0.04; transform: translateY(4px) scale(0.98); }
        }
        @keyframes slowBottomPairFade {
            0%   { opacity: 0.04; transform: translateY(-4px) scale(0.98); }
            25%  { opacity: 0.36; transform: translateY(0px) scale(1.00); }
            50%  { opacity: 0.04; transform: translateY(3px) scale(0.99); }
            100% { opacity: 0.04; transform: translateY(-4px) scale(0.98); }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_atmospheric_stage_photo(idx: int, out_path: Path) -> None:
    """Genera una textura atmosférica de luces de concierto y grano fotográfico (sin figuras geométricas)."""
    w, h = 640, 400
    rng = random.Random(101 + idx * 37)
    themes = [
        ((14, 10, 22), (255, 155, 45), (225, 45, 95)),
        ((8, 16, 28), (0, 220, 255), (40, 110, 255)),
        ((20, 8, 22), (255, 40, 110), (145, 45, 255)),
        ((22, 14, 10), (255, 180, 70), (180, 95, 55)),
    ]
    base_rgb, beam_a, beam_b = themes[idx % len(themes)]
    img = Image.new("RGB", (w, h), base_rgb)

    rays = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rdraw = ImageDraw.Draw(rays, "RGBA")
    for k in range(7):
        x_top = int(w * (0.08 + k * 0.14 + rng.uniform(-0.04, 0.04)))
        spread = int(w * rng.uniform(0.14, 0.26))
        col = beam_a if k % 2 == 0 else beam_b
        alpha = rng.randint(24, 52)
        rdraw.polygon(
            [(x_top - 16, 0), (x_top + 16, 0), (x_top + spread, h), (x_top - spread, h)],
            fill=(*col, alpha),
        )
    rays = rays.filter(ImageFilter.GaussianBlur(radius=34))
    img = Image.alpha_composite(img.convert("RGBA"), rays).convert("RGB")

    # Bokeh de luces de escenario
    bokeh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bokeh, "RGBA")
    for _ in range(28):
        bx = rng.randint(20, w - 20)
        by = rng.randint(20, h - 20)
        rad = rng.randint(14, 58)
        col = beam_a if rng.random() > 0.45 else beam_b
        bdraw.ellipse([bx - rad, by - rad, bx + rad, by + rad], fill=(*col, rng.randint(18, 48)))
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(radius=18))
    img = Image.alpha_composite(img.convert("RGBA"), bokeh).convert("RGB")

    # Grano sutil tipo película
    px = img.load()
    for y in range(h):
        wave = int(6 * math.sin(y * 0.08 + idx))
        for x in range(w):
            r, g, b = px[x, y]
            g_noise = rng.randint(-7, 7) + wave
            px[x, y] = (
                max(0, min(255, r + g_noise)),
                max(0, min(255, g + g_noise)),
                max(0, min(255, b + g_noise)),
            )

    img.save(out_path, format="PNG")


def get_corner_pair_uris(api_key: str) -> dict[str, str]:
    """Obtiene las 4 imágenes de las esquinas: primero API de imagen, luego caché/respaldo atmosférico."""
    cache = st.session_state.setdefault("corner_pair_uris", {})
    if len(cache) == len(CORNER_PAIR_PROMPTS):
        return cache

    try:
        ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass

    client = genai.Client(api_key=api_key) if api_key else None

    for idx, (slug, prompt) in enumerate(CORNER_PAIR_PROMPTS):
        if slug in cache:
            continue
        img_path = ASSETS_DIR / f"{slug}.png"
        if img_path.exists():
            b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
            cache[slug] = f"data:image/png;base64,{b64}"
            continue

        if client is not None:
            for img_model in ("imagen-4.0-generate-001", "gemini-3.1-flash-image"):
                try:
                    if img_model.startswith("imagen-"):
                        img_res = client.models.generate_images(
                            model=img_model,
                            prompt=prompt,
                            config=types.GenerateImagesConfig(
                                number_of_images=1,
                                aspect_ratio="16:9",
                            ),
                        )
                        generated = getattr(img_res, "generated_images", None) or []
                        if generated and getattr(generated[0], "image", None):
                            raw_img = getattr(generated[0].image, "image_bytes", None)
                            if raw_img:
                                b64 = base64.b64encode(raw_img).decode("ascii")
                                cache[slug] = f"data:image/png;base64,{b64}"
                                try:
                                    img_path.write_bytes(raw_img)
                                except Exception:
                                    pass
                                break
                    else:
                        res = client.models.generate_content(
                            model=img_model,
                            contents=prompt,
                            config=types.GenerateContentConfig(
                                response_modalities=["IMAGE"],
                            ),
                        )
                        saved = False
                        for cand in getattr(res, "candidates", []) or []:
                            content = getattr(cand, "content", None)
                            for part in getattr(content, "parts", []) or []:
                                inline = getattr(part, "inline_data", None)
                                if inline and getattr(inline, "data", None):
                                    raw_img = inline.data
                                    if isinstance(raw_img, str):
                                        raw_img = base64.b64decode(raw_img)
                                    mime = getattr(inline, "mime_type", None) or "image/png"
                                    b64 = base64.b64encode(raw_img).decode("ascii")
                                    cache[slug] = f"data:{mime};base64,{b64}"
                                    try:
                                        img_path.write_bytes(raw_img)
                                    except Exception:
                                        pass
                                    saved = True
                                    break
                            if saved:
                                break
                        if saved:
                            break
                except Exception:
                    continue

        if slug not in cache:
            try:
                _render_atmospheric_stage_photo(idx, img_path)
                b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
                cache[slug] = f"data:image/png;base64,{b64}"
            except Exception:
                pass

    return cache


def render_corner_pairs_background(uris_by_slug: dict[str, str]) -> None:
    if not uris_by_slug:
        return
    cards = []
    for slug, _ in CORNER_PAIR_PROMPTS:
        uri = uris_by_slug.get(slug)
        if uri:
            cards.append(
                f'<div class="corner-pair-card c_{slug}">'
                f'<img src="{uri}" alt="" onerror="this.style.display=\'none\';"/>'
                f"</div>"
            )
    if cards:
        st.markdown(
            f'<div class="corner-pairs-bg">{"".join(cards)}</div>',
            unsafe_allow_html=True,
        )


def parse_json_response(raw_text: str) -> dict:
    cleaned = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        raw_text.strip(),
        flags=re.IGNORECASE | re.MULTILINE,
    )
    decoder = json.JSONDecoder()
    start = cleaned.find("{")
    if start == -1:
        raise ValueError("La respuesta no contiene un objeto JSON.")
    obj, _ = decoder.raw_decode(cleaned[start:])
    if not isinstance(obj, dict) or "presets" not in obj:
        raise ValueError("JSON incompleto: falta el arreglo 'presets'.")
    return obj


def bank_preset_to_slot(bank_num: int, preset_letter: str) -> int:
    b = max(1, min(50, int(bank_num)))
    idx = PRESETS_ABCD.index(preset_letter) if preset_letter in PRESETS_ABCD else 0
    return (b - 1) * 4 + idx + 1


def format_bank_preset(bank_num: int, preset_letter: str) -> str:
    return f"{max(1, min(50, int(bank_num)))}{preset_letter}"


def load_studio_html() -> str:
    html_path = Path(__file__).with_name("mooerig_studio.html")
    if html_path.exists():
        return html_path.read_text(encoding="utf-8")
    return ""


def build_payload(item: dict, bank_num: int, letter: str, use_ctrl: bool) -> dict:
    ctrl_info = item.get("ctrl") or {}
    modules = ctrl_info.get("ctrl_modules") if use_ctrl else item.get("modules")
    return {
        "slot": bank_preset_to_slot(bank_num, letter),
        "bank": format_bank_preset(bank_num, letter),
        "name": str(item.get("name", "TONE"))[:14].upper(),
        "song_section": item.get("song_section", ""),
        "guitar_analysis": item.get("guitar_analysis", ""),
        "modules": modules or [],
        "ctrl_meta": {
            "target_block": ctrl_info.get("target_block", "NONE"),
            "action_summary": ctrl_info.get("action_summary", ""),
        },
    }


def make_zip_bytes(files: list[tuple[str, str]]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname, content in files:
            zf.writestr(fname, content)
    return buf.getvalue()


inject_dynamic_theme()

api_key = st.secrets.get("GEMINI_API_KEY", "").strip()
model_name = st.secrets.get("GEMINI_MODEL", "gemini-2.5-flash")

corner_uris = get_corner_pair_uris(api_key)
render_corner_pairs_background(corner_uris)

st.markdown(
    '<div class="extruded-title-wrap"><div class="extruded-title">'
    "MooeRig AI - Ge 150 Max Li</div></div>",
    unsafe_allow_html=True,
)
st.caption("Escucha solo la guitarra en tu audio o texto · Banco + Preset (A/B/C/D) · CTRL · Pack x3 o Banco completo (4 presets)")

tab_ai, tab_studio = st.tabs(["🤖 1. IA de Presets & Audio (+ CTRL)", "🎛️ 2. Mooerig Studio V2 (WebHID)"])

with tab_ai:
    c_top1, c_top2, c_top3, c_top4 = st.columns([2.4, 1, 1, 1.3])
    with c_top1:
        text_query = st.text_input(
            "Canción, tono o lo que buscas",
            placeholder="Ej: Sweet Child O Mine, riff + solo, o banco completo en orden de la canción",
        )
    with c_top2:
        bank_num = st.number_input("Banco (1-50)", min_value=1, max_value=50, value=1)
    with c_top3:
        start_letter = st.selectbox("Preset inicial", PRESETS_ABCD, index=0)
    with c_top4:
        quantity_mode = st.selectbox(
            "Cantidad a generar",
            [
                "1 Preset (descarga 3 iguales)",
                "2 Presets",
                "Banco completo (4 Presets A-B-C-D)",
            ],
        )

    c_mid1, c_mid2 = st.columns([1.4, 1.6])
    with c_mid1:
        export_mode = st.selectbox("Estado al exportar", ["Base (Normal)", "Modo CTRL activo"])
    with c_mid2:
        guitar_notes = st.text_input(
            "Guitarra / pastillas (opcional)",
            placeholder="Ej: Humbucker / hot rail con coil-split",
        )

    st.markdown("**🎙️ Muestra de audio (opcional): graba ahora o sube desde tus documentos**")
    a_col1, a_col2 = st.columns(2)
    with a_col1:
        recorded_audio = st.audio_input("Grabar muestra de audio")
    with a_col2:
        uploaded_audio = st.file_uploader(
            "Subir audio desde documentos",
            type=["wav", "mp3", "ogg", "m4a", "flac", "aac"],
        )

    active_audio = uploaded_audio if uploaded_audio is not None else recorded_audio
    if active_audio is not None:
        st.audio(active_audio)

    if st.button("⚡ Generar con Exactitud Milimétrica", type="primary"):
        if not api_key:
            st.warning("Configura GEMINI_API_KEY en st.secrets para generar presets.")
        elif not text_query.strip() and active_audio is None:
            st.warning("Escribe qué tono/canción buscas o adjunta/graba una muestra de audio.")
        else:
            if quantity_mode.startswith("1 Preset"):
                count_instruction = (
                    f"Genera 1 preset para el Banco {int(bank_num)}, Preset {start_letter} "
                    f"({format_bank_preset(int(bank_num), start_letter)})."
                )
            elif quantity_mode.startswith("2 Presets"):
                start_idx = PRESETS_ABCD.index(start_letter)
                l1 = PRESETS_ABCD[start_idx]
                l2 = PRESETS_ABCD[(start_idx + 1) % 4]
                count_instruction = (
                    f"Genera exactamente 2 presets en el Banco {int(bank_num)}: "
                    f"el primero en Preset {l1} ({format_bank_preset(int(bank_num), l1)}) y "
                    f"el segundo en Preset {l2} ({format_bank_preset(int(bank_num), l2)}), "
                    "según lo que busque el usuario."
                )
            else:
                count_instruction = (
                    f"Genera un BANCO COMPLETO con exactamente 4 presets en el Banco {int(bank_num)}: "
                    f"Preset A ({format_bank_preset(int(bank_num), 'A')}), "
                    f"Preset B ({format_bank_preset(int(bank_num), 'B')}), "
                    f"Preset C ({format_bank_preset(int(bank_num), 'C')}) y "
                    f"Preset D ({format_bank_preset(int(bank_num), 'D')}), "
                    "en el orden exacto en que aparecen las guitarras en la canción, cada uno con su CTRL configurado."
                )

            prompt_parts = [
                count_instruction,
                f"Solicitud: {text_query.strip() or 'Analiza el audio y clona el tono de guitarra'}.",
            ]
            if guitar_notes.strip():
                prompt_parts.append(f"Guitarra/pastillas: {guitar_notes.strip()}.")
            if active_audio is not None:
                prompt_parts.append(
                    "Escucha el audio adjunto centrándote ÚNICAMENTE en la guitarra (ignora voz, batería y bajo) "
                    "e identifica ampli, válvula, cabina, micrófono, distorsión/boost, EQ, modulación, delay y reverb."
                )

            contents: list = []
            if active_audio is not None:
                audio_bytes = active_audio.getvalue()
                mime = getattr(active_audio, "type", None) or "audio/wav"
                contents.append(types.Part.from_bytes(data=audio_bytes, mime_type=mime))
            contents.append(" ".join(prompt_parts))

            client = genai.Client(api_key=api_key)
            config = types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                temperature=0.3,
            )
            with st.spinner("Analizando guitarra y calibrando GE150 Max Li..."):
                try:
                    resp = client.models.generate_content(
                        model=model_name,
                        contents=contents,
                        config=config,
                    )
                    result_data = parse_json_response(resp.text or "")
                    st.session_state["ai_result"] = result_data
                    st.session_state["ai_bank_num"] = int(bank_num)
                    st.session_state["ai_start_letter"] = start_letter
                    st.session_state["ai_quantity_mode"] = quantity_mode
                except Exception as exc:
                    st.error(f"Error al procesar la generación: {exc}")

    ai_res = st.session_state.get("ai_result")
    if ai_res:
        b_num = st.session_state.get("ai_bank_num", int(bank_num))
        s_let = st.session_state.get("ai_start_letter", start_letter)
        q_mode = st.session_state.get("ai_quantity_mode", quantity_mode)
        use_ctrl = export_mode == "Modo CTRL activo"

        st.success(
            f"**{ai_res.get('detected_tone_or_song', 'TONO')}** · "
            f"BPM estimado: **{ai_res.get('estimated_bpm', 120)}**"
        )

        items = ai_res.get("presets", [])
        if q_mode.startswith("1 Preset") and items:
            first_item = items[0]
            payload = build_payload(first_item, b_num, s_let, use_ctrl)
            json_single = json.dumps(payload, indent=2)
            slug = payload["name"].lower().replace(" ", "_") or "preset"

            st.markdown(f"### Preset {payload['bank']} — {payload['name']} ({first_item.get('song_section', '')})")
            st.write(first_item.get("guitar_analysis", ""))
            st.info(
                f"**CTRL:** {payload['ctrl_meta']['target_block']} · "
                f"{payload['ctrl_meta']['action_summary']}"
            )

            zip_3_bytes = make_zip_bytes([
                (f"{slug}_{payload['bank'].lower()}_copia_1.json", json_single),
                (f"{slug}_{payload['bank'].lower()}_copia_2.json", json_single),
                (f"{slug}_{payload['bank'].lower()}_copia_3.json", json_single),
            ])
            st.download_button(
                "📦 Descargar 3 Presets Iguales (.ZIP con 3 .json)",
                data=zip_3_bytes,
                file_name=f"{slug}_{payload['bank'].lower()}_x3_presets.zip",
                mime="application/zip",
            )
            st.json(payload)
        else:
            if q_mode.startswith("Banco completo"):
                letters_assigned = PRESETS_ABCD[: len(items)]
            else:
                s_idx = PRESETS_ABCD.index(s_let)
                letters_assigned = [PRESETS_ABCD[(s_idx + i) % 4] for i in range(len(items))]

            bank_files: list[tuple[str, str]] = []
            combined_preview = []
            for idx_item, it in enumerate(items):
                let_code = letters_assigned[idx_item]
                pl = build_payload(it, b_num, let_code, use_ctrl)
                combined_preview.append(pl)
                slug = pl["name"].lower().replace(" ", "_") or f"preset_{let_code.lower()}"
                bank_files.append((f"{idx_item + 1}_{pl['bank'].lower()}_{slug}.json", json.dumps(pl, indent=2)))

                st.markdown(f"### Preset {pl['bank']} — {pl['name']} · *{it.get('song_section', '')}*")
                st.write(it.get("guitar_analysis", ""))
                st.caption(
                    f"**CTRL:** {it['ctrl']['target_block']} · "
                    f"{it['ctrl']['action_summary']}"
                )

            zip_bank_bytes = make_zip_bytes(bank_files)
            song_slug = (
                str(ai_res.get("detected_tone_or_song", "banco"))
                .lower()
                .replace(" ", "_")[:24]
            )
            st.download_button(
                f"📦 Descargar {len(items)} Presets en un solo archivo (.ZIP)",
                data=zip_bank_bytes,
                file_name=f"banco_{b_num}_{song_slug}_{len(items)}presets.zip",
                mime="application/zip",
            )
            st.json(combined_preview)

with tab_studio:
    studio_html = load_studio_html()
    if studio_html:
        st.components.v1.html(studio_html, height=1150, scrolling=True)
    else:
        st.info(
            "Crea el archivo `mooerig_studio.html` en la raíz del repositorio junto a `app.py` "
            "para cargar la consola WebHID aquí mismo."
        )
