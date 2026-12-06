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
.comp-badge {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 10px;
    padding: 8px 12px;
    margin-top: -6px;
    margin-bottom: 10px;
    font-size: 0.8rem;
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


@st.cache_data
def load_studio_html() -> str:
    html_path = os.path.join(os.path.dirname(__file__), "mooerig_studio.html")
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def render_hid_sync_bridge():
    """Sincroniza el estado real de conexión WebHID con la pestaña 1 sin recargar."""
    components.html(
        """
        <script>
        (function() {
            const parentDoc = window.parent.document;

            function applyStatusToParentUI(info) {
                const isConn = Boolean(info && info.connected);
                const devName = (info && info.deviceName) ? info.deviceName : 'GE150Max';
                const box = parentDoc.getElementById('pedalStatusBoxEl');
                const txt = parentDoc.getElementById('pedalLiveIndicatorText');

                if (box) {
                    box.classList.remove('pedal-status-ok', 'pedal-status-off');
                    box.classList.add(isConn ? 'pedal-status-ok' : 'pedal-status-off');
                }
                if (txt) {
                    txt.textContent = isConn
                        ? `● Pedalera conectada (${devName}) — Lista para enviar los presets al banco`
                        : '○ Pedalera desconectada — Esta función solo está disponible si la pedalera está conectada';
                }

                const buttons = parentDoc.querySelectorAll('button');
                buttons.forEach((btn) => {
                    const label = (btn.innerText || '').trim();
                    if (label.startsWith('Importar en todo el Banco') || label.startsWith('Importar en ')) {
                        btn.disabled = !isConn;
                        btn.style.opacity = isConn ? '1' : '0.45';
                        btn.style.cursor = isConn ? 'pointer' : 'not-allowed';
                    }
                });
            }

            function inspectStudioIframeDirectly() {
                try {
                    const iframes = parentDoc.querySelectorAll('iframe');
                    for (const frame of iframes) {
                        const doc = frame.contentDocument || (frame.contentWindow && frame.contentWindow.document);
                        if (!doc) continue;
                        const textAll = (doc.body && doc.body.innerText) ? doc.body.innerText : '';
                        if (textAll.includes('Conectado: GE150Max') || textAll.includes('Conectado: GE150')) {
                            const info = { connected: true, deviceName: 'GE150Max', updatedAt: Date.now() };
                            localStorage.setItem('mooerig_hid_connected', JSON.stringify(info));
                            applyStatusToParentUI(info);
                            return true;
                        }
                    }
                } catch (e) {}
                return false;
            }

            function readStoredStatus() {
                if (inspectStudioIframeDirectly()) return;
                try {
                    const raw = localStorage.getItem('mooerig_hid_connected');
                    if (raw) {
                        applyStatusToParentUI(JSON.parse(raw));
                        return;
                    }
                } catch (e) {}
                applyStatusToParentUI({ connected: false });
            }

            window.parent.addEventListener('message', (ev) => {
                if (ev.data && ev.data.type === 'MOOERIG_HID_STATUS') {
                    applyStatusToParentUI(ev.data.payload);
                }
            });

            window.addEventListener('storage', (ev) => {
                if (ev.key === 'mooerig_hid_connected' && ev.newValue) {
                    try {
                        applyStatusToParentUI(JSON.parse(ev.newValue));
                    } catch (e) {}
                }
            });

            try {
                const bc = new BroadcastChannel('mooerig_sync');
                bc.onmessage = (ev) => {
                    if (ev.data && ev.data.type === 'HID_STATUS') {
                        applyStatusToParentUI(ev.data.payload);
                    }
                };
                bc.postMessage({ type: 'REQUEST_HID_STATUS' });
            } catch (e) {}

            readStoredStatus();
            setInterval(readStoredStatus, 700);
        })();
        </script>
        """,
        height=0,
    )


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
):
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
            {"enabled": True,  "model": 0,  "values": [32 if is_lead else 20, 36 if is_lead else 26, 440, 3]},
            {"enabled": True,  "model": 3,  "values": [24 if is_lead else 16, 28 if is_lead else 20, 36, 50]},
        ]
    elif role in presets_by_role:
        base_modules = presets_by_role[role]
    else:
        base_modules = [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 19, "values": [58, 56, 38]},
            {"enabled": True,  "model": 8,  "values": [58, 58, 62, 62, 55, 65]},
            {"enabled": True,  "model": 5,  "values": [1, 0, 30, 20]},
            {"enabled": True,  "model": 0,  "values": [40]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [24, 30, 390, 1]},
            {"enabled": True,  "model": 0,  "values": [18, 26, 35, 50]},
        ]

    balanced_modules = apply_volume_balance(base_modules, role, target_balance, measured_db)
    bank_num = ((slot - 1) // 4) + 1
    ch_let = CHANNELS[(slot - 1) % 4]

    return {
        "slot": slot,
        "bank": f"{bank_num}{ch_let}",
        "name": preset_name[:14],
        "role": role,
        "measured_db": measured_db,
        "guitar": guitar_info.strip(),
        "modules": balanced_modules,
    }


def run_generation(prompt_text: str, qty_choice: str, guitar_text: str, balance_val: int, measured_db, is_random: bool = False):
    generated_list = []

    if qty_choice.startswith("4"):
        bank_plan = plan_bank_roles(prompt_text, is_random=is_random, measured_db=measured_db)[:MAX_BANK_PRESETS]
        for idx, (hint_label, role_code) in enumerate(bank_plan):
            slot_num = idx + 1
            p_name = generate_preset_name(prompt_text, hint_label, role=role_code)
            generated_list.append(
                build_preset_payload(
                    prompt_text,
                    guitar_text,
                    slot_num,
                    p_name,
                    role=role_code,
                    target_balance=balance_val,
                    measured_db=measured_db,
                )
            )
    else:
        count = 1 if qty_choice.startswith("1") else (2 if qty_choice.startswith("2") else 3)
        count = min(MAX_BANK_PRESETS, max(1, count))
        base_role = detect_role_from_prompt(prompt_text, measured_db)
        seq_roles = [base_role, "blues", "lead"] if base_role in ("clean", "acoustic", "ambient", "jazz", "funk", "neosoul") else [base_role, "lead", "clean"]

        for idx in range(count):
            slot_num = idx + 1
            role_use = seq_roles[idx % len(seq_roles)]
            hint = role_use.upper() if count > 1 else "TONE"
            p_name = generate_preset_name(prompt_text, hint, role=role_use)
            generated_list.append(
                build_preset_payload(
                    prompt_text,
                    guitar_text,
                    slot_num,
                    p_name,
                    role=role_use,
                    target_balance=balance_val,
                    measured_db=measured_db,
                )
            )

    st.session_state["generated_presets"] = generated_list[:MAX_BANK_PRESETS]


def send_bank_export_without_refresh(presets_to_send: list, bank_num: int, channel_letter: str = None):
    """Envía los 4 presets del banco (A, B, C, D) o 1 preset al canal elegido sin refrescar."""
    limited = presets_to_send[:MAX_BANK_PRESETS]
    b = max(1, min(50, int(bank_num)))
    start_slot = (b - 1) * 4 + 1

    if len(limited) == 4:
        mode = "bank"
        target_val = b
        mapped_presets = []
        for idx, p in enumerate(limited):
            item = dict(p)
            item["slot"] = start_slot + idx
            item["bank"] = f"{b}{CHANNELS[idx]}"
            mapped_presets.append(item)
    else:
        ch = channel_letter if channel_letter in CHANNELS else "A"
        dest_slot = bank_channel_to_slot(b, ch)
        mode = "single"
        target_val = dest_slot
        item = dict(limited[0])
        item["slot"] = dest_slot
        item["bank"] = f"{b}{ch}"
        mapped_presets = [item]

    seq = st.session_state.get("transfer_seq", 0) + 1
    st.session_state["transfer_seq"] = seq
    payload = {
        "seq": seq,
        "mode": mode,
        "bank": b,
        "target": target_val,
        "presets": mapped_presets,
    }
    raw_json = json.dumps(payload)

    components.html(
        f"""
        <script>
        (function() {{
            const payload = {raw_json};
            try {{
                localStorage.setItem('mooerig_transfer_payload', JSON.stringify(payload));
                localStorage.setItem('mooerig_direct_transfer', JSON.stringify(payload));
                const bc = new BroadcastChannel('mooerig_sync');
                bc.postMessage({{ type: 'LOAD_FROM_AI', payload: payload }});
                bc.postMessage({{ type: 'DIRECT_WRITE_TO_PEDAL', payload: payload }});
                bc.close();
            }} catch (err) {{
                console.error('Error exportando banco:', err);
            }}
            const tabs = window.parent.document.querySelectorAll('button[data-baseweb="tab"]');
            if (tabs && tabs.length >= 2) {{
                tabs[1].click();
            }}
        }})();
        </script>
        """,
        height=0,
    )


render_hid_sync_bridge()

st.markdown('<div class="hero-title">MoooRig AI - Ge 150 Max Li</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Generador por bancos (1 a 4 presets · A, B, C, D) · Exportación directa a GE150 Max Li sin refrescar</div>',
    unsafe_allow_html=True,
)

tab1, tab2 = st.tabs(["1. IA de Presets & Audio", "2. Mooerig Studio V2 (WebHID)"])

with tab1:
    lava_title("Búsqueda y configuración del tono")
    c1, c_dice, c2 = st.columns([2.6, 0.45, 1.35])
    with c1:
        current_placeholder = DYNAMIC_PLACEHOLDERS[st.session_state["placeholder_idx"]]
        prompt_val = st.text_input(
            "Canción, tono o lo que buscas",
            key="prompt_input_box",
            placeholder=current_placeholder,
        )
    with c_dice:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        dice_clicked = st.button("🎲", help="Generar banco o preset al azar (máx. 4)", use_container_width=True)
    with c2:
        qty_val = st.selectbox(
            "Cantidad a generar (máx. 4 por banco)",
            [
                "4 Presets (Banco A, B, C, D)",
                "1 Preset",
                "2 Presets",
                "3 Presets",
            ],
            index=0,
        )

    lava_title("Guitarra y compensación de volumen")
    g_col, b_col = st.columns([1.45, 1.55])
    with g_col:
        guitar_val = st.text_input(
            "Guitarra / pastillas (opcional)",
            placeholder="Ej: Humbucker / hot rail con coil-split",
        )
    with b_col:
        balance_val = st.slider(
            "Compensación Clean / Acústica / Jazz vs. Distorsión",
            min_value=-20,
            max_value=30,
            value=16,
            help="Equilibra la salida de limpios, acústicas, jazz y funk frente a distorsiones y djent.",
        )
        if balance_val >= 15:
            comp_label = "Impulso alto para Clean / Acústica / Jazz + control de picos"
            comp_color = "#38bdf8"
        elif balance_val >= 0:
            comp_label = "Balance equilibrado entre estilos"
            comp_color = "#2dd4bf"
        else:
            comp_label = "Prioridad de salida en Metal / Djent / Lead"
            comp_color = "#c084fc"

        st.markdown(
            f"""
            <div class="comp-badge">
                <span style="color:{comp_color}; font-weight:700;">● {comp_label}</span>
                <span style="font-family:monospace; color:#cbd5e1;">Ajuste: <b>{balance_val:+d}</b></span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    lava_title("Muestra de audio (opcional): graba ahora o sube desde tus documentos")
    a1, a2 = st.columns(2)
    with a1:
        rec_audio = st.audio_input("Grabar muestra de audio")
    with a2:
        up_audio = st.file_uploader(
            "Subir audio desde documentos",
            type=["wav", "mp3", "ogg", "m4a", "flac", "aac"],
            help="200MB per file · WAV, MP3, OGG, M4A, FLAC, AAC",
        )

    measured_db = None
    audio_source = rec_audio or up_audio
    if audio_source is not None:
        raw_bytes = audio_source.getvalue()
        measured_db = estimate_wav_rms_db(raw_bytes)
        if measured_db is not None:
            st.caption(f"Nivel estimado de la muestra WAV: **{measured_db} dBFS** (compensación aplicada).")
        else:
            st.caption("Audio adjunto recibido (balance adaptado al tono solicitado).")

    if dice_clicked:
        rand_prompt, rand_hint, rand_role = random.choice(RANDOM_CATALOG)
        if qty_val.startswith("4"):
            run_generation(rand_prompt, qty_val, guitar_val, balance_val, measured_db, is_random=True)
        else:
            p_name = generate_preset_name(rand_prompt, rand_hint, role=rand_role)
            st.session_state["generated_presets"] = [
                build_preset_payload(rand_prompt, guitar_val, 1, p_name, role=rand_role, target_balance=balance_val, measured_db=measured_db)
            ]
        st.toast(f"🎲 Aleatorio: {rand_prompt}")

    if st.button("Generar preset", type="primary"):
        effective_prompt = prompt_val.strip() if prompt_val.strip() else current_placeholder.replace("Ej: ", "")
        run_generation(effective_prompt, qty_val, guitar_val, balance_val, measured_db, is_random=False)

    if "generated_presets" in st.session_state:
        lava_title("Selección por banco y exportación a la Mooer GE150 Max Li")
        presets = st.session_state["generated_presets"][:MAX_BANK_PRESETS]
        resumen_items = [f"{p['bank']} ({p['name']})" for p in presets]
        st.success(f"Generado ({len(presets)}/4 máx.): {', '.join(resumen_items)}")

        st.markdown(
            """
            <div id="pedalStatusBoxEl" class="pedal-status-box pedal-status-off">
                <span id="pedalLiveIndicatorText">○ Pedalera desconectada — Esta función solo está disponible si la pedalera está conectada</span>
                <span style="font-family:monospace; font-size:0.78rem;">Límite: 1 a 4 por Banco</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        bank_options = list(range(50, 0, -1))
        b_col1, b_col2, b_col3 = st.columns([1.4, 1.2, 1.8])

        with b_col1:
            selected_bank = st.selectbox(
                "Banco destino (A, B, C, D)",
                options=bank_options,
                format_func=lambda b: f"Banco {b} ({b}A, {b}B, {b}C, {b}D)",
                key="bank_selector_50_to_1",
            )

        with b_col2:
            if len(presets) == 4:
                chosen_channel = None
                st.text_input(
                    "Canales a llenar",
                    value="A, B, C, D (4/4)",
                    disabled=True,
                )
            else:
                chosen_channel = st.selectbox(
                    f"Canal en Banco {selected_bank}",
                    options=CHANNELS,
                    format_func=lambda ch: f"{selected_bank}{ch}",
                    key="single_channel_in_bank",
                )

        with b_col3:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            btn_label = (
                f"Importar en todo el Banco {selected_bank}"
                if len(presets) == 4
                else f"Importar en {selected_bank}{chosen_channel} (Banco {selected_bank})"
            )
            if st.button(
                btn_label,
                type="primary",
                help="Esta función solo está disponible si la pedalera está conectada por WebHID.",
                use_container_width=True,
            ):
                send_bank_export_without_refresh(presets, selected_bank, chosen_channel)

        for p in presets:
            st.markdown(f"**Canal {p['bank']} — `{p['name']}`** · Estilo: `{p['role']}`")
            cols = st.columns(len(MODULES_ORDER))
            for i, code in enumerate(MODULES_ORDER):
                m = p["modules"][i]
                state_txt = "ON" if m["enabled"] else "OFF"
                cols[i].caption(f"**{code}**\n{state_txt} · Mod {m['model']}")

            st.download_button(
                label=f"Descargar {p['bank']} - {p['name']} (.json)",
                data=json.dumps(p, indent=2),
                file_name=f"ge150_max_li_{p['bank']}_{p['name'].lower().replace(' ', '_')}.json",
                mime="application/json",
                key=f"dl_{p['slot']}_{p['name']}_{random.randint(1000, 9999)}",
            )

with tab2:
    lava_title("Mooerig Studio V2 — Editor Completo y WebHID")
    studio_html = load_studio_html()
    if studio_html:
        components.html(studio_html, height=1120, scrolling=True)
    else:
        st.warning("No se encontró `mooerig_studio.html` junto a `app.py` en el repositorio.")
