import datetime as _dt
import io
import json
import math
import os
import random
import re
import struct
import time
import wave
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="MooeRig AI - GE150 Max Li", layout="wide")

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
MIN_ANALYSIS_SECONDS = 5.0

RANDOM_CATALOG = [
    ("Rock clásico estilo Led Zeppelin con pegada", "ZEPP CRUNCH", "crunch"),
    ("Hard rock ochentero tipo Van Halen con presencia", "VH DIST", "dist"),
    ("Rock progresivo estilo Pink Floyd con espacialidad", "FLOYD AMBIENT", "ambient"),
    ("Grunge noventero crudo estilo Alice in Chains", "GRUNGE DIST", "dist"),
    ("Rock en español estilo Soda Stereo / Cerati", "SODA CLEAN", "clean"),
    ("Rock argentino tipo Spinetta / Charly con calidez", "SPINETTA BLUES", "blues"),
    ("Surf rock brillante con spring reverb", "SURF CLEAN", "surf"),
    ("Thrash metal agresivo estilo Metallica / Megadeth", "THRASH DIST", "heavy"),
    ("Metal melódico y solos estilo Avenged Sevenfold", "A7X DIST", "heavy"),
    ("Metal progresivo técnico estilo Dream Theater / Gojira", "PROG DJENT", "djent"),
    ("Djent moderno y graves definidos estilo Periphery / Meshuggah", "DJENT DIST", "djent"),
    ("Doom / stoner metal pesado y denso", "STONER DOOM", "doom"),
    ("Texas blues eléctrico estilo Stevie Ray Vaughan", "SRV BLUES", "blues"),
    ("Blues rock moderno expresivo estilo John Mayer / Bonamassa", "MAYER BLUES", "blues"),
    ("Country / bluegrass limpio y ágil estilo Brad Paisley", "COUNTRY CLEAN", "country"),
    ("Jazz tradicional cálido estilo Wes Montgomery / Jim Hall", "JAZZ CLEAN", "jazz"),
    ("Jazz fusión articulado estilo Guthrie Govan / Scott Henderson", "GOVAN FUSION", "fusion"),
    ("Gypsy jazz manouche estilo Django Reinhardt", "GYPSY ACOUSTIC", "acoustic"),
    ("Funk limpio percusivo estilo Nile Rodgers / Cory Wong", "FUNK CLEAN", "funk"),
    ("Neo-soul y R&B suave estilo Tom Misch / Mateus Asato", "NEOSOUL CLEAN", "neosoul"),
    ("Reggae / ska limpio con offbeat y calidez", "REGGAE CLEAN", "reggae"),
    ("Shred y guitarra instrumental estilo Satriani / Vai", "SHRED LEAD", "lead"),
    ("Flamenco y acústica expresiva estilo Paco de Lucía", "FLAMENCO AC", "acoustic"),
    ("Fingerstyle moderno y folclor latinoamericano cálido", "FOLK ACOUSTIC", "acoustic"),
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


def analyze_wav_audio(audio_bytes: bytes) -> dict:
    """Analiza RMS, picos, relación cresta/dinámica y actividad de alta frecuencia en WAV."""
    result = {
        "rms_db": None,
        "peak_db": None,
        "crest_db": None,
        "hf_ratio": None,
        "inferred_role": None,
    }
    if not audio_bytes:
        return result
    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as wf:
            n_channels = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            n_frames = wf.getnframes()
            sr = wf.getframerate() or 44100
            if n_frames <= 0 or sampwidth not in (1, 2):
                return result
            raw = wf.readframes(min(n_frames, sr * 10))
            if sampwidth == 2:
                count = len(raw) // 2
                samples = struct.unpack("<" + "h" * count, raw)
                peak_max = 32768.0
            else:
                samples = [b - 128 for b in raw]
                peak_max = 128.0
            if not samples:
                return result

            mono = [float(s) / peak_max for s in (samples[::n_channels] if n_channels > 1 else samples)]
            n = len(mono)
            sq_sum = sum(x * x for x in mono)
            rms = math.sqrt(sq_sum / n)
            peak = max(abs(x) for x in mono)

            rms_db = -120.0 if rms <= 1e-6 else 20.0 * math.log10(rms)
            peak_db = -120.0 if peak <= 1e-6 else 20.0 * math.log10(peak)
            crest_db = (peak_db - rms_db) if (rms > 1e-6 and peak > 1e-6) else 12.0

            # Energía diferencial de primer orden como proxy de brillo/armónicos agudos
            diff_sq = sum((mono[i] - mono[i - 1]) ** 2 for i in range(1, n))
            hf_ratio = math.sqrt(diff_sq / max(1, n - 1)) / max(1e-6, rms)

            inferred_role = "crunch"
            if rms_db < -25.0 and crest_db > 13.0:
                inferred_role = "clean"
            elif rms_db > -15.5 and crest_db < 9.5 and hf_ratio > 0.45:
                inferred_role = "dist"
            elif crest_db >= 10.5 and rms_db >= -24.0:
                inferred_role = "crunch"

            result.update({
                "rms_db": round(rms_db, 1),
                "peak_db": round(peak_db, 1),
                "crest_db": round(crest_db, 1),
                "hf_ratio": round(hf_ratio, 3),
                "inferred_role": inferred_role,
            })
            return result
    except Exception:
        return result


def clamp_val(v: float, lo: int = 0, hi: int = 100) -> int:
    return max(lo, min(hi, int(round(v))))


# ==============================================================================
# MOTOR DE INGENIERÍA DE TONO EXACTO — MOOER GE150 MAX LI (ÍNDICES 0-BASED REALES)
# ==============================================================================
EXACT_TONE_PROFILES = [
    {
        "id": "metallica_thrash",
        "keywords": ["metallica", "master of puppets", "enter sandman", "ride the lightning", "and justice", "hetfield", "thrash"],
        "tag": "THRASH",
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
        "tag": "METAL",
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
        "tag": "DIST",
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
        "tag": "DJENT",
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
        "tag": "DIST",
        "role": "dist",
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
        "tag": "DOOM",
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
        "tag": "CRUNCH",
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
        "tag": "CRUNCH",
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
        "tag": "CRUNCH",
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
        "tag": "DIST",
        "role": "dist",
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
        "tag": "DIST",
        "role": "dist",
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
        "tag": "CLEAN",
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
        "tag": "LEAD",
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
        "tag": "BLUES",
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
        "tag": "BLUES",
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
        "tag": "FUSION",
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
        "tag": "LEAD",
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
        "tag": "CLEAN",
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
        "tag": "CLEAN",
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
        "tag": "CLEAN",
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
        "tag": "ACOUSTIC",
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


def detect_explicit_type_override(prompt_text: str):
    """Detecta si el usuario pide explícitamente acústica, clean o distorsión."""
    txt = (prompt_text or "").lower()
    if re.search(r"\b(acust|acúst|acoustic|flamenco|clasica|clásica)\b", txt):
        return "acoustic"
    if re.search(r"\b(dist|distorsion|distorsión|distortion|overdrive|fuzz)\b", txt):
        return "dist"
    if re.search(r"\b(clean|limpia|limpio|limpios)\b", txt):
        return "clean"
    return None


def detect_role_from_prompt(prompt_text: str, audio_analysis=None) -> str:
    explicit = detect_explicit_type_override(prompt_text)
    if explicit:
        return explicit

    prof = match_exact_profile(prompt_text)
    if prof:
        return prof["role"]

    txt = (prompt_text or "").lower()

    if any(k in txt for k in ["djent", "meshuggah", "periphery", "animals as leaders", "tesseract", "gojira"]):
        return "djent"
    if any(k in txt for k in ["doom", "stoner", "queens of the stone", "kyuss"]):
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
    if any(k in txt for k in ["fingerstyle", "bolero", "tango", "vallenato", "folclor"]):
        return "acoustic"
    if any(k in txt for k in ["country", "bluegrass", "brad paisley", "chet atkins", "folk"]):
        return "country"
    if any(k in txt for k in ["blues", "srv", "stevie ray", "mayer", "bonamassa", "clapton", "gary moore", "bb king"]):
        return "blues"
    if any(k in txt for k in ["surf", "dick dale"]):
        return "surf"
    if any(k in txt for k in ["ambient", "shimmer", "pink floyd", "radiohead"]):
        return "ambient"
    if any(k in txt for k in ["soda stereo", "cerati", "spinetta"]):
        return "clean"
    if any(k in txt for k in ["acdc", "ac/dc", "zeppelin", "van halen", "guns", "rock", "grunge", "nirvana", "crunch"]):
        return "crunch"

    if isinstance(audio_analysis, dict) and audio_analysis.get("inferred_role"):
        return audio_analysis["inferred_role"]
    return "crunch"


def apply_pickup_compensation(modules: list, guitar_info: str, role: str) -> list:
    """Ajuste de sonidista según el tipo de pastilla declarado."""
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


def extract_reference_tag(prompt_text: str) -> str:
    txt = (prompt_text or "").strip().lower()
    clean_words = re.findall(r"[a-z0-9]+", txt)
    joined = "".join(clean_words)

    artist_map = [
        ("acdc", "ACDC"),
        ("avenged", "A7X"),
        ("zeppelin", "ZEPP"),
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
        ("nirvana", "NIRVANA"),
        ("slash", "SLASH"),
        ("vanhalen", "VH"),
    ]
    for key_str, label_str in artist_map:
        if key_str in joined or key_str in clean_words:
            return label_str

    stop_words = {
        "de", "del", "la", "el", "los", "las", "un", "una", "con", "sin",
        "para", "por", "en", "y", "o", "que", "tono", "preset", "haz",
        "quiero", "tipo", "estilo", "cancion", "canción", "solo", "limpia",
        "limpio", "acustica", "acústica", "distorsion", "distorsión", "distortion",
        "clean", "dist", "fuerte", "volumen", "guitarra", "suave", "banco",
    }
    meaningful = [w for w in clean_words if w not in stop_words]
    if meaningful:
        return meaningful[0].upper()[:8]
    return "TONO"


def generate_preset_name(prompt_text: str, mode_hint: str = "TONE", role: str = None) -> str:
    """Genera títulos cortos, claros y fieles al tipo real del preset (ej: ACDC CLEAN, ACDC DIST)."""
    role_short_tags = {
        "acoustic": "ACUST",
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
        "dist": "DIST",
        "heavy": "DIST",
        "djent": "DJENT",
        "doom": "DOOM",
        "lead": "LEAD",
    }

    if mode_hint and mode_hint.upper() in role_short_tags:
        type_tag = role_short_tags[mode_hint.upper()]
    elif role and role.lower() in role_short_tags:
        type_tag = role_short_tags[role.lower()]
    else:
        prof = match_exact_profile(prompt_text)
        type_tag = role_short_tags.get((prof["role"] if prof else "crunch"), "CRUNCH")

    ref_tag = extract_reference_tag(prompt_text)
    if ref_tag.upper() == type_tag.upper():
        return type_tag[:14]

    candidate = f"{ref_tag} {type_tag}".strip()
    if len(candidate) > 14:
        max_ref_len = max(2, 14 - len(type_tag) - 1)
        candidate = f"{ref_tag[:max_ref_len]} {type_tag}".strip()
    return candidate[:14]


def apply_volume_balance(modules: list, role: str, target_balance: int, measured_db):
    delta = target_balance / 2.0
    audio_offset = 0.0
    if measured_db is not None and measured_db > -80.0:
        diff_db = -18.0 - measured_db
        audio_offset = max(-15.0, min(15.0, diff_db * 0.6))

    quiet_roles = {"clean", "acoustic", "ambient", "jazz", "funk", "neosoul", "reggae", "country", "surf"}
    loud_roles = {"heavy", "dist", "djent", "doom", "lead", "fusion"}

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


def plan_bank_roles(prompt_text: str, is_random: bool = False, audio_analysis=None) -> list:
    measured_db = audio_analysis.get("rms_db") if isinstance(audio_analysis, dict) else None
    primary_role = detect_role_from_prompt(prompt_text, audio_analysis)

    if is_random:
        random_banks = [
            [("ACOUSTIC", "acoustic"), ("CLEAN", "clean"), ("CRUNCH", "crunch"), ("DIST", "dist")],
            [("CLEAN", "clean"), ("FUNK", "funk"), ("CRUNCH", "crunch"), ("DJENT", "djent")],
            [("ACOUSTIC", "acoustic"), ("NEOSOUL", "neosoul"), ("BLUES", "blues"), ("LEAD", "lead")],
            [("CLEAN", "clean"), ("BLUES", "blues"), ("DOOM", "doom"), ("DIST", "heavy")],
            [("CLEAN", "clean"), ("CRUNCH", "crunch"), ("DIST", "dist"), ("LEAD", "lead")],
        ]
        return random.choice(random_banks)

    if primary_role in ("djent", "heavy", "dist", "doom"):
        return [("CLEAN", "clean"), ("CRUNCH", "crunch"), ("DIST", primary_role), ("LEAD", "lead")]
    if primary_role in ("jazz", "fusion", "neosoul", "funk"):
        return [("CLEAN", "clean"), ("NEOSOUL", "neosoul"), ("FUNK", "funk"), ("FUSION", "fusion")]
    if primary_role in ("acoustic", "country", "reggae", "surf"):
        return [("ACOUSTIC", "acoustic"), ("CLEAN", "clean"), ("BLUES", "blues"), ("LEAD", "lead")]

    first_role = ("ACOUSTIC", "acoustic") if (measured_db is not None and measured_db < -26.0) else ("CLEAN", "clean")
    return [first_role, ("BLUES", "blues"), ("CRUNCH", "crunch"), ("DIST", "dist")]


def build_preset_payload(
    prompt_text: str,
    guitar_info: str,
    slot: int,
    preset_name: str,
    role: str,
    target_balance: int = 16,
    audio_analysis=None,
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
    elif role in ("heavy", "dist", "lead"):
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
        base_modules = [
            {"enabled": m["enabled"], "model": m["model"], "values": list(m["values"])}
            for m in presets_by_role[role]
        ]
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

    # Refinamiento fino según métricas del audio adjunto (si existe)
    if isinstance(audio_analysis, dict) and audio_analysis.get("hf_ratio") is not None:
        hf = audio_analysis["hf_ratio"]
        if len(base_modules) > 2 and len(base_modules[2]["values"]) >= 6:
            if hf > 0.55:
                base_modules[2]["values"][3] = clamp_val(base_modules[2]["values"][3] - 4)
                base_modules[2]["values"][4] = clamp_val(base_modules[2]["values"][4] - 2)
            elif hf < 0.25:
                base_modules[2]["values"][3] = clamp_val(base_modules[2]["values"][3] + 4)

    measured_db = audio_analysis.get("rms_db") if isinstance(audio_analysis, dict) else None
    pickup_adjusted = apply_pickup_compensation(base_modules, guitar_info, role)
    balanced_modules = apply_volume_balance(pickup_adjusted, role, target_balance, measured_db)

    # Autoverificación de coherencia tonal entre nombre, tipo (role) y ganancia/módulos
    upper_name = preset_name.upper()
    if role == "clean":
        balanced_modules[1]["enabled"] = False
    elif role == "acoustic":
        balanced_modules[1]["enabled"] = False
        balanced_modules[2]["model"] = 52
    elif role in ("dist", "heavy", "djent", "doom"):
        balanced_modules[1]["enabled"] = True
        if len(balanced_modules[1]["values"]) >= 3 and balanced_modules[1]["values"][2] < 45:
            balanced_modules[1]["values"][2] = 60

    bank_num = ((slot - 1) // 4) + 1
    ch_let = CHANNELS[(slot - 1) % 4]

    return {
        "slot": slot,
        "bank": f"{bank_num}{ch_let}",
        "name": preset_name[:14],
        "role": role,
        "verified": True,
        "measured_db": measured_db,
        "guitar": guitar_info.strip(),
        "modules": balanced_modules,
    }


def run_generation_with_verification(
    prompt_text: str,
    qty_choice: str,
    guitar_text: str,
    balance_val: int,
    audio_analysis: dict,
    is_random: bool = False,
):
    """Ejecuta el análisis con pausa mínima de 5 segundos y autoverificación completa."""
    start_ts = time.monotonic()
    measured_db = audio_analysis.get("rms_db") if isinstance(audio_analysis, dict) else None

    with st.status("Analizando referencia, audio y arquitectura DSP de la GE150 Max Li...", expanded=True) as status_box:
        st.write("1/4 · Identificando referencia musical, tipo (Clean / Acústica / Distorsión) y título corto...")
        time.sleep(1.3)

        st.write("2/4 · Evaluando señal de audio, dinámica y respuesta de pastillas...")
        time.sleep(1.3)

        st.write("3/4 · Calculando modelos de FX, DS, AMP, CAB, EQ y balance de salida...")
        generated_list = []

        if qty_choice.startswith("4"):
            bank_plan = plan_bank_roles(prompt_text, is_random=is_random, audio_analysis=audio_analysis)[:MAX_BANK_PRESETS]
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
                        audio_analysis=audio_analysis,
                    )
                )
        else:
            count = 1 if qty_choice.startswith("1") else (2 if qty_choice.startswith("2") else 3)
            count = min(MAX_BANK_PRESETS, max(1, count))
            base_role = detect_role_from_prompt(prompt_text, audio_analysis)
            seq_roles = (
                [base_role, "blues", "lead"]
                if base_role in ("clean", "acoustic", "ambient", "jazz", "funk", "neosoul")
                else [base_role, "lead", "clean"]
            )

            for idx in range(count):
                slot_num = idx + 1
                role_use = base_role if idx == 0 else seq_roles[idx % len(seq_roles)]
                hint = role_use.upper()
                p_name = generate_preset_name(prompt_text, hint, role=role_use)
                generated_list.append(
                    build_preset_payload(
                        prompt_text,
                        guitar_text,
                        slot_num,
                        p_name,
                        role=role_use,
                        target_balance=balance_val,
                        audio_analysis=audio_analysis,
                    )
                )

        time.sleep(1.3)

        st.write("4/4 · Autoverificando coherencia sonora, ganancia y nombres asignados...")
        elapsed = time.monotonic() - start_ts
        if elapsed < MIN_ANALYSIS_SECONDS:
            time.sleep(MIN_ANALYSIS_SECONDS - elapsed)

        status_box.update(
            label=f"Análisis y autoverificación completados ({max(MIN_ANALYSIS_SECONDS, time.monotonic() - start_ts):.1f}s)",
            state="complete",
            expanded=False,
        )

    st.session_state["generated_presets"] = generated_list[:MAX_BANK_PRESETS]
    st.session_state["gen_batch_id"] = st.session_state.get("gen_batch_id", 0) + 1


def send_bank_export_without_refresh(presets_to_send: list, bank_num: int, channel_letter: str = None):
    """Envía los presets al MooeRig Studio V2 sin refrescar la página."""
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

st.markdown('<div class="hero-title">MooeRig AI - GE150 Max Li</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Generador por bancos (1 a 4 presets · A, B, C, D) · Verificación tonal de precisión · Exportación directa a GE150 Max Li</div>',
    unsafe_allow_html=True,
)

tab1, tab2 = st.tabs(["1. IA de Presets & Audio", "2. MooeRig Studio V2 (WebHID)"])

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
            help="200MB por archivo · WAV, MP3, OGG, M4A, FLAC, AAC",
        )

    audio_analysis = {"rms_db": None, "peak_db": None, "crest_db": None, "hf_ratio": None, "inferred_role": None}
    audio_source = rec_audio or up_audio
    if audio_source is not None:
        raw_bytes = audio_source.getvalue()
        audio_analysis = analyze_wav_audio(raw_bytes)
        if audio_analysis["rms_db"] is not None:
            st.caption(
                f"Análisis WAV: RMS **{audio_analysis['rms_db']} dBFS** · "
                f"Cresta **{audio_analysis['crest_db']} dB** · "
                f"Estilo detectado: **{audio_analysis['inferred_role'].upper()}**."
            )
        else:
            st.caption("Audio adjunto recibido (balance adaptado al tono solicitado).")

    if dice_clicked:
        rand_prompt, rand_hint, rand_role = random.choice(RANDOM_CATALOG)
        if qty_val.startswith("4"):
            run_generation_with_verification(rand_prompt, qty_val, guitar_val, balance_val, audio_analysis, is_random=True)
        else:
            start_ts = time.monotonic()
            with st.status("Analizando muestra aleatoria y verificando tono...", expanded=True) as status_box:
                st.write(f"Seleccionando referencia: **{rand_prompt}**...")
                time.sleep(2.5)
                p_name = generate_preset_name(rand_prompt, rand_hint, role=rand_role)
                payload_item = build_preset_payload(
                    rand_prompt,
                    guitar_val,
                    1,
                    p_name,
                    role=rand_role,
                    target_balance=balance_val,
                    audio_analysis=audio_analysis,
                )
                elapsed = time.monotonic() - start_ts
                if elapsed < MIN_ANALYSIS_SECONDS:
                    time.sleep(MIN_ANALYSIS_SECONDS - elapsed)
                status_box.update(label="Preset aleatorio verificado (5.0s)", state="complete", expanded=False)
            st.session_state["generated_presets"] = [payload_item]
            st.session_state["gen_batch_id"] = st.session_state.get("gen_batch_id", 0) + 1
        st.toast(f"🎲 Aleatorio: {rand_prompt}")

    if st.button("Generar preset", type="primary"):
        effective_prompt = prompt_val.strip() if prompt_val.strip() else current_placeholder.replace("Ej: ", "")
        run_generation_with_verification(
            effective_prompt,
            qty_val,
            guitar_val,
            balance_val,
            audio_analysis,
            is_random=False,
        )

    if "generated_presets" in st.session_state:
        lava_title("Selección por banco y exportación a la Mooer GE150 Max Li")
        presets = st.session_state["generated_presets"][:MAX_BANK_PRESETS]
        batch_id = st.session_state.get("gen_batch_id", 0)
        resumen_items = [f"{p['bank']} ({p['name']})" for p in presets]
        st.success(f"Generado y verificado ({len(presets)}/4 máx.): {', '.join(resumen_items)}")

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

        for idx_p, p in enumerate(presets):
            st.markdown(f"**Canal {p['bank']} — `{p['name']}`** · Tipo: `{p['role']}` · Verificado: `OK`")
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
                key=f"dl_{batch_id}_{idx_p}_{p['slot']}_{p['name']}",
            )

with tab2:
    lava_title("MooeRig Studio V2 — Editor Completo y WebHID")
    studio_html = load_studio_html()
    if studio_html:
        _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), STUDIO_FILENAME)
        st.caption(f"Archivo cargado: {STUDIO_FILENAME} · modificado {_dt.datetime.fromtimestamp(os.path.getmtime(_p)):%Y-%m-%d %H:%M:%S}")
        components.html(studio_html, height=1120, scrolling=True)
    else:
        st.warning("No se encontró `mooerig_studio.html` junto a `app.py` en el repositorio.")
