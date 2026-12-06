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
    margin-top: 4px;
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
.level-pill {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    font-family: monospace;
    font-size: 0.74rem;
    font-weight: 800;
    background: rgba(56, 189, 248, 0.14);
    color: #7dd3fc;
    border: 1px solid rgba(56, 189, 248, 0.35);
}
</style>
""", unsafe_allow_html=True)

MODULES_ORDER = ["FX", "DS", "AMP", "CAB", "NS", "EQ", "MOD", "DLY", "REV"]
CHANNELS = ["A", "B", "C", "D"]
MAX_BANK_PRESETS = 4

# Nivel base de salida percibida por estilo antes de ecualizar (0-100)
ROLE_BASE_OUTPUT_SCORE = {
    "acoustic": 54.0,
    "clean": 56.0,
    "ambient": 57.0,
    "jazz": 58.0,
    "reggae": 59.0,
    "country": 60.0,
    "surf": 60.0,
    "funk": 62.0,
    "neosoul": 62.0,
    "blues": 66.0,
    "crunch": 70.0,
    "fusion": 73.0,
    "lead": 75.0,
    "heavy": 78.0,
    "djent": 80.0,
    "doom": 79.0,
}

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


STUDIO_FILENAME = "mooerig_studio.html"


@st.cache_data
def _read_text_file(path: str, mtime: float) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def load_studio_html() -> str:
    html_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), STUDIO_FILENAME)
    if os.path.exists(html_path):
        return _read_text_file(html_path, os.path.getmtime(html_path))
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


# ==============================================================================
# MOTOR DE INGENIERÍA DE TONO EXACTO — MOOER GE150 MAX LI (ÍNDICES 0-BASED REALES)
# ==============================================================================
EXACT_TONE_PROFILES = [
    {
        "id": "metallica_thrash",
        "keywords": ["metallica", "master of puppets", "enter sandman", "ride the lightning", "and justice", "hetfield", "thrash"],
        "name": "METALLICA THR",
        "role": "heavy",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 1,  "values": [72, 62, 12]},
            {"enabled": True,  "model": 16, "values": [76, 68, 32, 72, 66, 60]},
            {"enabled": True,  "model": 9,  "values": [2, 0, 22, 18]},
            {"enabled": True,  "model": 2,  "values": [64, 10, 28, 92]},
            {"enabled": True,  "model": 1,  "values": [4, 2, -6, 3, 5, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 0,  "values": [18, 22, 380, 0]},
            {"enabled": True,  "model": 0,  "values": [10, 14, 24, 52]},
        ],
    },
    {
        "id": "avenged_sevenfold",
        "keywords": ["avenged", "a7x", "synyster", "nightmare", "hail to the king", "bat country", "afterlife"],
        "name": "A7X SYNYSTER",
        "role": "heavy",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 1,  "values": [74, 65, 15]},
            {"enabled": True,  "model": 49, "values": [74, 62, 54, 68, 64, 60]},
            {"enabled": True,  "model": 9,  "values": [1, 0, 24, 20]},
            {"enabled": True,  "model": 2,  "values": [62, 12, 30, 90]},
            {"enabled": True,  "model": 0,  "values": [2, -1, 3, 3, 4, 53]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [24, 28, 420, 1]},
            {"enabled": True,  "model": 3,  "values": [18, 22, 32, 54]},
        ],
    },
    {
        "id": "killswitch_metalcore",
        "keywords": ["killswitch", "trivium", "as i lay dying", "bullet for my valentine", "metalcore", "5150", "evh"],
        "name": "5150 METALCORE",
        "role": "heavy",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 1,  "values": [75, 64, 10]},
            {"enabled": True,  "model": 36, "values": [72, 60, 48, 66, 64, 60]},
            {"enabled": True,  "model": 18, "values": [2, 0, 20, 18]},
            {"enabled": True,  "model": 2,  "values": [66, 10, 26, 94]},
            {"enabled": True,  "model": 1,  "values": [3, -2, -2, 3, 4, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 0,  "values": [20, 24, 400, 1]},
            {"enabled": True,  "model": 3,  "values": [14, 16, 26, 50]},
        ],
    },
    {
        "id": "djent_modern",
        "keywords": ["djent", "periphery", "meshuggah", "tesseract", "animals as leaders", "gojira", "spiritbox"],
        "name": "DJENT TIGHT",
        "role": "djent",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 21, "values": [76, 66, 8]},
            {"enabled": True,  "model": 10, "values": [70, 56, 52, 68, 66, 59]},
            {"enabled": True,  "model": 6,  "values": [2, 0, 18, 16]},
            {"enabled": True,  "model": 2,  "values": [72, 8, 22, 96]},
            {"enabled": True,  "model": 1,  "values": [-3, -3, 2, 4, 5, 53]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 0,  "values": [18, 22, 400, 1]},
            {"enabled": True,  "model": 3,  "values": [15, 16, 24, 55]},
        ],
    },
    {
        "id": "system_of_a_down",
        "keywords": ["system of a down", "soad", "chop suey", "toxicity", "malakian"],
        "name": "SOAD CRUNCH",
        "role": "heavy",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 2,  "values": [64, 55, 45]},
            {"enabled": True,  "model": 20, "values": [74, 64, 50, 66, 62, 60]},
            {"enabled": True,  "model": 9,  "values": [1, 3, 25, 20]},
            {"enabled": True,  "model": 2,  "values": [60, 12, 30, 88]},
            {"enabled": True,  "model": 0,  "values": [3, 0, 2, 2, 3, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 0,  "values": [20, 24, 380, 1]},
            {"enabled": True,  "model": 0,  "values": [14, 18, 28, 50]},
        ],
    },
    {
        "id": "doom_stoner",
        "keywords": ["doom", "stoner", "black sabbath", "kyuss", "queens of the stone", "fuzz", "sleep"],
        "name": "STONER DOOM",
        "role": "doom",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 7,  "values": [68, 46, 72]},
            {"enabled": True,  "model": 24, "values": [72, 70, 58, 52, 48, 60]},
            {"enabled": True,  "model": 10, "values": [1, 2, 30, 24]},
            {"enabled": True,  "model": 2,  "values": [54, 18, 42, 82]},
            {"enabled": True,  "model": 0,  "values": [5, 3, 1, -2, -2, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [22, 30, 440, 1]},
            {"enabled": True,  "model": 1,  "values": [20, 30, 48, 45]},
        ],
    },
    {
        "id": "acdc_rock",
        "keywords": ["acdc", "ac/dc", "angus", "back in black", "highway to hell", "thunderstruck"],
        "name": "ACDC PLX100",
        "role": "crunch",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 8,  "values": [56, 52, 68, 64, 58, 68]},
            {"enabled": True,  "model": 5,  "values": [1, 0, 28, 22]},
            {"enabled": True,  "model": 0,  "values": [34]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 3, 2, 1, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 0,  "values": [15, 20, 350, 0]},
            {"enabled": True,  "model": 0,  "values": [14, 18, 26, 52]},
        ],
    },
    {
        "id": "guns_slash",
        "keywords": ["guns", "slash", "sweet child", "november rain", "welcome to the jungle", "j800", "marshall"],
        "name": "SLASH J800",
        "role": "crunch",
        "modules": [
            {"enabled": False, "model": 0,  "values": [50, 55, 50]},
            {"enabled": True,  "model": 1,  "values": [64, 54, 24]},
            {"enabled": True,  "model": 6,  "values": [68, 62, 66, 60, 54, 65]},
            {"enabled": True,  "model": 5,  "values": [1, 0, 26, 20]},
            {"enabled": True,  "model": 0,  "values": [40]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 3,  "values": [24, 30, 410, 1]},
            {"enabled": True,  "model": 1,  "values": [18, 24, 36, 48]},
        ],
    },
    {
        "id": "led_zeppelin",
        "keywords": ["zeppelin", "jimmy page", "whole lotta love", "stairway", "black dog", "kashmir"],
        "name": "ZEPP PAGE",
        "role": "crunch",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 19, "values": [62, 56, 30]},
            {"enabled": True,  "model": 8,  "values": [60, 56, 64, 62, 56, 66]},
            {"enabled": True,  "model": 5,  "values": [1, 2, 32, 26]},
            {"enabled": True,  "model": 0,  "values": [35]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 3,  "values": [22, 26, 360, 1]},
            {"enabled": True,  "model": 0,  "values": [20, 26, 36, 50]},
        ],
    },
    {
        "id": "van_halen",
        "keywords": ["van halen", "evh", "eruption", "panama", "ain't talkin", "brown sound"],
        "name": "VH BROWN SND",
        "role": "crunch",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 2,  "values": [66, 58, 35]},
            {"enabled": True,  "model": 8,  "values": [74, 58, 68, 66, 60, 66]},
            {"enabled": True,  "model": 5,  "values": [1, 0, 22, 18]},
            {"enabled": True,  "model": 0,  "values": [42]},
            {"enabled": True,  "model": 0,  "values": [2, 1, 3, 2, 2, 52]},
            {"enabled": True,  "model": 0,  "values": [28, 45, 25]},
            {"enabled": True,  "model": 3,  "values": [24, 26, 320, 1]},
            {"enabled": True,  "model": 3,  "values": [22, 28, 42, 54]},
        ],
    },
    {
        "id": "grunge_nirvana_aic",
        "keywords": ["nirvana", "cobain", "smells like", "alice in chains", "grunge", "pearl jam", "soundgarden"],
        "name": "GRUNGE 90S",
        "role": "heavy",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 5,  "values": [64, 52, 58]},
            {"enabled": True,  "model": 2,  "values": [54, 62, 58, 64, 56, 64]},
            {"enabled": True,  "model": 2,  "values": [2, 0, 26, 20]},
            {"enabled": True,  "model": 0,  "values": [44]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [38, 52, 50, 45]},
            {"enabled": False, "model": 0,  "values": [20, 24, 380, 1]},
            {"enabled": True,  "model": 0,  "values": [16, 20, 30, 50]},
        ],
    },
    {
        "id": "soda_cerati",
        "keywords": ["soda", "cerati", "de musica ligera", "persiana", "profugos", "crimen", "puente"],
        "name": "CERATI SODA",
        "role": "clean",
        "modules": [
            {"enabled": True,  "model": 6,  "values": [34, 46, 48, 64]},
            {"enabled": False, "model": 5,  "values": [58, 54, 42]},
            {"enabled": True,  "model": 31, "values": [28, 56, 52, 66, 56, 74]},
            {"enabled": True,  "model": 15, "values": [2, 4, 24, 22]},
            {"enabled": True,  "model": 0,  "values": [30]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": True,  "model": 12, "values": [36, 52, 56, 48]},
            {"enabled": True,  "model": 0,  "values": [32, 36, 440, 3]},
            {"enabled": True,  "model": 3,  "values": [24, 32, 48, 56]},
        ],
    },
    {
        "id": "pink_floyd_gilmour",
        "keywords": ["pink floyd", "gilmour", "comfortably numb", "time", "shine on", "wish you were here", "ambient"],
        "name": "GILMOUR LEAD",
        "role": "ambient",
        "modules": [
            {"enabled": True,  "model": 7,  "values": [32, 46, 55, 65]},
            {"enabled": True,  "model": 7,  "values": [66, 54, 62]},
            {"enabled": True,  "model": 34, "values": [52, 60, 56, 62, 56, 68]},
            {"enabled": True,  "model": 17, "values": [1, 1, 28, 24]},
            {"enabled": True,  "model": 0,  "values": [36]},
            {"enabled": True,  "model": 0,  "values": [2, 1, 3, 2, 1, 53]},
            {"enabled": True,  "model": 10, "values": [38, 48, 35]},
            {"enabled": True,  "model": 3,  "values": [34, 42, 490, 3]},
            {"enabled": True,  "model": 1,  "values": [28, 36, 56, 52]},
        ],
    },
    {
        "id": "srv_texas_blues",
        "keywords": ["srv", "stevie ray", "pride and joy", "texas flood", "little wing", "vaughan"],
        "name": "SRV TEXAS BL",
        "role": "blues",
        "modules": [
            {"enabled": False, "model": 6,  "values": [35, 45, 50, 60]},
            {"enabled": True,  "model": 1,  "values": [76, 56, 26]},
            {"enabled": True,  "model": 0,  "values": [54, 58, 56, 64, 54, 68]},
            {"enabled": True,  "model": 1,  "values": [2, 0, 26, 20]},
            {"enabled": True,  "model": 0,  "values": [32]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 1,  "values": [20, 24, 340, 1]},
            {"enabled": True,  "model": 4,  "values": [22, 34, 46, 54]},
        ],
    },
    {
        "id": "john_mayer_blues",
        "keywords": ["mayer", "slow dancing", "gravity", "bonamassa", "bb king", "clapton", "blues"],
        "name": "MAYER BLUES",
        "role": "blues",
        "modules": [
            {"enabled": True,  "model": 6,  "values": [30, 44, 48, 60]},
            {"enabled": True,  "model": 25, "values": [64, 55, 34]},
            {"enabled": True,  "model": 4,  "values": [46, 60, 62, 60, 52, 68]},
            {"enabled": True,  "model": 20, "values": [2, 1, 28, 24]},
            {"enabled": True,  "model": 0,  "values": [30]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [24, 28, 390, 1]},
            {"enabled": True,  "model": 4,  "values": [20, 30, 42, 52]},
        ],
    },
    {
        "id": "guthrie_fusion",
        "keywords": ["guthrie", "govan", "waves", "erotic cakes", "fusion", "fusión", "henderson", "aristocrats"],
        "name": "GOVAN FUSION",
        "role": "fusion",
        "modules": [
            {"enabled": True,  "model": 6,  "values": [28, 44, 46, 58]},
            {"enabled": True,  "model": 19, "values": [62, 56, 30]},
            {"enabled": True,  "model": 39, "values": [62, 58, 64, 62, 58, 64]},
            {"enabled": True,  "model": 16, "values": [1, 0, 26, 20]},
            {"enabled": True,  "model": 0,  "values": [38]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 3, 2, 2, 53]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 2,  "values": [28, 32, 430, 3]},
            {"enabled": True,  "model": 3,  "values": [20, 26, 36, 52]},
        ],
    },
    {
        "id": "shred_satriani_vai",
        "keywords": ["satriani", "vai", "malmsteen", "gilbert", "shred", "always with me", "for the love of god"],
        "name": "VAI SATRIANI",
        "role": "lead",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 13, "values": [66, 58, 34]},
            {"enabled": True,  "model": 18, "values": [68, 58, 62, 64, 60, 62]},
            {"enabled": True,  "model": 16, "values": [1, 0, 24, 20]},
            {"enabled": True,  "model": 2,  "values": [56, 14, 34, 86]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 4, 2, 2, 54]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [32, 38, 450, 3]},
            {"enabled": True,  "model": 3,  "values": [24, 30, 42, 54]},
        ],
    },
    {
        "id": "jazz_warm",
        "keywords": ["jazz", "wes montgomery", "jim hall", "pat metheny", "bossa", "bebop"],
        "name": "JAZZ ARCHTOP",
        "role": "jazz",
        "modules": [
            {"enabled": True,  "model": 6,  "values": [38, 46, 44, 62]},
            {"enabled": False, "model": 1,  "values": [45, 50, 20]},
            {"enabled": True,  "model": 31, "values": [26, 62, 58, 44, 40, 74]},
            {"enabled": True,  "model": 15, "values": [2, 1, 32, 28]},
            {"enabled": True,  "model": 0,  "values": [26]},
            {"enabled": True,  "model": 0,  "values": [2, 2, 0, -3, -4, 54]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [18, 22, 340, 1]},
            {"enabled": True,  "model": 1,  "values": [22, 28, 44, 46]},
        ],
    },
    {
        "id": "funk_clean",
        "keywords": ["funk", "nile rodgers", "cory wong", "vulfpeck", "prince", "disco", "groove"],
        "name": "FUNK NILE",
        "role": "funk",
        "modules": [
            {"enabled": True,  "model": 7,  "values": [22, 56, 68, 66]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 1,  "values": [28, 54, 50, 68, 58, 75]},
            {"enabled": True,  "model": 1,  "values": [2, 4, 24, 20]},
            {"enabled": True,  "model": 0,  "values": [32]},
            {"enabled": True,  "model": 0,  "values": [-2, 0, -2, 3, 4, 55]},
            {"enabled": False, "model": 5,  "values": [48, 55, 50]},
            {"enabled": False, "model": 0,  "values": [18, 20, 320, 1]},
            {"enabled": True,  "model": 0,  "values": [14, 18, 26, 54]},
        ],
    },
    {
        "id": "neosoul_rnb",
        "keywords": ["neo-soul", "neosoul", "r&b", "tom misch", "mateus asato", "isaiah sharkey"],
        "name": "NEOSOUL ASATO",
        "role": "neosoul",
        "modules": [
            {"enabled": True,  "model": 6,  "values": [34, 48, 52, 64]},
            {"enabled": False, "model": 19, "values": [58, 54, 22]},
            {"enabled": True,  "model": 0,  "values": [32, 58, 56, 62, 54, 74]},
            {"enabled": True,  "model": 0,  "values": [4, 1, 26, 22]},
            {"enabled": True,  "model": 0,  "values": [28]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": True,  "model": 11, "values": [32, 44, 52, 38]},
            {"enabled": True,  "model": 1,  "values": [24, 28, 420, 1]},
            {"enabled": True,  "model": 3,  "values": [24, 34, 48, 52]},
        ],
    },
    {
        "id": "acoustic_flamenco",
        "keywords": ["acust", "acúst", "flamenco", "paco", "clasica", "clásica", "fingerstyle", "bolero", "vallenato", "folclor"],
        "name": "ACOUSTIC SIM",
        "role": "acoustic",
        "modules": [
            {"enabled": True,  "model": 6,  "values": [30, 44, 48, 66]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 52, "values": [24, 54, 46, 66, 58, 76]},
            {"enabled": True,  "model": 25, "values": [0, 4, 20, 22]},
            {"enabled": True,  "model": 0,  "values": [24]},
            {"enabled": True,  "model": 0,  "values": [2, -2, -1, 3, 4, 56]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [20, 24, 410, 1]},
            {"enabled": True,  "model": 1,  "values": [22, 32, 44, 56]},
        ],
    },
]


def match_exact_profile(prompt_text: str):
    txt = (prompt_text or "").lower().strip()
    if not txt:
        return None
    best_profile = None
    best_score = 0
    for prof in EXACT_TONE_PROFILES:
        score = 0
        for kw in prof["keywords"]:
            if kw in txt:
                score += len(kw) * 2
        if score > best_score:
            best_score = score
            best_profile = prof
    return best_profile


def detect_role_from_prompt(prompt_text: str, measured_db=None) -> str:
    prof = match_exact_profile(prompt_text)
    if prof:
        return prof["role"]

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


def infer_role_from_preset_object(preset: dict) -> str:
    """Identifica automáticamente el rol de salida de un preset al recibirlo/enviarlo."""
    explicit_role = str(preset.get("role") or "").strip().lower()
    if explicit_role in ROLE_BASE_OUTPUT_SCORE:
        return explicit_role

    name_l = str(preset.get("name") or "").lower()
    if any(k in name_l for k in ["djent", "periphery", "meshuggah"]):
        return "djent"
    if any(k in name_l for k in ["doom", "stoner"]):
        return "doom"
    if any(k in name_l for k in ["metal", "thrash", "a7x", "5150", "grunge"]):
        return "heavy"
    if any(k in name_l for k in ["lead", "shred", "vai", "satriani"]):
        return "lead"
    if any(k in name_l for k in ["fusion", "govan"]):
        return "fusion"
    if any(k in name_l for k in ["acoustic", "flamenco"]):
        return "acoustic"
    if any(k in name_l for k in ["jazz"]):
        return "jazz"
    if any(k in name_l for k in ["funk"]):
        return "funk"
    if any(k in name_l for k in ["neosoul", "r&b"]):
        return "neosoul"
    if any(k in name_l for k in ["blues", "mayer", "srv"]):
        return "blues"
    if any(k in name_l for k in ["clean", "soda", "cerati"]):
        return "clean"
    if any(k in name_l for k in ["ambient", "floyd"]):
        return "ambient"

    mods = preset.get("modules") or []
    ds_on = len(mods) > 1 and bool(mods[1].get("enabled"))
    amp_gain = 40
    if len(mods) > 2 and isinstance(mods[2].get("values"), list) and len(mods[2]["values"]) > 0:
        amp_gain = mods[2]["values"][0]
    if ds_on and amp_gain >= 68:
        return "heavy"
    if amp_gain <= 36:
        return "clean"
    return "crunch"


def estimate_preset_output_score(preset: dict) -> float:
    """Estima la salida relativa (0-100) del preset según su rol y parámetros de AMP/DS/FX/EQ."""
    role = infer_role_from_preset_object(preset)
    base = ROLE_BASE_OUTPUT_SCORE.get(role, 68.0)
    mods = preset.get("modules") or []
    adj = 0.0

    if len(mods) > 1 and mods[1].get("enabled") and isinstance(mods[1].get("values"), list) and len(mods[1]["values"]) > 0:
        adj += (float(mods[1]["values"][0]) - 50.0) * 0.14
    if len(mods) > 2 and isinstance(mods[2].get("values"), list) and len(mods[2]["values"]) > 5:
        adj += (float(mods[2]["values"][5]) - 64.0) * 0.45
    if len(mods) > 5 and mods[5].get("enabled") and isinstance(mods[5].get("values"), list) and len(mods[5]["values"]) > 5:
        adj += (float(mods[5]["values"][5]) - 52.0) * 0.35

    return round(max(20.0, min(98.0, base + adj)), 1)


def apply_pickup_compensation(modules: list, guitar_info: str, role: str) -> list:
    """Ajuste exacto de sonidista según el tipo de pastilla declarado."""
    g = (guitar_info or "").lower()
    if not g.strip():
        return modules

    is_split_or_single = any(k in g for k in ["split", "single", "strat", "tele", "sss", "bobina simple"])
    is_hot_rail = any(k in g for k in ["hot rail", "hotrail", "rail", "alta salida", "emg", "activa"])
    is_humbucker = any(k in g for k in ["humbucker", "hb", "les paul", "hh", "hsh"]) and not is_split_or_single

    out = []
    for i, m in enumerate(modules):
        vals = list(m["values"])
        en = m["enabled"]

        if is_split_or_single:
            if i == 1 and en and len(vals) >= 3:
                vals[0] = clamp_val(vals[0] + 6)
                vals[2] = clamp_val(vals[2] + 5)
            elif i == 2 and len(vals) >= 6:
                vals[0] = clamp_val(vals[0] + 5)
                vals[1] = clamp_val(vals[1] + 5)
                vals[3] = clamp_val(vals[3] - 4)
                vals[5] = clamp_val(vals[5] + 4)
            elif i == 4 and en and len(vals) >= 1:
                vals[0] = clamp_val(vals[0] + 6)
        elif is_hot_rail:
            if i == 2 and len(vals) >= 6:
                if role in ("clean", "jazz", "funk", "neosoul", "acoustic"):
                    vals[0] = clamp_val(vals[0] - 6)
                vals[1] = clamp_val(vals[1] - 4)
                vals[4] = clamp_val(vals[4] + 3)
        elif is_humbucker:
            if i == 2 and len(vals) >= 6 and role in ("clean", "funk", "acoustic"):
                vals[0] = clamp_val(vals[0] - 4)
                vals[3] = clamp_val(vals[3] + 3)

        out.append({"enabled": en, "model": m["model"], "values": vals})
    return out


def generate_preset_name(prompt_text: str, mode_hint: str = "TONE", role: str = None) -> str:
    prof = match_exact_profile(prompt_text)
    if prof and mode_hint in ("TONE", prof["role"].upper()):
        return prof["name"][:14]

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


def apply_volume_balance(modules: list, role: str, target_balance: int, measured_db, uniform_bank: bool = False, target_score: float = 68.0):
    delta = target_balance / 2.0
    audio_offset = 0.0
    if measured_db is not None and measured_db > -80.0:
        diff_db = -18.0 - measured_db
        audio_offset = max(-15.0, min(15.0, diff_db * 0.6))

    quiet_roles = {"clean", "acoustic", "ambient", "jazz", "funk", "neosoul", "reggae", "country", "surf"}
    loud_roles = {"heavy", "djent", "doom", "lead", "fusion"}

    if uniform_bank:
        base_score = ROLE_BASE_OUTPUT_SCORE.get(role, 68.0)
        uniform_shift = (target_score - base_score) * 0.65
    else:
        uniform_shift = 0.0

    balanced = []
    for i, item in enumerate(modules):
        vals = [float(x) for x in item["values"]]
        enabled = bool(item["enabled"])
        model = int(item["model"])

        if role in quiet_roles:
            if i == 0:
                enabled = True
                if len(vals) >= 4:
                    vals[3] = clamp_val(vals[3] + 10 + delta * 0.45 + max(0.0, uniform_shift) * 0.35 + audio_offset * 0.3)
            elif i == 2 and len(vals) >= 6:
                vals[5] = clamp_val(vals[5] + 16 + delta + uniform_shift + audio_offset)
            elif i == 5 and enabled and len(vals) >= 6 and uniform_bank:
                vals[5] = clamp_val(vals[5] + max(-8.0, min(14.0, uniform_shift * 0.45)))
            elif i == 7 and len(vals) >= 1:
                vals[0] = clamp_val(min(vals[0], 32) - delta * 0.2)
            elif i == 8 and len(vals) >= 2:
                vals[1] = clamp_val(min(vals[1], 34) - delta * 0.2)

        elif role in loud_roles:
            if i == 1 and len(vals) >= 1:
                vals[0] = clamp_val(vals[0] - 6 - delta * 0.4 - max(0.0, -uniform_shift) * 0.3 - audio_offset * 0.3)
            elif i == 2 and len(vals) >= 6:
                lead_boost = 4 if role in ("lead", "fusion") else 0
                vals[5] = clamp_val(vals[5] - 6 + lead_boost - delta * 0.6 + uniform_shift - audio_offset * 0.5)
            elif i == 5 and enabled and len(vals) >= 6 and uniform_bank:
                vals[5] = clamp_val(vals[5] + max(-12.0, min(8.0, uniform_shift * 0.4)))

        else:
            if i == 2 and len(vals) >= 6:
                vals[5] = clamp_val(vals[5] + 5 + delta * 0.5 + uniform_shift + audio_offset * 0.5)

        balanced.append({
            "enabled": enabled,
            "model": model,
            "values": [clamp_val(x, -18, 2000) for x in vals],
        })

    return balanced


def equalize_presets_for_export(presets: list, uniform_bank: bool = True, target_balance: int = 16, measured_db=None) -> list:
    """Identifica automáticamente el rol de cada preset y regula la salida del banco antes de enviar/importar."""
    if not presets:
        return []

    enriched = []
    for p in presets[:MAX_BANK_PRESETS]:
        item = {
            "slot": int(p.get("slot", 1)),
            "bank": str(p.get("bank", "1A")),
            "name": str(p.get("name", "PRESET"))[:14],
            "role": infer_role_from_preset_object(p),
            "measured_db": p.get("measured_db", measured_db),
            "guitar": str(p.get("guitar", "")),
            "modules": [
                {
                    "enabled": bool(m.get("enabled", False)),
                    "model": int(m.get("model", 0)),
                    "values": list(m.get("values", [])),
                }
                for m in (p.get("modules") or [])
            ],
        }
        enriched.append(item)

    if not uniform_bank:
        for item in enriched:
            item["modules"] = apply_volume_balance(
                item["modules"],
                item["role"],
                target_balance,
                item["measured_db"],
                uniform_bank=False,
            )
            item["output_score"] = estimate_preset_output_score(item)
            item["level_tag"] = f"Rol {item['role'].upper()} · Nivel {item['output_score']}"
        return enriched

    # En modo banco parejo, llevamos clean/acústica/jazz/funk y distorsión/djent/lead a un objetivo común
    target_common_score = round(66.0 + (target_balance / 30.0) * 6.0, 1)
    target_common_score = max(58.0, min(76.0, target_common_score))

    for item in enriched:
        role = item["role"]
        item["modules"] = apply_volume_balance(
            item["modules"],
            role,
            target_balance,
            item["measured_db"],
            uniform_bank=True,
            target_score=target_common_score,
        )
        # Ajuste fino según la diferencia entre el score estimado del preset y el objetivo común
        current_score = estimate_preset_output_score(item)
        diff = target_common_score - current_score
        mods = item["modules"]
        if len(mods) > 2 and len(mods[2].get("values", [])) >= 6:
            mods[2]["values"][5] = clamp_val(mods[2]["values"][5] + diff * 0.75, 25, 95)
        if len(mods) > 1 and mods[1].get("enabled") and len(mods[1].get("values", [])) >= 1 and diff < -3:
            mods[1]["values"][0] = clamp_val(mods[1]["values"][0] + diff * 0.45, 25, 90)
        if len(mods) > 0 and mods[0].get("enabled") and len(mods[0].get("values", [])) >= 4 and diff > 3:
            mods[0]["values"][3] = clamp_val(mods[0]["values"][3] + diff * 0.45, 30, 92)

        final_score = estimate_preset_output_score(item)
        item["output_score"] = final_score
        item["level_tag"] = f"Parejo ({final_score}/{target_common_score}) · {role.upper()}"

    return enriched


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
    uniform_bank: bool = True,
):
    presets_by_role = {
        "acoustic": [
            {"enabled": True,  "model": 6,  "values": [32, 42, 48, 65]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 52, "values": [24, 54, 46, 66, 58, 74]},
            {"enabled": True,  "model": 25, "values": [0, 4, 20, 22]},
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
            {"enabled": True,  "model": 15, "values": [2, 1, 22, 25]},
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
            {"enabled": True,  "model": 0,  "values": [2, 0, 24, 20]},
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
            {"enabled": True,  "model": 15, "values": [2, 1, 20, 24]},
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
            {"enabled": True,  "model": 15, "values": [2, 1, 22, 22]},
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
            {"enabled": True,  "model": 1,  "values": [2, 0, 22, 20]},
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
            {"enabled": True,  "model": 1,  "values": [2, 0, 22, 20]},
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
            {"enabled": True,  "model": 4,  "values": [2, 0, 28, 22]},
            {"enabled": True,  "model": 0,  "values": [34]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [26, 30, 380, 1]},
            {"enabled": True,  "model": 4,  "values": [20, 28, 38, 52]},
        ],
        "djent": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 21, "values": [72, 62, 12]},
            {"enabled": True,  "model": 10, "values": [72, 60, 48, 66, 62, 58]},
            {"enabled": True,  "model": 6,  "values": [2, 0, 22, 18]},
            {"enabled": True,  "model": 2,  "values": [68, 10, 28, 92]},
            {"enabled": True,  "model": 1,  "values": [-2, -2, 1, 3, 4, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [20, 25, 410, 3]},
            {"enabled": True,  "model": 3,  "values": [16, 20, 28, 50]},
        ],
        "doom": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 7,  "values": [64, 48, 68]},
            {"enabled": True,  "model": 24, "values": [72, 68, 56, 52, 48, 58]},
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
            {"enabled": True,  "model": 39, "values": [62, 58, 64, 64, 58, 62]},
            {"enabled": True,  "model": 16, "values": [1, 0, 26, 20]},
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

    exact_prof = match_exact_profile(prompt_text)

    if exact_prof and exact_prof["role"] == role:
        base_modules = [
            {"enabled": m["enabled"], "model": m["model"], "values": list(m["values"])}
            for m in exact_prof["modules"]
        ]
    elif role in ("heavy", "lead"):
        is_lead = role == "lead"
        base_modules = [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 1,  "values": [72 if is_lead else 70, 62, 16]},
            {"enabled": True,  "model": 36, "values": [70, 60, 52 if is_lead else 46, 66, 62, 60]},
            {"enabled": True,  "model": 18, "values": [2, 0, 24, 20]},
            {"enabled": True,  "model": 2,  "values": [62, 12, 30, 90]},
            {"enabled": True,  "model": 0,  "values": [2, -1, 3 if is_lead else -2, 2, 4, 54 if is_lead else 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [30 if is_lead else 18, 34 if is_lead else 22, 440, 3]},
            {"enabled": True,  "model": 3,  "values": [22 if is_lead else 14, 28 if is_lead else 18, 36, 52]},
        ]
    elif role in presets_by_role:
        base_modules = presets_by_role[role]
    else:
        base_modules = [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 19, "values": [60, 56, 32]},
            {"enabled": True,  "model": 8,  "values": [58, 56, 64, 62, 56, 66]},
            {"enabled": True,  "model": 5,  "values": [1, 0, 28, 22]},
            {"enabled": True,  "model": 0,  "values": [38]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [22, 26, 380, 1]},
            {"enabled": True,  "model": 0,  "values": [18, 24, 34, 52]},
        ]

    pickup_adjusted = apply_pickup_compensation(base_modules, guitar_info, role)
    bank_num = ((slot - 1) // 4) + 1
    ch_let = CHANNELS[(slot - 1) % 4]

    raw_preset = {
        "slot": slot,
        "bank": f"{bank_num}{ch_let}",
        "name": preset_name[:14],
        "role": role,
        "measured_db": measured_db,
        "guitar": guitar_info.strip(),
        "modules": pickup_adjusted,
    }
    return equalize_presets_for_export(
        [raw_preset],
        uniform_bank=uniform_bank,
        target_balance=target_balance,
        measured_db=measured_db,
    )[0]


def run_generation(
    prompt_text: str,
    qty_choice: str,
    guitar_text: str,
    balance_val: int,
    measured_db,
    uniform_bank: bool = True,
    is_random: bool = False,
):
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
                    uniform_bank=uniform_bank,
                )
            )
    else:
        count = 1 if qty_choice.startswith("1") else (2 if qty_choice.startswith("2") else 3)
        count = min(MAX_BANK_PRESETS, max(1, count))
        base_role = detect_role_from_prompt(prompt_text, measured_db)
        seq_roles = [base_role, "blues", "lead"] if base_role in ("clean", "acoustic", "ambient", "jazz", "funk", "neosoul") else [base_role, "lead", "clean"]

        for idx in range(count):
            slot_num = idx + 1
            role_use = base_role if idx == 0 else seq_roles[idx % len(seq_roles)]
            hint = "TONE" if idx == 0 else role_use.upper()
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
                    uniform_bank=uniform_bank,
                )
            )

    st.session_state["generated_presets"] = equalize_presets_for_export(
        generated_list[:MAX_BANK_PRESETS],
        uniform_bank=uniform_bank,
        target_balance=balance_val,
        measured_db=measured_db,
    )


def send_bank_export_without_refresh(
    presets_to_send: list,
    bank_num: int,
    channel_letter: str = None,
    uniform_bank: bool = True,
    target_balance: int = 16,
    measured_db=None,
):
    """Regula automáticamente la salida del banco/preset antes de enviarlo y exportarlo sin refrescar."""
    regulated_presets = equalize_presets_for_export(
        presets_to_send[:MAX_BANK_PRESETS],
        uniform_bank=uniform_bank,
        target_balance=target_balance,
        measured_db=measured_db,
    )
    b = max(1, min(50, int(bank_num)))
    start_slot = (b - 1) * 4 + 1

    if len(regulated_presets) == 4:
        mode = "bank"
        target_val = b
        mapped_presets = []
        for idx, p in enumerate(regulated_presets):
            item = dict(p)
            item["slot"] = start_slot + idx
            item["bank"] = f"{b}{CHANNELS[idx]}"
            mapped_presets.append(item)
    else:
        ch = channel_letter if channel_letter in CHANNELS else "A"
        dest_slot = bank_channel_to_slot(b, ch)
        mode = "single"
        target_val = dest_slot
        item = dict(regulated_presets[0])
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
        "uniformOutput": bool(uniform_bank),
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
    '<div class="hero-sub">Generador por bancos (1 a 4 presets · A, B, C, D) · Detección automática de rol y nivel parejo antes de importar</div>',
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
        uniform_bank_val = st.checkbox(
            "Igualar salida de todo el banco (mismo volumen entre Clean, Distorsión y Djent)",
            value=True,
            help="Detecta automáticamente el estilo de cada preset al generarlo o enviarlo y equilibra limpios, crunch, lead, metal y djent para que suenen parejos.",
        )
    with b_col:
        balance_val = st.slider(
            "Compensación Clean / Acústica / Jazz vs. Distorsión",
            min_value=-20,
            max_value=30,
            value=16,
            help="Equilibra la salida de limpios, acústicas, jazz y funk frente a distorsiones y djent.",
        )
        if uniform_bank_val:
            comp_label = "Salida parejo automática activada por estilo antes de exportar"
            comp_color = "#4ade80"
        elif balance_val >= 15:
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
            run_generation(
                rand_prompt,
                qty_val,
                guitar_val,
                balance_val,
                measured_db,
                uniform_bank=uniform_bank_val,
                is_random=True,
            )
        else:
            p_name = generate_preset_name(rand_prompt, rand_hint, role=rand_role)
            st.session_state["generated_presets"] = [
                build_preset_payload(
                    rand_prompt,
                    guitar_val,
                    1,
                    p_name,
                    role=rand_role,
                    target_balance=balance_val,
                    measured_db=measured_db,
                    uniform_bank=uniform_bank_val,
                )
            ]
        st.toast(f"🎲 Aleatorio: {rand_prompt}")

    if st.button("Generar preset", type="primary"):
        effective_prompt = prompt_val.strip() if prompt_val.strip() else current_placeholder.replace("Ej: ", "")
        run_generation(
            effective_prompt,
            qty_val,
            guitar_val,
            balance_val,
            measured_db,
            uniform_bank=uniform_bank_val,
            is_random=False,
        )

    if "generated_presets" in st.session_state:
        lava_title("Selección por banco y exportación a la Mooer GE150 Max Li")
        presets = equalize_presets_for_export(
            st.session_state["generated_presets"][:MAX_BANK_PRESETS],
            uniform_bank=uniform_bank_val,
            target_balance=balance_val,
            measured_db=measured_db,
        )
        resumen_items = [f"{p['bank']} ({p['name']} · {p['role'].upper()})" for p in presets]
        st.success(f"Generado y regulado ({len(presets)}/4 máx.): {', '.join(resumen_items)}")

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
                help="Regula la salida del banco y envía a la pedalera si está conectada por WebHID.",
                use_container_width=True,
            ):
                send_bank_export_without_refresh(
                    presets,
                    selected_bank,
                    chosen_channel,
                    uniform_bank=uniform_bank_val,
                    target_balance=balance_val,
                    measured_db=measured_db,
                )

        for p in presets:
            lvl_text = p.get("level_tag") or f"Rol {p['role'].upper()} · Nivel {estimate_preset_output_score(p)}"
            st.markdown(
                f"**Canal {p['bank']} — `{p['name']}`** · Estilo detectado: `{p['role']}` "
                f"<span class='level-pill'>{lvl_text}</span>",
                unsafe_allow_html=True,
            )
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
        import datetime as _dt
        _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), STUDIO_FILENAME)
        st.caption(f"Archivo cargado: {STUDIO_FILENAME} · modificado {_dt.datetime.fromtimestamp(os.path.getmtime(_p)):%Y-%m-%d %H:%M:%S}")
        components.html(studio_html, height=1120, scrolling=True)
    else:
        st.warning("No se encontró `mooerig_studio.html` junto a `app.py` en el repositorio.")
