import io
import json
import math
import os
import random
import re
import struct
import wave
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="MoooRig AI - Ge 150 Max Li", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:ital,wght@0,700;1,700&family=Syne:wght@800&display=swap');

@keyframes ledTrailCycle {
    0% {
        text-shadow:
            0 0 10px rgba(56, 189, 248, 0.85),
            6px 5px 18px rgba(56, 189, 248, 0.65),
            12px 9px 28px rgba(192, 132, 252, 0.25);
        transform: translateX(0px);
    }
    25% {
        text-shadow:
            0 0 12px rgba(192, 132, 252, 0.85),
            -6px 6px 20px rgba(192, 132, 252, 0.70),
            -12px 10px 30px rgba(45, 212, 191, 0.28);
        transform: translateX(2px);
    }
    50% {
        text-shadow:
            0 0 12px rgba(45, 212, 191, 0.85),
            7px -4px 20px rgba(45, 212, 191, 0.68),
            14px -7px 30px rgba(163, 230, 53, 0.25);
        transform: translateX(0px);
    }
    75% {
        text-shadow:
            0 0 12px rgba(163, 230, 53, 0.85),
            -6px -5px 20px rgba(163, 230, 53, 0.68),
            -12px -9px 30px rgba(250, 204, 21, 0.25);
        transform: translateX(-2px);
    }
    100% {
        text-shadow:
            0 0 10px rgba(56, 189, 248, 0.85),
            6px 5px 18px rgba(56, 189, 248, 0.65),
            12px 9px 28px rgba(192, 132, 252, 0.25);
        transform: translateX(0px);
    }
}

@keyframes ledButtonGlow {
    0% {
        box-shadow:
            0 0 14px rgba(56, 189, 248, 0.55),
            0 0 26px rgba(192, 132, 252, 0.28);
        border-color: rgba(56, 189, 248, 0.85);
    }
    33% {
        box-shadow:
            0 0 16px rgba(45, 212, 191, 0.65),
            0 0 28px rgba(163, 230, 53, 0.32);
        border-color: rgba(45, 212, 191, 0.88);
    }
    66% {
        box-shadow:
            0 0 16px rgba(192, 132, 252, 0.65),
            0 0 28px rgba(56, 189, 248, 0.35);
        border-color: rgba(192, 132, 252, 0.88);
    }
    100% {
        box-shadow:
            0 0 14px rgba(56, 189, 248, 0.55),
            0 0 26px rgba(192, 132, 252, 0.28);
        border-color: rgba(56, 189, 248, 0.85);
    }
}

@keyframes lavaLampFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.stApp {
    background: radial-gradient(circle at 18% 20%, rgba(168, 85, 247, 0.22), transparent 38%),
                radial-gradient(circle at 82% 25%, rgba(56, 189, 248, 0.18), transparent 40%),
                #0b0f19;
}

.hero-title {
    font-family: 'Syne', 'Chakra Petch', sans-serif;
    font-size: 3.45rem;
    font-weight: 800;
    line-height: 1.05;
    letter-spacing: 0.01em;
    color: #f8fafc;
    margin-bottom: 0.35rem;
    animation: ledTrailCycle 7.5s ease-in-out infinite;
}

.hero-sub {
    color: #94a3b8;
    font-size: 0.94rem;
    margin-bottom: 1.2rem;
}

.led-section-heading { display: inline-block; margin-bottom: 10px; }
.led-section-text {
    font-family: 'Chakra Petch', sans-serif;
    font-size: 1.02rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    color: #e2e8f0;
}

.lava-bar {
    height: 4px;
    width: 100%;
    margin-top: 4px;
    border-radius: 999px;
    background: linear-gradient(90deg, #38bdf8, #c084fc, #2dd4bf, #a3e635, #38bdf8);
    background-size: 260% 260%;
    animation: lavaLampFlow 6s ease-in-out infinite;
    box-shadow: 0 0 10px rgba(56, 189, 248, 0.45);
}

div.stButton > button[kind="primary"] {
    font-family: 'Syne', 'Chakra Petch', sans-serif !important;
    font-size: 1.05rem !important;
    font-weight: 800 !important;
    letter-spacing: 0.03em !important;
    padding: 0.65rem 1.4rem !important;
    color: #06101d !important;
    background: linear-gradient(120deg, #7dd3fc 0%, #5eead4 50%, #d8b4fe 100%) !important;
    border: 1.5px solid rgba(56, 189, 248, 0.85) !important;
    border-radius: 12px !important;
    animation: ledButtonGlow 5.5s ease-in-out infinite !important;
    transition: transform 0.16s ease, filter 0.16s ease !important;
}

div.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) scale(1.015) !important;
    filter: brightness(1.08) !important;
}

div[data-testid="stSlider"] > div > div > div > div {
    background: linear-gradient(90deg, #38bdf8 0%, #2dd4bf 50%, #c084fc 100%) !important;
    height: 8px !important;
    border-radius: 999px !important;
}
div[data-testid="stSlider"] [role="slider"] {
    background-color: #f8fafc !important;
    border: 3px solid #38bdf8 !important;
    width: 20px !important;
    height: 20px !important;
    box-shadow: 0 0 12px rgba(56, 189, 248, 0.8) !important;
}
.pedal-status-box {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    padding: 10px 14px;
    border-radius: 12px;
    margin-bottom: 12px;
    font-size: 0.84rem;
    font-weight: 700;
}
.pedal-status-ok {
    background: rgba(34, 197, 94, 0.14);
    border: 1px solid rgba(74, 222, 128, 0.45);
    color: #86efac;
}
.pedal-status-off {
    background: rgba(239, 68, 68, 0.14);
    border: 1px solid rgba(248, 113, 113, 0.45);
    color: #fca5a5;
}
</style>
""", unsafe_allow_html=True)

MODULES_ORDER = ["FX", "DS", "AMP", "CAB", "NS", "EQ", "MOD", "DLY", "REV"]
CHANNELS = ["A", "B", "C", "D"]
MAX_BANK_PRESETS = 4

RANDOM_CATALOG = [
    ("Rock clásico estilo Led Zeppelin con pegada", "ZEPP ROCK", "crunch"),
    ("Hard rock ochentero tipo Van Halen con presencia", "VH HARD RK", "crunch"),
    ("Rock progresivo estilo Pink Floyd con espacialidad", "FLOYD PROG", "ambient"),
    ("Grunge noventero crudo estilo Alice in Chains", "GRUNGE RAW", "heavy"),
    ("Rock en español estilo Soda Stereo / Cerati", "SODA CLEAN", "clean"),
    ("Rock argentino tipo Spinetta / Charly con calidez", "SPINETTA", "blues"),
    ("Surf rock brillante con spring reverb", "SURF SPRNG", "surf"),
    ("Thrash metal agresivo estilo Metallica / Megadeth", "THRASH MTL", "heavy"),
    ("Metal melódico y solos estilo Avenged Sevenfold", "A7X METAL", "heavy"),
    ("Metal progresivo técnico estilo Dream Theater / Gojira", "PROG METAL", "djent"),
    ("Djent moderno y graves definidos estilo Periphery / Meshuggah", "DJENT CORE", "djent"),
    ("Doom / stoner metal pesado y denso", "STONER DOOM", "doom"),
    ("Texas blues eléctrico estilo Stevie Ray Vaughan", "SRV BLUES", "blues"),
    ("Blues rock moderno expresivo estilo John Mayer / Bonamassa", "BLUES ROCK", "blues"),
    ("Country / bluegrass limpio y ágil estilo Brad Paisley", "COUNTRY TW", "country"),
    ("Jazz tradicional cálido estilo Wes Montgomery / Jim Hall", "JAZZ WARM", "jazz"),
    ("Jazz fusión articulado estilo Guthrie Govan / Scott Henderson", "FUSION LD", "fusion"),
    ("Gypsy jazz manouche estilo Django Reinhardt", "GYPSY JAZZ", "acoustic"),
    ("Funk limpio percusivo estilo Nile Rodgers / Cory Wong", "FUNK GROOVE", "funk"),
    ("Neo-soul y R&B suave estilo Tom Misch / Mateus Asato", "NEOSOUL RB", "neosoul"),
    ("Reggae / ska limpio con offbeat y calidez", "REGGAE DUB", "reggae"),
    ("Shred y guitarra instrumental estilo Satriani / Vai", "SHRED LEAD", "lead"),
    ("Flamenco y acústica expresiva estilo Paco de Lucía", "FLAMENCO", "acoustic"),
    ("Fingerstyle moderno y folclor latinoamericano cálido", "FOLK LATAM", "acoustic"),
]

DYNAMIC_PLACEHOLDERS = [f"Ej: {item[0]}" for item in RANDOM_CATALOG]

if "placeholder_idx" not in st.session_state:
    st.session_state["placeholder_idx"] = random.randint(0, len(DYNAMIC_PLACEHOLDERS) - 1)
else:
    st.session_state["placeholder_idx"] = (st.session_state["placeholder_idx"] + 1) % len(DYNAMIC_PLACEHOLDERS)

if "generated_bank" not in st.session_state:
    st.session_state["generated_bank"] = None


@st.cache_data
def load_studio_html() -> str:
    for fname in ("mooerig.html", "mooerig_studio.html"):
        html_path = os.path.join(os.path.dirname(__file__), fname)
        if os.path.exists(html_path):
            with open(html_path, "r", encoding="utf-8") as f:
                return f.read()
    return ""


def bank_channel_to_slot(bank_num: int, channel_letter: str) -> int:
    b = max(1, min(50, int(bank_num)))
    ch_idx = CHANNELS.index(channel_letter) if channel_letter in CHANNELS else 0
    return (b - 1) * 4 + ch_idx + 1


def lava_title(text: str):
    st.markdown(
        f"""
        <div class="led-section-heading">
            <div class="led-section-text">{text}</div>
            <div class="lava-bar"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def estimate_wav_rms_db(audio_bytes: bytes):
    if not audio_bytes:
        return None
    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as wf:
            n_channels = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            n_frames = wf.getnframes()
            if n_frames <= 0 or sampwidth not in (1, 2):
                return None
            raw = wf.readframes(min(n_frames, wf.getframerate() * 8))
            if sampwidth == 2:
                count = len(raw) // 2
                samples = struct.unpack("<" + "h" * count, raw)
                peak_max = 32768.0
            else:
                samples = [b - 128 for b in raw]
                peak_max = 128.0
            if not samples:
                return None
            mono = samples[::n_channels] if n_channels > 1 else samples
            sq_sum = sum(float(s) * float(s) for s in mono)
            rms = math.sqrt(sq_sum / len(mono)) / peak_max
            db = -120.0 if rms <= 1e-6 else 20.0 * math.log10(rms)
            return round(db, 1)
    except Exception:
        return None


def clamp_val(v: float, lo: int = 0, hi: int = 100) -> int:
    return max(lo, min(hi, int(round(v))))


def detect_role_from_prompt(prompt_text: str, measured_db=None) -> str:
    txt = (prompt_text or "").lower()

    if any(k in txt for k in ["djent", "meshuggah", "periphery", "animals as leaders", "tesseract", "gojira"]):
        return "djent"
    if any(k in txt for k in ["doom", "stoner", "fuzz", "queens of the stone", "kyuss"]):
        return "doom"
    if any(k in txt for k in ["metal", "thrash", "avenged", "metallica", "megadeth", "slayer", "pantera", "dream theater", "opeth", "killswitch", "trivium"]):
        return "heavy"
    if any(k in txt for k in ["shred", "vai", "satriani", "malmsteen", "gilbert", "solo", "lead", "guthrie", "fusion", "fusión"]):
        return "fusion" if any(k in txt for k in ["fusion", "fusión", "guthrie", "henderson", "mclaughlin"]) else "lead"
    if any(k in txt for k in ["jazz", "bebop", "montgomery", "metheny", "bossa", "manouche", "django"]):
        return "jazz"
    if any(k in txt for k in ["neo-soul", "neosoul", "r&b", "tom misch", "mateus asato", "isaiah sharkey"]):
        return "neosoul"
    if any(k in txt for k in ["funk", "nile rodgers", "cory wong", "prince", "vulfpeck", "soul"]):
        return "funk"
    if any(k in txt for k in ["reggae", "ska", "dub"]):
        return "reggae"
    if any(k in txt for k in ["acust", "acúst", "flamenco", "paco", "clásica", "clasica", "fingerstyle", "bolero", "tango", "vallenato", "folclor"]):
        return "acoustic"
    if any(k in txt for k in ["country", "bluegrass", "brad paisley", "chet atkins", "folk"]):
        return "country"
    if any(k in txt for k in ["blues", "srv", "stevie ray", "mayer", "bonamassa", "clapton", "gary moore", "bb king"]):
        return "blues"
    if any(k in txt for k in ["surf", "dick dale"]):
        return "surf"
    if any(k in txt for k in ["ambient", "shimmer", "pink floyd", "radiohead"]):
        return "ambient"
    if any(k in txt for k in ["clean", "limpia", "limpio", "soda stereo", "cerati", "spinetta"]):
        return "clean"
    if any(k in txt for k in ["acdc", "ac/dc", "zeppelin", "van halen", "guns", "rock", "grunge", "nirvana", "crunch"]):
        return "crunch"

    if measured_db is not None:
        return "clean" if measured_db < -22.0 else "crunch"
    return "crunch"


def generate_preset_name(prompt_text: str, mode_hint: str = "TONE", role: str = None) -> str:
    txt = (prompt_text or "").strip().lower()
    clean_words = re.findall(r"[a-z0-9]+", txt)
    stop_words = {
        "de", "del", "la", "el", "los", "las", "un", "una", "con", "sin",
        "para", "por", "en", "y", "o", "que", "tono", "preset", "haz",
        "quiero", "tipo", "estilo", "cancion", "canción", "solo", "limpia",
        "fuerte", "volumen", "guitarra", "suave", "clasico", "clásico", "moderno"
    }
    meaningful = [w for w in clean_words if w not in stop_words]

    role_tags = {
        "acoustic": "ACOUSTIC",
        "country": "COUNTRY",
        "clean": "CLEAN",
        "ambient": "AMBIENT",
        "surf": "SURF",
        "jazz": "JAZZ",
        "fusion": "FUSION",
        "funk": "FUNK",
        "neosoul": "NEOSOUL",
        "reggae": "REGGAE",
        "blues": "BLUES",
        "crunch": "CRUNCH",
        "heavy": "METAL",
        "djent": "DJENT",
        "doom": "DOOM",
        "lead": "LEAD",
    }

    style_tag = mode_hint.upper() if (mode_hint and mode_hint != "TONE") else role_tags.get(role or "", "TONE")

    joined = "".join(clean_words)
    artist_map = [
        ("acdc", "ACDC"),
        ("avenged", "AVENGED"),
        ("zeppelin", "ZEPPELIN"),
        ("floyd", "FLOYD"),
        ("cerati", "CERATI"),
        ("soda", "SODA"),
        ("spinetta", "SPINETTA"),
        ("metallica", "METALLICA"),
        ("megadeth", "MEGADETH"),
        ("periphery", "PERIPHERY"),
        ("meshuggah", "MESHUGGAH"),
        ("gojira", "GOJIRA"),
        ("mayer", "MAYER"),
        ("srv", "SRV"),
        ("flamenco", "FLAMENCO"),
        ("vai", "VAI"),
        ("satriani", "SATRIANI"),
    ]
    artist_tag = None
    for key_str, label_str in artist_map:
        if key_str in joined or key_str in clean_words:
            artist_tag = label_str
            break
    if not artist_tag:
        artist_tag = meaningful[0].upper() if meaningful else "CUSTOM"

    candidate = f"{artist_tag} {style_tag}".strip()
    if len(candidate) > 14:
        artist_short = artist_tag[: max(3, 14 - len(style_tag) - 1)]
        candidate = f"{artist_short} {style_tag}".strip()
    return candidate[:14]


def apply_volume_balance(modules: list, role: str, target_balance: int, measured_db):
    delta = target_balance / 2.0
    audio_offset = 0.0
    if measured_db is not None and measured_db > -80.0:
        diff_db = -18.0 - measured_db
        audio_offset = max(-15.0, min(15.0, diff_db * 0.6))

    quiet_roles = {"clean", "acoustic", "ambient", "jazz", "funk", "neosoul", "reggae", "country", "surf"}
    loud_roles = {"heavy", "djent", "doom", "lead", "fusion"}

    balanced = []
    for i, item in enumerate(modules):
        vals = [float(x) for x in item["values"]]
        enabled = bool(item["enabled"])
        model = int(item["model"])

        if role in quiet_roles:
            if i == 0:
                enabled = True
                if len(vals) >= 4:
                    vals[3] = clamp_val(vals[3] + 10 + delta * 0.45 + audio_offset * 0.3)
            elif i == 2 and len(vals) >= 6:
                vals[5] = clamp_val(vals[5] + 16 + delta + audio_offset)
            elif i == 7 and len(vals) >= 1:
                vals[0] = clamp_val(min(vals[0], 34) - delta * 0.2)
            elif i == 8 and len(vals) >= 2:
                vals[1] = clamp_val(min(vals[1], 36) - delta * 0.2)

        elif role in loud_roles:
            if i == 1 and len(vals) >= 1:
                vals[0] = clamp_val(vals[0] - 6 - delta * 0.4 - audio_offset * 0.3)
            elif i == 2 and len(vals) >= 6:
                lead_boost = 4 if role in ("lead", "fusion") else 0
                vals[5] = clamp_val(vals[5] - 6 + lead_boost - delta * 0.6 - audio_offset * 0.5)

        else:
            if i == 2 and len(vals) >= 6:
                vals[5] = clamp_val(vals[5] + 5 + delta * 0.5 + audio_offset * 0.5)

        balanced.append({
            "enabled": enabled,
            "model": model,
            "values": [clamp_val(x, -18, 2000) for x in vals],
        })

    return balanced


def plan_bank_roles(prompt_text: str, is_random: bool = False, measured_db=None) -> list:
    primary_role = detect_role_from_prompt(prompt_text, measured_db)

    if is_random:
        random_banks = [
            [("ACOUSTIC", "acoustic"), ("JAZZ", "jazz"), ("BLUES", "blues"), ("LEAD", "lead")],
            [("CLEAN", "clean"), ("FUNK", "funk"), ("CRUNCH", "crunch"), ("DJENT", "djent")],
            [("SURF", "surf"), ("COUNTRY", "country"), ("NEOSOUL", "neosoul"), ("FUSION", "fusion")],
            [("AMBIENT", "ambient"), ("BLUES", "blues"), ("DOOM", "doom"), ("METAL", "heavy")],
            [("REGGAE", "reggae"), ("CLEAN", "clean"), ("CRUNCH", "crunch"), ("LEAD", "lead")],
        ]
        return random.choice(random_banks)

    if primary_role in ("djent", "heavy", "doom"):
        return [("CLEAN", "clean"), ("CRUNCH", "crunch"), (primary_role.upper(), primary_role), ("LEAD", "lead")]
    if primary_role in ("jazz", "fusion", "neosoul", "funk"):
        return [("CLEAN", "clean"), ("NEOSOUL", "neosoul"), ("FUNK", "funk"), ("FUSION", "fusion")]
    if primary_role in ("acoustic", "country", "reggae", "surf"):
        return [("ACOUSTIC", "acoustic"), ("CLEAN", "clean"), ("BLUES", "blues"), ("LEAD", "lead")]

    first_role = ("ACOUSTIC", "acoustic") if (measured_db is not None and measured_db < -26.0) else ("CLEAN", "clean")
    return [first_role, ("BLUES", "blues"), ("CRUNCH", "crunch"), ("LEAD", "lead")]


def build_preset_payload(
    prompt_text: str,
    guitar_info: str,
    slot: int,
    preset_name: str,
    role: str,
    target_balance: int = 16,
    measured_db=None,
) -> dict:
    presets_by_role = {
        "acoustic": [
            {"enabled": True,  "model": 6,  "values": [32, 42, 48, 65]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 52, "values": [24, 54, 46, 66, 58, 74]},
            {"enabled": True,  "model": 25, "values": [2, 1, 20, 22]},
            {"enabled": True,  "model": 0,  "values": [25]},
            {"enabled": True,  "model": 0,  "values": [2, -1, 0, 2, 3, 55]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [22, 28, 420, 3]},
            {"enabled": True,  "model": 1,  "values": [24, 34, 46, 55]},
        ],
        "jazz": [
            {"enabled": True,  "model": 6,  "values": [38, 45, 45, 62]},
            {"enabled": False, "model": 1,  "values": [45, 50, 20]},
            {"enabled": True,  "model": 31, "values": [26, 62, 56, 48, 45, 72]},
            {"enabled": True,  "model": 15, "values": [1, 1, 22, 25]},
            {"enabled": True,  "model": 0,  "values": [28]},
            {"enabled": True,  "model": 0,  "values": [2, 2, -1, -2, -2, 54]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [22, 26, 360, 1]},
            {"enabled": True,  "model": 1,  "values": [24, 32, 48, 48]},
        ],
        "funk": [
            {"enabled": True,  "model": 7,  "values": [25, 55, 65, 65]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 0,  "values": [30, 58, 52, 66, 55, 74]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 24, 20]},
            {"enabled": True,  "model": 0,  "values": [32]},
            {"enabled": True,  "model": 0,  "values": [2, 0, -1, 3, 4, 55]},
            {"enabled": True,  "model": 5,  "values": [48, 55, 50]},
            {"enabled": False, "model": 0,  "values": [20, 25, 350, 1]},
            {"enabled": True,  "model": 0,  "values": [16, 22, 32, 52]},
        ],
        "neosoul": [
            {"enabled": True,  "model": 6,  "values": [35, 48, 52, 64]},
            {"enabled": False, "model": 1,  "values": [50, 50, 25]},
            {"enabled": True,  "model": 31, "values": [32, 60, 54, 60, 52, 72]},
            {"enabled": True,  "model": 15, "values": [1, 1, 20, 24]},
            {"enabled": True,  "model": 0,  "values": [30]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": True,  "model": 12, "values": [34, 46, 54, 42]},
            {"enabled": True,  "model": 4,  "values": [28, 34, 460, 45, 45, 3]},
            {"enabled": True,  "model": 3,  "values": [26, 36, 52, 52]},
        ],
        "reggae": [
            {"enabled": True,  "model": 6,  "values": [35, 50, 45, 62]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 31, "values": [28, 62, 52, 52, 48, 72]},
            {"enabled": True,  "model": 15, "values": [1, 1, 22, 22]},
            {"enabled": True,  "model": 0,  "values": [28]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [36, 44, 520, 2]},
            {"enabled": True,  "model": 4,  "values": [28, 42, 55, 50]},
        ],
        "country": [
            {"enabled": True,  "model": 8,  "values": [55, 65]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 1,  "values": [34, 56, 52, 66, 58, 74]},
            {"enabled": True,  "model": 1,  "values": [1, 0, 22, 20]},
            {"enabled": True,  "model": 0,  "values": [30]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [26, 28, 280, 1]},
            {"enabled": True,  "model": 4,  "values": [22, 30, 40, 55]},
        ],
        "surf": [
            {"enabled": False, "model": 6,  "values": [35, 50, 50, 50]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 1,  "values": [36, 55, 50, 66, 55, 74]},
            {"enabled": True,  "model": 1,  "values": [1, 0, 22, 20]},
            {"enabled": True,  "model": 0,  "values": [28]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 0,  "values": [20, 25, 350, 1]},
            {"enabled": True,  "model": 4,  "values": [30, 52, 65, 58]},
        ],
        "blues": [
            {"enabled": True,  "model": 6,  "values": [30, 45, 50, 58]},
            {"enabled": True,  "model": 25, "values": [60, 56, 36]},
            {"enabled": True,  "model": 5,  "values": [46, 58, 60, 62, 54, 68]},
            {"enabled": True,  "model": 4,  "values": [1, 0, 28, 22]},
            {"enabled": True,  "model": 0,  "values": [34]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [26, 30, 380, 1]},
            {"enabled": True,  "model": 4,  "values": [20, 28, 38, 52]},
        ],
        "djent": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 21, "values": [60, 58, 16]},
            {"enabled": True,  "model": 10, "values": [72, 64, 46, 66, 62, 58]},
            {"enabled": True,  "model": 9,  "values": [2, 0, 25, 18]},
            {"enabled": True,  "model": 2,  "values": [68, 12, 32, 90]},
            {"enabled": True,  "model": 0,  "values": [3, -3, -2, 2, 5, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [20, 25, 410, 3]},
            {"enabled": True,  "model": 3,  "values": [16, 20, 28, 50]},
        ],
        "doom": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 7,  "values": [64, 48, 68]},
            {"enabled": True,  "model": 23, "values": [74, 68, 52, 54, 50, 58]},
            {"enabled": True,  "model": 10, "values": [1, 2, 28, 22]},
            {"enabled": True,  "model": 2,  "values": [58, 20, 40, 80]},
            {"enabled": True,  "model": 0,  "values": [4, 2, 0, -2, -1, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [24, 34, 450, 2]},
            {"enabled": True,  "model": 1,  "values": [22, 34, 52, 46]},
        ],
        "fusion": [
            {"enabled": True,  "model": 6,  "values": [30, 45, 50, 58]},
            {"enabled": True,  "model": 19, "values": [62, 58, 32]},
            {"enabled": True,  "model": 17, "values": [62, 58, 64, 64, 58, 62]},
            {"enabled": True,  "model": 8,  "values": [1, 0, 26, 20]},
            {"enabled": True,  "model": 0,  "values": [42]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 3, 2, 2, 54]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 2,  "values": [30, 34, 440, 3]},
            {"enabled": True,  "model": 3,  "values": [22, 28, 36, 52]},
        ],
        "ambient": [
            {"enabled": True,  "model": 6,  "values": [35, 45, 50, 64]},
            {"enabled": False, "model": 1,  "values": [50, 50, 25]},
            {"enabled": True,  "model": 31, "values": [28, 56, 50, 64, 55, 74]},
            {"enabled": True,  "model": 15, "values": [2, 1, 20, 25]},
            {"enabled": True,  "model": 0,  "values": [30]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": True,  "model": 12, "values": [36, 48, 55, 42]},
            {"enabled": True,  "model": 6,  "values": [34, 40, 480, 3]},
            {"enabled": True,  "model": 7,  "values": [32, 42, 65, 55, 55]},
        ],
        "clean": [
            {"enabled": True,  "model": 6,  "values": [35, 45, 50, 64]},
            {"enabled": False, "model": 1,  "values": [50, 50, 25]},
            {"enabled": True,  "model": 31, "values": [28, 56, 50, 64, 55, 74]},
            {"enabled": True,  "model": 15, "values": [2, 1, 20, 25]},
            {"enabled": True,  "model": 0,  "values": [30]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": True,  "model": 11, "values": [35, 45, 55, 40]},
            {"enabled": True,  "model": 0,  "values": [28, 34, 430, 3]},
            {"enabled": True,  "model": 3,  "values": [24, 30, 45, 52]},
        ],
    }

    if role in ("heavy", "lead"):
        is_lead = role == "lead"
        base_modules = [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 1,  "values": [66 if is_lead else 62, 62, 22]},
            {"enabled": True,  "model": 36, "values": [70, 60, 48 if is_lead else 44, 65, 60, 60]},
            {"enabled": True,  "model": 9,  "values": [2, 0, 25, 20]},
            {"enabled": True,  "model": 2,  "values": [62, 15, 35, 85]},
            {"enabled": True,  "model": 0,  "values": [2, -1, 2 if is_lead else -3, 2, 4, 54 if is_lead else 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [32 if is_lead else 20, 36 if is_lead else 24, 460, 3]},
            {"enabled": True,  "model": 3,  "values": [26 if is_lead else 18, 34 if is_lead else 24, 42 if is_lead else 30, 52]},
        ]
    elif role in presets_by_role:
        base_modules = presets_by_role[role]
    else:
        base_modules = [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 0,  "values": [58, 54, 34]},
            {"enabled": True,  "model": 8,  "values": [56, 56, 52, 60, 55, 62]},
            {"enabled": True,  "model": 5,  "values": [1, 0, 24, 20]},
            {"enabled": True,  "model": 0,  "values": [38]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [24, 30, 410, 2]},
            {"enabled": True,  "model": 3,  "values": [20, 28, 36, 50]},
        ]

    balanced_modules = apply_volume_balance(base_modules, role, target_balance, measured_db)
    z = max(0, min(199, int(slot) - 1))
    bank_label = f"{(z // 4) + 1}{CHANNELS[z % 4]}"
    return {
        "slot": int(slot),
        "bank": bank_label,
        "role": role,
        "name": preset_name[:14],
        "prompt": prompt_text,
        "guitar": guitar_info,
        "modules": balanced_modules,
    }


def generate_bank_payload(prompt_text: str, guitar_info: str, bank_num: int, target_balance: int, is_random: bool = False, measured_db=None) -> dict:
    roles_plan = plan_bank_roles(prompt_text, is_random=is_random, measured_db=measured_db)
    presets = []
    for idx, (tag, role_key) in enumerate(roles_plan[:MAX_BANK_PRESETS]):
        ch = CHANNELS[idx]
        slot_num = bank_channel_to_slot(bank_num, ch)
        p_name = generate_preset_name(prompt_text, mode_hint=tag, role=role_key)
        presets.append(
            build_preset_payload(
                prompt_text=prompt_text,
                guitar_info=guitar_info,
                slot=slot_num,
                preset_name=p_name,
                role=role_key,
                target_balance=target_balance,
                measured_db=measured_db,
            )
        )
    return {
        "bank": int(bank_num),
        "prompt": prompt_text,
        "guitar": guitar_info,
        "presets": presets,
    }


def render_appy_ai_and_step_importer(bank_payload: dict):
    """Banner 'RECIBIDO DESDE MOOORIG AI' + Modal secuencial A -> B -> C -> D con barra de carga."""
    safe_json = json.dumps(bank_payload, ensure_ascii=False).replace("</", "<\\/")
    components.html(
        f"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta charset="UTF-8">
        <style>
          * {{ box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }}
          body {{ margin: 0; padding: 4px 0; background: transparent; color: #f8fafc; }}
          .appy-ai-banner {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 14px;
            padding: 14px 18px;
            border-radius: 14px;
            background: linear-gradient(90deg, rgba(16, 23, 41, 0.96) 0%, rgba(22, 31, 54, 0.96) 100%);
            border: 1px solid rgba(56, 189, 248, 0.35);
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45);
          }}
          .appy-ai-banner.hidden {{ display: none; }}
          .appy-ai-tag {{ font-size: 0.72rem; font-weight: 900; letter-spacing: 0.08em; color: #60a5fa; text-transform: uppercase; }}
          .appy-ai-main {{ font-size: 0.98rem; font-weight: 800; color: #ffffff; margin-top: 3px; }}
          .appy-ai-actions {{ display: flex; align-items: center; gap: 10px; flex-shrink: 0; }}
          .appy-btn-load {{
            background: #22c55e; color: #052e16; border: none; border-radius: 10px;
            padding: 10px 16px; font-weight: 900; font-size: 0.86rem; cursor: pointer;
          }}
          .appy-btn-hide {{
            background: #334155; color: #f1f5f9; border: none; border-radius: 10px;
            padding: 10px 14px; font-weight: 800; font-size: 0.86rem; cursor: pointer;
          }}

          .appy-step-backdrop {{
            position: fixed; inset: 0; z-index: 1500; display: none;
            align-items: center; justify-content: center; padding: 14px;
            background: rgba(2, 6, 15, 0.92); backdrop-filter: blur(8px);
          }}
          .appy-step-backdrop.open {{ display: flex; }}
          .appy-step-card {{
            width: 100%; max-width: 700px;
            background: linear-gradient(180deg, #131d33 0%, #070b14 100%);
            border: 2px solid rgba(56, 189, 248, 0.75); border-radius: 18px;
            padding: 18px; display: flex; flex-direction: column; gap: 12px;
          }}
          .appy-reboot-box {{
            background: rgba(245, 158, 11, 0.15); border: 1px solid rgba(251, 191, 36, 0.45);
            border-radius: 11px; padding: 10px 12px; font-size: 0.79rem; color: #fde68a; line-height: 1.45;
          }}
          .appy-queue-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }}
          .appy-queue-item {{ border-radius: 10px; padding: 8px; background: #0b111e; border: 1px solid #26344d; font-size: 0.74rem; }}
          .appy-queue-item.active {{ border-color: #38bdf8; background: rgba(14, 165, 233, 0.2); }}
          .appy-queue-item.done {{ border-color: #22c55e; background: rgba(34, 197, 94, 0.16); }}
          .appy-queue-item.locked {{ opacity: 0.45; border-style: dashed; }}

          .appy-confirm-box {{ background: #050811; border: 1px solid rgba(148, 163, 184, 0.25); border-radius: 12px; padding: 12px; }}
          .appy-confirm-preset {{ font-size: 1rem; font-weight: 900; color: #7dd3fc; }}
          .appy-confirm-ask {{ font-size: 0.95rem; font-weight: 800; color: #ffffff; margin-top: 5px; }}
          .appy-confirm-note {{ font-size: 0.76rem; color: #cbd5e1; margin-top: 5px; font-family: monospace; }}

          .appy-sw-board {{ background: linear-gradient(180deg, #16181f 0%, #090b0f 100%); border: 1px solid rgba(148, 163, 184, 0.25); border-radius: 14px; padding: 12px; }}
          .appy-sw-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }}
          .appy-sw-btn {{
            --sw-color: #38bdf8; display: flex; flex-direction: column; align-items: center; gap: 6px;
            padding: 10px 6px; border-radius: 12px; background: #0e131f; border: 2px solid #2b3850;
            color: #e2e8f0; cursor: pointer; transition: transform 0.14s ease, box-shadow 0.18s ease;
          }}
          .appy-sw-btn[data-sw="A"] {{ --sw-color: #fb923c; }}
          .appy-sw-btn[data-sw="B"] {{ --sw-color: #38bdf8; }}
          .appy-sw-btn[data-sw="C"] {{ --sw-color: #c084fc; }}
          .appy-sw-btn[data-sw="D"] {{ --sw-color: #4ade80; }}
          .appy-sw-cap {{
            width: 40px; height: 40px; border-radius: 50%;
            background: radial-gradient(circle at 35% 30%, #475569 0%, #0f172a 78%);
            border: 3px solid var(--sw-color);
            box-shadow: 0 0 10px color-mix(in srgb, var(--sw-color) 45%, transparent);
            display: grid; place-items: center; font-weight: 900; font-size: 0.92rem;
          }}
          .appy-sw-btn.selected {{ border-color: var(--sw-color); background: color-mix(in srgb, var(--sw-color) 20%, #0e131f); transform: translateY(-2px); }}
          .appy-sw-btn.selected .appy-sw-cap {{ box-shadow: 0 0 20px var(--sw-color), inset 0 0 10px var(--sw-color); }}
          .appy-sw-btn.done {{ border-color: #22c55e; background: rgba(34, 197, 94, 0.15); }}
          .appy-sw-btn.locked {{ opacity: 0.42; cursor: not-allowed; }}
          .appy-sw-slot {{ font-family: monospace; font-size: 0.75rem; font-weight: 800; color: #cbd5e1; }}

          .appy-bar-wrap {{ display: flex; flex-direction: column; gap: 5px; }}
          .appy-bar-head {{ display: flex; justify-content: space-between; font-size: 0.76rem; font-weight: 800; }}
          .appy-bar-track {{ width: 100%; height: 10px; border-radius: 999px; background: #050811; border: 1px solid #334155; overflow: hidden; }}
          .appy-bar-fill {{ width: 0%; height: 100%; background: linear-gradient(90deg, #fb923c, #38bdf8, #c084fc, #4ade80); transition: width 0.25s ease; }}

          .appy-footer-row {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }}
          .appy-slot-box {{ display: flex; align-items: center; gap: 8px; font-size: 0.8rem; font-weight: 800; }}
          .appy-slot-box input {{
            width: 78px; background: #070b14; color: #4ade80; border: 1px solid #38bdf8;
            border-radius: 8px; padding: 5px 8px; font-family: monospace; font-size: 0.95rem; text-align: center;
          }}
          .appy-act-btn {{ border: none; border-radius: 9px; padding: 8px 13px; font-weight: 800; cursor: pointer; }}
          .appy-act-btn:disabled {{ opacity: 0.42; cursor: not-allowed; }}
          .appy-btn-close {{ background: #334155; color: #f8fafc; }}
          .appy-btn-skip {{ background: #f59e0b; color: #1c1917; }}
          .appy-btn-confirm {{ background: #22c55e; color: #052e16; }}
        </style>
        </head>
        <body>
          <div id="appyMooerigAiBanner" class="appy-ai-banner">
            <div>
              <div class="appy-ai-tag">RECIBIDO DESDE MOOORIG AI</div>
              <div id="appyAiBannerText" class="appy-ai-main">Banco completo (4 presets) &rarr; Banco 50 (50A-50D · Slots #197-#200)</div>
            </div>
            <div class="appy-ai-actions">
              <button id="appyBtnLoadAi" type="button" class="appy-btn-load">Cargar en editor / pedalera</button>
              <button id="appyBtnHideAi" type="button" class="appy-btn-hide">Ocultar</button>
            </div>
          </div>

          <div id="appyStepModal" class="appy-step-backdrop">
            <div class="appy-step-card">
              <div style="display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:0.74rem; font-weight:900; color:#7dd3fc;">CARGA UNO POR UNO · MOOER GE150 MAX LI</span>
                <span id="appyStepCounter" style="font-family:monospace; font-size:0.8rem; color:#cbd5e1;">Preset 1 / 4</span>
              </div>
              <div class="appy-reboot-box">
                <strong>¿Por qué se reinicia la pedalera si se envía todo junto?</strong> Si se envían varios presets seguidos sin pausa, la flash y el canal HID se saturan y la pedalera puede reiniciarse o perder guardado. Por eso se cargan <strong>uno por uno</strong> con confirmación.
              </div>
              <div id="appyQueueGrid" class="appy-queue-grid"></div>
              <div class="appy-confirm-box">
                <div id="appyCurrentPresetName" class="appy-confirm-preset">Preset: --</div>
                <div id="appyConfirmQuestion" class="appy-confirm-ask">¿Seguro que deseas importar preset?</div>
                <div id="appyConfirmNote" class="appy-confirm-note">Selecciona switch y slot y pulsa Aceptar para desbloquear el siguiente.</div>
              </div>
              <div class="appy-sw-board">
                <div class="appy-sw-row">
                  <button type="button" class="appy-sw-btn" data-sw="A"><span class="appy-sw-cap">A</span><span id="appySwSlotA" class="appy-sw-slot">Slot #--</span></button>
                  <button type="button" class="appy-sw-btn" data-sw="B"><span class="appy-sw-cap">B</span><span id="appySwSlotB" class="appy-sw-slot">Slot #--</span></button>
                  <button type="button" class="appy-sw-btn" data-sw="C"><span class="appy-sw-cap">C</span><span id="appySwSlotC" class="appy-sw-slot">Slot #--</span></button>
                  <button type="button" class="appy-sw-btn" data-sw="D"><span class="appy-sw-cap">D</span><span id="appySwSlotD" class="appy-sw-slot">Slot #--</span></button>
                </div>
              </div>
              <div class="appy-bar-wrap">
                <div class="appy-bar-head">
                  <span id="appyBarStatus" style="color:#7dd3fc;">Barra de carga lista</span>
                  <span id="appyBarPct" style="font-family:monospace;">0%</span>
                </div>
                <div class="appy-bar-track"><div id="appyBarFill" class="appy-bar-fill"></div></div>
              </div>
              <div class="appy-footer-row">
                <div class="appy-slot-box">
                  <label for="appySlotInput">Slot (1-200):</label>
                  <input id="appySlotInput" type="number" min="1" max="200" value="197">
                </div>
                <div style="display:flex; gap:8px; flex-wrap:wrap;">
                  <button id="appyBtnCloseModal" type="button" class="appy-act-btn appy-btn-close">Cerrar</button>
                  <button id="appyBtnSkipPreset" type="button" class="appy-act-btn appy-btn-skip">Omitir</button>
                  <button id="appyBtnAcceptPreset" type="button" class="appy-act-btn appy-btn-confirm">Aceptar y cargar preset</button>
                </div>
              </div>
            </div>
          </div>

          <script>
          (() => {{
            const SW_LIST = ['A', 'B', 'C', 'D'];
            const $a = (id) => document.getElementById(id);
            const initialData = {safe_json};

            let appyBank = parseInt(initialData.bank, 10) || 50;
            let appyPresets = Array.isArray(initialData.presets) ? initialData.presets.slice(0, 4) : [];
            let appyStep = 0;
            let appySelectedSw = 'A';
            let appyDone = {{}};
            let appyBusy = false;

            function swToSlot(bank, sw) {{
              const b = Math.max(1, Math.min(50, parseInt(bank, 10) || 50));
              const idx = Math.max(0, SW_LIST.indexOf(sw));
              return (b - 1) * 4 + 1 + idx;
            }}
            function slotToBankSw(slot) {{
              const s = Math.max(1, Math.min(200, parseInt(slot, 10) || 197));
              const z = s - 1;
              return {{ bank: Math.floor(z / 4) + 1, sw: SW_LIST[z % 4], slot: s }};
            }}
            function setAppyBar(pct, label) {{
              const p = Math.max(0, Math.min(100, Math.round(pct)));
              $a('appyBarFill').style.width = `${{p}}%`;
              $a('appyBarPct').textContent = `${{p}}%`;
              if (label) $a('appyBarStatus').textContent = label;
            }}
            function updateBannerSummary() {{
              const cnt = appyPresets.length || 4;
              const s0 = (appyBank - 1) * 4 + 1;
              const s1 = Math.min(200, s0 + cnt - 1);
              $a('appyAiBannerText').innerHTML = `Banco completo (${{cnt}} presets) &rarr; Banco ${{appyBank}} (${{appyBank}}A-${{appyBank}}${{SW_LIST[cnt - 1]}} · Slots #${{s0}}-#${{s1}})`;
            }}

            function renderAppySwitchesAndQueue() {{
              const baseStart = (appyBank - 1) * 4 + 1;
              const curSlot = Math.max(1, Math.min(200, parseInt($a('appySlotInput').value, 10) || swToSlot(appyBank, appySelectedSw)));
              const curInfo = slotToBankSw(curSlot);
              const activeBankStart = (curInfo.bank - 1) * 4 + 1;

              SW_LIST.forEach((letter, i) => {{
                const sNum = activeBankStart + i;
                const btn = document.querySelector(`.appy-sw-btn[data-sw="${{letter}}"]`);
                const slotLbl = $a(`appySwSlot${{letter}}`);
                if (slotLbl) slotLbl.textContent = `Slot #${{sNum}}`;
                if (!btn) return;
                btn.classList.remove('selected', 'done', 'locked');
                const unlocked = i >= appyStep;
                if (appyDone[i]) btn.classList.add('done');
                else if (letter === curInfo.sw) btn.classList.add('selected');
                if (!unlocked || appyBusy) {{ btn.classList.add('locked'); btn.disabled = true; }}
                else btn.disabled = false;
              }});

              $a('appyQueueGrid').innerHTML = appyPresets.map((item, i) => {{
                const letter = SW_LIST[i % 4];
                const slotVal = Math.min(200, baseStart + i);
                const pName = String(item.name || `Preset ${{i + 1}}`).slice(0, 14);
                let cls = 'locked', stateTxt = `Bloqueado (${{letter}})`;
                if (appyDone[i]) {{ cls = 'done'; stateTxt = `Cargado -> ${{appyDone[i]}}`; }}
                else if (i === appyStep) {{ cls = 'active'; stateTxt = `Turno actual -> ${{letter}}`; }}
                return `<div class="appy-queue-item ${{cls}}"><div style="font-weight:900;">${{i + 1}}. ${{pName}}</div><div style="font-size:0.68rem; color:#94a3b8;">${{letter}} · #${{slotVal}}</div><div style="font-size:0.68rem; font-weight:800; margin-top:2px;">${{stateTxt}}</div></div>`;
              }}).join('');
            }}

            function renderAppyStep() {{
              $a('appyStepModal').classList.add('open');
              if (appyStep >= appyPresets.length) {{
                $a('appyStepCounter').textContent = `Completado (${{appyPresets.length}} / ${{appyPresets.length}})`;
                $a('appyCurrentPresetName').textContent = 'Todos los presets cargados uno por uno';
                $a('appyConfirmQuestion').textContent = 'Secuencia A -> B -> C -> D finalizada.';
                $a('appyConfirmNote').textContent = 'Puedes cerrar esta ventana.';
                $a('appyBtnAcceptPreset').disabled = true;
                $a('appyBtnSkipPreset').disabled = true;
                $a('appySlotInput').disabled = true;
                setAppyBar(100, 'Carga uno por uno completada');
                renderAppySwitchesAndQueue();
                return;
              }}
              const item = appyPresets[appyStep];
              const pName = String(item.name || `PRESET_${{appyStep + 1}}`).slice(0, 15);
              const expectedSw = SW_LIST[appyStep % 4];
              const expectedSlot = Math.max(1, Math.min(200, (appyBank - 1) * 4 + 1 + appyStep));
              const nextSw = appyStep + 1 < appyPresets.length ? SW_LIST[(appyStep + 1) % 4] : null;

              appySelectedSw = expectedSw;
              $a('appySlotInput').value = String(expectedSlot);
              $a('appySlotInput').disabled = appyBusy;
              $a('appyBtnAcceptPreset').disabled = appyBusy;
              $a('appyBtnSkipPreset').disabled = appyBusy;

              $a('appyStepCounter').textContent = `Preset ${{appyStep + 1}} de ${{appyPresets.length}}`;
              $a('appyCurrentPresetName').textContent = `Preset: "${{pName}}"`;
              $a('appyConfirmQuestion').textContent = `¿Seguro que deseas importar preset "${{pName}}" en el switch ${{expectedSw}} (Slot #${{expectedSlot}})?`;
              $a('appyConfirmNote').textContent = nextSw
                ? `Reemplazará el preset previo en #${{expectedSlot}}. Switch ${{nextSw}} bloqueado hasta aceptar este.`
                : `Reemplazará el preset previo en #${{expectedSlot}}. Último preset de la cola.`;
              if (!appyBusy) setAppyBar(15, `Esperando aceptación para Switch ${{expectedSw}} (#${{expectedSlot}})`);
              renderAppySwitchesAndQueue();
            }}

            document.querySelectorAll('.appy-sw-btn').forEach((btn) => {{
              btn.addEventListener('click', () => {{
                if (appyBusy) return;
                const sw = btn.dataset.sw;
                if (SW_LIST.indexOf(sw) < appyStep) return;
                appySelectedSw = sw;
                const info = slotToBankSw(parseInt($a('appySlotInput').value, 10) || swToSlot(appyBank, sw));
                const newSlot = swToSlot(info.bank, sw);
                $a('appySlotInput').value = String(newSlot);
                const item = appyPresets[appyStep] || {{}};
                const pName = String(item.name || `PRESET_${{appyStep + 1}}`).slice(0, 15);
                $a('appyConfirmQuestion').textContent = `¿Seguro que deseas importar preset "${{pName}}" en el switch ${{sw}} (Slot #${{newSlot}})?`;
                renderAppySwitchesAndQueue();
              }});
            }});

            $a('appySlotInput').addEventListener('input', () => {{
              if (appyBusy) return;
              const s = Math.max(1, Math.min(200, parseInt($a('appySlotInput').value, 10) || 197));
              const info = slotToBankSw(s);
              appySelectedSw = info.sw;
              const item = appyPresets[appyStep] || {{}};
              const pName = String(item.name || `PRESET_${{appyStep + 1}}`).slice(0, 15);
              $a('appyConfirmQuestion').textContent = `¿Seguro que deseas importar preset "${{pName}}" en el switch ${{info.sw}} (Slot #${{s}})?`;
              renderAppySwitchesAndQueue();
            }});

            $a('appyBtnAcceptPreset').addEventListener('click', async () => {{
              if (appyBusy || appyStep >= appyPresets.length) return;
              appyBusy = true;
              renderAppySwitchesAndQueue();
              $a('appyBtnAcceptPreset').disabled = true;
              $a('appyBtnSkipPreset').disabled = true;
              $a('appySlotInput').disabled = true;

              const targetSlot = Math.max(1, Math.min(200, parseInt($a('appySlotInput').value, 10) || 197));
              const info = slotToBankSw(targetSlot);
              const item = appyPresets[appyStep];
              const pName = String(item.name || `PRESET_${{appyStep + 1}}`).slice(0, 15);

              try {{
                setAppyBar(35, `Enviando "${{pName}}" a ${{info.bank}}${{info.sw}} (Slot #${{targetSlot}})...`);
                const singlePayload = {{
                  seq: Date.now() + appyStep,
                  mode: 'single',
                  bank: info.bank,
                  slot: targetSlot,
                  presets: [Object.assign({{}}, item, {{ slot: targetSlot, bank: `${{info.bank}}${{info.sw}}` }})]
                }};
                try {{
                  localStorage.setItem('mooerig_ai_pending_bank', JSON.stringify(singlePayload));
                  localStorage.setItem('mooerig_ai_direct_write', JSON.stringify(singlePayload));
                }} catch (e) {{}}
                try {{
                  const bc = new BroadcastChannel('mooerig_sync');
                  bc.postMessage({{ type: 'LOAD_FROM_AI', payload: singlePayload }});
                  bc.postMessage({{ type: 'DIRECT_WRITE_TO_PEDAL', payload: singlePayload }});
                  bc.close();
                }} catch (e) {{}}

                setAppyBar(75, `Escribiendo en flash del Slot #${{targetSlot}}...`);
                await new Promise((r) => setTimeout(r, 1200));
                setAppyBar(100, `Guardado en ${{info.bank}}${{info.sw}} (#${{targetSlot}})`);
                appyDone[appyStep] = `${{info.bank}}${{info.sw}} #${{targetSlot}}`;
                appyStep += 1;
                await new Promise((r) => setTimeout(r, 300));
                appyBusy = false;
                renderAppyStep();
              }} catch (err) {{
                appyBusy = false;
                setAppyBar(0, 'Error al cargar preset');
                $a('appyConfirmNote').textContent = `Error: ${{err.message || err}}`;
                renderAppySwitchesAndQueue();
                $a('appyBtnAcceptPreset').disabled = false;
                $a('appyBtnSkipPreset').disabled = false;
                $a('appySlotInput').disabled = false;
              }}
            }});

            $a('appyBtnSkipPreset').addEventListener('click', () => {{
              if (appyBusy || appyStep >= appyPresets.length) return;
              appyDone[appyStep] = 'OMITIDO';
              appyStep += 1;
              renderAppyStep();
            }});

            $a('appyBtnCloseModal').addEventListener('click', () => {{
              if (appyBusy) return;
              $a('appyStepModal').classList.remove('open');
            }});

            $a('appyBtnHideAi').addEventListener('click', () => {{
              $a('appyMooerigAiBanner').classList.add('hidden');
            }});

            $a('appyBtnLoadAi').addEventListener('click', (e) => {{
              e.preventDefault();
              appyStep = 0;
              appyDone = {{}};
              appyBusy = false;
              renderAppyStep();
            }});

            updateBannerSummary();
          }})();
          </script>
        </body>
        </html>
        """,
        height=390,
    )


# --- INTERFAZ PRINCIPAL STREAMLIT ---
st.markdown('<div class="hero-title">MoooRig AI</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Generador inteligente de bancos y presets para Mooer GE150 Max Li</div>', unsafe_allow_html=True)

col_left, col_right = st.columns([1.35, 1.0], gap="large")

with col_left:
    lava_title("1. DESCRIBE TU TONO O ESTILO")
    prompt_val = st.text_area(
        "Descripción del tono",
        placeholder=DYNAMIC_PLACEHOLDERS[st.session_state["placeholder_idx"]],
        height=95,
        label_visibility="collapsed",
    )
    guitar_val = st.text_input(
        "Guitarra y cápsulas",
        placeholder="Ej: Mc Art S1 (2 hot rail + 1 humbucker / split)",
    )
    audio_file = st.file_uploader("Audio de referencia WAV (opcional)", type=["wav"])

with col_right:
    lava_title("2. BANCO Y BALANCE DE VOLUMEN")
    bank_num = st.number_input("Número de banco (1 - 50)", min_value=1, max_value=50, value=50, step=1)
    target_balance = st.slider("Balance de volumen / pegada", min_value=-20, max_value=30, value=16, step=1)
    start_s = (bank_num - 1) * 4 + 1
    st.caption(f"Banco {bank_num}: {bank_num}A (#{start_s}) · {bank_num}B (#{start_s+1}) · {bank_num}C (#{start_s+2}) · {bank_num}D (#{start_s+3})")

st.write("")
c_btn1, c_btn2 = st.columns([2, 1])
with c_btn1:
    gen_clicked = st.button("Generar Banco (4 Presets A-D)", type="primary", use_container_width=True)
with c_btn2:
    rnd_clicked = st.button("Banco Aleatorio", use_container_width=True)

measured_db = estimate_wav_rms_db(audio_file.getvalue()) if audio_file else None

if gen_clicked or rnd_clicked:
    active_prompt = prompt_val.strip() or DYNAMIC_PLACEHOLDERS[st.session_state["placeholder_idx"]].replace("Ej: ", "")
    st.session_state["generated_bank"] = generate_bank_payload(
        prompt_text=active_prompt,
        guitar_info=guitar_val.strip(),
        bank_num=int(bank_num),
        target_balance=int(target_balance),
        is_random=bool(rnd_clicked),
        measured_db=measured_db,
    )

if st.session_state["generated_bank"] is None:
    st.session_state["generated_bank"] = generate_bank_payload(
        prompt_text="Clean, blues, crunch y lead equilibrado",
        guitar_info=guitar_val.strip(),
        bank_num=int(bank_num),
        target_balance=int(target_balance),
        is_random=False,
        measured_db=measured_db,
    )

current_bank_data = st.session_state["generated_bank"]
current_bank_data["bank"] = int(bank_num)
for idx, p_item in enumerate(current_bank_data.get("presets", [])[:4]):
    slot_i = bank_channel_to_slot(int(bank_num), CHANNELS[idx])
    p_item["slot"] = slot_i
    p_item["bank"] = f"{int(bank_num)}{CHANNELS[idx]}"

render_appy_ai_and_step_importer(current_bank_data)

with st.expander("Ver JSON del banco generado", expanded=False):
    st.json(current_bank_data)
