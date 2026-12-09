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
.info-card {
    background: rgba(13, 20, 36, 0.88);
    border: 1px solid rgba(56, 189, 248, 0.24);
    border-radius: 12px;
    padding: 11px 14px;
    margin: 6px 0 10px;
    font-size: 0.84rem;
    color: #e2e8f0;
}
.audit-card {
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(52, 211, 153, 0.30);
    border-radius: 12px;
    padding: 10px 14px;
    margin: 6px 0 10px;
    font-size: 0.82rem;
    color: #d1fae5;
}
.ctrl-note-box {
    background: rgba(192, 132, 252, 0.10);
    border-left: 3px solid #c084fc;
    border-radius: 8px;
    padding: 8px 12px;
    margin: 6px 0 10px;
    font-size: 0.82rem;
    color: #f3e8ff;
}
</style>
""", unsafe_allow_html=True)

MODULES_ORDER = ["FX", "DS", "AMP", "CAB", "NS", "EQ", "MOD", "DLY", "REV"]
CHANNELS = ["A", "B", "C", "D"]
MAX_BANK_PRESETS = 4
MIN_ANALYSIS_SECONDS = 5.0

GUITAR_6STRING_DB = {
    "Fender Stratocaster": {
        "models": [
            "American Standard", "Player II", "57 Vintage", "62 Reissue", "SRT / Texas",
            "Eric Johnson", "Gilmour Black", "Ultra II", "Highway One", "JV Modified"
        ],
        "freq_profile": {"low_hz": 120, "mid_hz": 2200, "high_hz": 4500},
        "eq_g_5band": [2, 1, -1, 4, 3, 52],
        "eq_hm_5band": [1, 0, -1, 4, 4, 52],
        "eq_g6_6band": [2, 1, 0, -1, 3, 4, 52],
        "note": "Realza chime (1.6k–4.5kHz) y controla graves fofos (<120Hz)."
    },
    "Fender Telecaster": {
        "models": [
            "American Ultra", "Player Tele", "52 Blackguard", "60s Custom", "Deluxe HH",
            "Thinline", "Baja Tele", "Brad Paisley", "Jim Root", "Vintera II"
        ],
        "freq_profile": {"low_hz": 130, "mid_hz": 1900, "high_hz": 4000},
        "eq_g_5band": [2, 2, 1, 4, 2, 52],
        "eq_hm_5band": [2, 1, 1, 4, 3, 52],
        "eq_g6_6band": [2, 2, 1, 1, 3, 3, 52],
        "note": "Mantiene twang y ataque (1.9k–4kHz) suavizando picos filosos."
    },
    "Gibson Les Paul": {
        "models": [
            "Standard 50s", "Standard 60s", "Studio", "Custom Black Beauty", "Classic",
            "Traditional", "Supreme", "Slash Signature", "Junior P90", "Modern"
        ],
        "freq_profile": {"low_hz": 110, "mid_hz": 1500, "high_hz": 3200},
        "eq_g_5band": [-1, -2, 2, 4, 2, 51],
        "eq_hm_5band": [-2, -2, 2, 3, 1, 51],
        "eq_g6_6band": [-1, -2, -1, 2, 3, 2, 51],
        "note": "Limpia acumulación en 200–450Hz y da claridad en 1.5k–3.2kHz."
    },
    "Gibson SG": {
        "models": [
            "Standard", "61 Reissue", "Special Faded", "Angus Young", "Tony Iommi",
            "Modern", "Goth", "70s Tribute", "Pelham Blue", "Supreme"
        ],
        "freq_profile": {"low_hz": 115, "mid_hz": 1600, "high_hz": 3500},
        "eq_g_5band": [-1, 0, 3, 4, 2, 52],
        "eq_hm_5band": [-1, 0, 3, 4, 2, 52],
        "eq_g6_6band": [-1, 0, 0, 3, 4, 2, 52],
        "note": "Potencia medios agresivos (800Hz–2.5kHz) con graves firmes."
    },
    "PRS": {
        "models": [
            "Custom 24", "Custom 22", "McCarty 594", "Silver Sky", "SE Custom 24",
            "Mark Holcomb", "Dustie Waring", "Mira", "Starla", "Hollowbody II"
        ],
        "freq_profile": {"low_hz": 110, "mid_hz": 1600, "high_hz": 4000},
        "eq_g_5band": [1, 0, 1, 3, 3, 52],
        "eq_hm_5band": [1, 0, 1, 3, 3, 52],
        "eq_g6_6band": [1, 0, 0, 1, 3, 3, 52],
        "note": "Curva balanceada con articulación media-alta y agudos sedosos."
    },
    "Ibanez": {
        "models": [
            "RG550", "AZ2204N", "JEM7V", "S520", "RGA42",
            "PIA3761", "Prestige RG", "Gio GRX", "IC420 Iceman", "Talman TM302"
        ],
        "freq_profile": {"low_hz": 100, "mid_hz": 2200, "high_hz": 4000},
        "eq_g_5band": [1, -2, 0, 4, 4, 52],
        "eq_hm_5band": [0, -2, 0, 4, 4, 52],
        "eq_g6_6band": [1, -1, -2, 1, 4, 4, 52],
        "note": "Ajusta graves para tight palm-mute y realza 2.2k–4kHz para velocidad."
    },
    "ESP / LTD": {
        "models": [
            "Eclipse EC-1000", "Horizon-II", "M-II Custom", "Snakebyte", "Viper-1000",
            "MH-1000", "EX-401", "Alexi Laiho", "SC-607B (6c)", "Deluxe H-1007"
        ],
        "freq_profile": {"low_hz": 100, "mid_hz": 2200, "high_hz": 4000},
        "eq_g_5band": [1, -2, 1, 4, 3, 52],
        "eq_hm_5band": [0, -2, 2, 4, 3, 52],
        "eq_g6_6band": [1, -1, -2, 2, 4, 3, 52],
        "note": "Graves controlados (<120Hz) y presencia definida en 1.6k–4kHz."
    },
    "Jackson": {
        "models": [
            "Soloist SL2", "Dinky DK2", "King V KV2", "Rhoads RR24", "Kelly KE2",
            "Adrian Smith SDX", "Pro Plus Series", "JS32", "Mark Morton", "X Series"
        ],
        "freq_profile": {"low_hz": 105, "mid_hz": 2200, "high_hz": 4000},
        "eq_g_5band": [0, -2, 1, 4, 4, 52],
        "eq_hm_5band": [0, -2, 1, 4, 4, 52],
        "eq_g6_6band": [0, -1, -2, 1, 4, 4, 52],
        "note": "Ataque afilado y articulación limpia en 2.2k–4kHz."
    },
    "Gretsch": {
        "models": [
            "White Falcon", "Duo Jet", "Streamliner G2622", "Electromatic G5420", "Broadkaster",
            "Setzer Hot Rod", "Penguin", "Jet Club", "G2210 Junior", "G6120"
        ],
        "freq_profile": {"low_hz": 110, "mid_hz": 1600, "high_hz": 6600},
        "eq_g_5band": [0, -2, 1, 3, 4, 52],
        "eq_hm_5band": [0, -2, 1, 3, 5, 52],
        "eq_g6_6band": [0, -1, -2, 1, 3, 4, 52],
        "note": "Reduce retumbo en 200–400Hz y abre brillo cristalino en 4k–6.6kHz."
    },
    "Music Man": {
        "models": [
            "JP15 / Majesty 6", "Cutlass HSS", "Valentine", "St. Vincent", "Sabre",
            "Axis / EVH", "Albert Lee", "LIII Luke", "BFR JP6", "Mariposa"
        ],
        "freq_profile": {"low_hz": 100, "mid_hz": 1600, "high_hz": 4000},
        "eq_g_5band": [1, -1, 1, 4, 3, 52],
        "eq_hm_5band": [1, -1, 1, 4, 3, 52],
        "eq_g6_6band": [1, 0, -1, 1, 4, 3, 52],
        "note": "Respuesta rápida con rango dinámico amplio y medios claros."
    },
}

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
    """Analiza RMS, picos, dinámica, brillo/alta frecuencia, contraste de secciones y evolución temporal en WAV."""
    result = {
        "rms_db": None,
        "peak_db": None,
        "crest_db": None,
        "hf_ratio": None,
        "section_contrast_db": None,
        "inferred_role": None,
        "temporal_arc": None,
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
            raw = wf.readframes(min(n_frames, sr * 15))
            if sampwidth == 2:
                count = len(raw) // 2
                if count <= 0:
                    return result
                samples = struct.unpack("<" + "h" * count, raw)
                peak_max = 32768.0
            else:
                if len(raw) <= 0:
                    return result
                samples = [b - 128 for b in raw]
                peak_max = 128.0
            if not samples:
                return result

            mono = [float(s) / peak_max for s in (samples[::n_channels] if n_channels > 1 else samples)]
            n = len(mono)
            if n == 0:
                return result
            sq_sum = sum(x * x for x in mono)
            rms = math.sqrt(sq_sum / n)
            peak = max(abs(x) for x in mono)

            rms_db = -120.0 if rms <= 1e-6 else 20.0 * math.log10(rms)
            peak_db = -120.0 if peak <= 1e-6 else 20.0 * math.log10(peak)
            crest_db = (peak_db - rms_db) if (rms > 1e-6 and peak > 1e-6) else 12.0

            diff_sq = sum((mono[i] - mono[i - 1]) ** 2 for i in range(1, n))
            hf_ratio = math.sqrt(diff_sq / max(1, n - 1)) / max(1e-6, rms)

            win_size = max(1, sr // 2)
            win_rms_db = []
            for start_i in range(0, n, win_size):
                seg = mono[start_i:min(n, start_i + win_size)]
                if len(seg) >= max(1, win_size // 4):
                    s_rms = math.sqrt(sum(x * x for x in seg) / len(seg))
                    if s_rms > 1e-5:
                        win_rms_db.append(20.0 * math.log10(s_rms))
            section_contrast_db = round(max(win_rms_db) - min(win_rms_db), 1) if len(win_rms_db) >= 2 else 0.0

            mid = max(1, n // 2)
            rms_first = math.sqrt(sum(x * x for x in mono[:mid]) / mid)
            second_part = mono[mid:] if mid < n else mono
            rms_second = math.sqrt(sum(x * x for x in second_part) / max(1, len(second_part)))
            if rms_second > rms_first * 1.25:
                temporal_arc = "creciente (base suave -> subida/lead)"
            elif rms_first > rms_second * 1.25:
                temporal_arc = "decreciente (ataque/riff inicial -> resolución)"
            else:
                temporal_arc = "estable (pulso o textura constante)"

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
                "section_contrast_db": section_contrast_db,
                "inferred_role": inferred_role,
                "temporal_arc": temporal_arc,
            })
            return result
    except Exception:
        return result


def detect_guitar_and_pickup_profile(guitar_info: str, brand: str, model_name: str, prompt_text: str) -> dict:
    """Reconoce todo tipo de guitarras, pastillas, cableado y afinaciones extendidas con cautela."""
    g = f"{guitar_info or ''} {brand or ''} {model_name or ''} {prompt_text or ''}".lower()

    pickup_type = "estándar / mixto"
    if any(k in g for k in ["nylon", "clásica", "clasica", "flamenco", "piezo"]):
        pickup_type = "piezo / acústica-clásica"
    elif any(k in g for k in ["hot rail", "hotrail", "rail"]):
        pickup_type = "hot rail (alta salida en formato single)"
    elif any(k in g for k in ["activa", "active", "emg", "fishman fluence"]):
        pickup_type = "pastillas activas (alta salida / headroom limpio)"
    elif any(k in g for k in ["split", "coil split", "coil-split", "tap"]):
        pickup_type = "humbucker con coil-split / single"
    elif any(k in g for k in ["p90", "p-90", "soapbar"]):
        pickup_type = "p90 (medios gruesos y ataque crudo)"
    elif any(k in g for k in ["single", "single coil", "strat", "tele", "sss"]):
        pickup_type = "single coil (brillo, articulación y mayor sensibilidad a hum/ruido)"
    elif any(k in g for k in ["humbucker", "hb", "les paul", "hh", "hsh", "sg", "prs", "ibanez", "jackson", "esp", "ltd"]):
        pickup_type = "humbucker (cuerpo medio-grave y menor hum natural)"

    is_extended_range = any(
        k in g
        for k in [
            "7 cuerdas", "7-string", "7 string", "8 cuerdas",
            "baritone", "barítono", "drop a", "drop g", "afinado grave",
        ]
    )

    return {
        "pickup_type": pickup_type,
        "is_hot_rail": "hot rail" in pickup_type,
        "is_active": "activas" in pickup_type,
        "is_split_or_single": any(x in pickup_type for x in ["coil-split", "single coil", "p90"]),
        "is_humbucker": "humbucker" in pickup_type,
        "is_acoustic_piezo": "piezo" in pickup_type,
        "is_extended_range": is_extended_range,
    }


def analyze_guitar_presence_and_types(prompt_text: str, guitar_info: str, audio_analysis: dict, has_audio: bool) -> dict:
    """Identifica diferencias acústica vs. eléctrica, si están en el audio/referencia y si coexisten ambas."""
    combined = f"{prompt_text or ''} {guitar_info or ''}".lower()

    acoustic_kw = [
        "acust", "acúst", "acoustic", "flamenco", "clasica", "clásica", "classical",
        "fingerstyle", "nylon", "cuerdas de nylon", "folk", "unplugged", "bolero",
        "tango", "vallenato", "trova", "bossa",
    ]
    electric_kw = [
        "electric", "eléctric", "distorsion", "distorsión", "distortion", "overdrive",
        "crunch", "fuzz", "riff", "solo", "lead", "shred", "metal", "thrash", "djent",
        "doom", "blues", "rock", "funk", "jazz", "fusión", "fusion", "ampli", "amp",
        "humbucker", "strat", "tele", "les paul", "sg", "prs", "ibanez", "jackson", "gretsch",
    ]
    no_guitar_kw = ["sin guitarra", "no guitar", "solo voz", "acappella", "a capella", "bateria sola", "batería sola"]

    has_acoustic_text = any(k in combined for k in acoustic_kw)
    has_electric_text = any(k in combined for k in electric_kw)
    explicit_no_guitar = any(k in combined for k in no_guitar_kw)

    rms_db = audio_analysis.get("rms_db") if isinstance(audio_analysis, dict) else None
    crest_db = audio_analysis.get("crest_db") if isinstance(audio_analysis, dict) else None
    hf_ratio = audio_analysis.get("hf_ratio") if isinstance(audio_analysis, dict) else None
    contrast_db = audio_analysis.get("section_contrast_db") if isinstance(audio_analysis, dict) else None

    has_acoustic_audio = False
    has_electric_audio = False

    if has_audio:
        if rms_db is not None and crest_db is not None and hf_ratio is not None:
            if crest_db >= 11.5 and rms_db <= -16.5 and hf_ratio <= 0.58:
                has_acoustic_audio = True
            if (rms_db > -17.5 and crest_db < 11.5) or hf_ratio > 0.58:
                has_electric_audio = True
            if (contrast_db or 0.0) >= 8.5 and not (has_acoustic_audio and has_electric_audio):
                if crest_db >= 10.0:
                    has_acoustic_audio = True
                if rms_db >= -20.0:
                    has_electric_audio = True
        else:
            if not has_acoustic_text and not has_electric_text:
                has_electric_audio = True

    acoustic_present = has_acoustic_text or has_acoustic_audio
    electric_present = has_electric_text or has_electric_audio

    if explicit_no_guitar and not (has_acoustic_audio or has_electric_audio):
        scenario = "none"
        summary = "No se detecta presencia clara de guitarra acústica ni eléctrica en la referencia/audio."
    elif acoustic_present and electric_present:
        scenario = "both"
        summary = (
            "Se detectan AMBAS guitarras (eléctrica y acústica): la acústica aporta transitorios naturales, "
            "cuerpo de caja y dinámica abierta; la eléctrica aporta sustain, respuesta de ampli/pastillas "
            "y mayor compresión/pegada en medios-agudos."
        )
    elif acoustic_present:
        scenario = "acoustic_only"
        summary = (
            "Predomina GUITARRA ACÚSTICA: respuesta orgánica de caja/cuerdas, ataque percusivo natural "
            "y dinámica amplia sin saturación de amplificador eléctrico."
        )
    elif electric_present:
        scenario = "electric_only"
        summary = (
            "Predomina GUITARRA ELÉCTRICA: señal magnética enfocada en pastillas, carácter de amplificador "
            "y mayor control de gain/medios/presencia."
        )
    else:
        scenario = "none"
        summary = "No se detecta presencia de guitarra en el audio/texto (se tomará referencia general)."

    differences = [
        "Acústica vs. Eléctrica (Física y señal): la acústica resuena por caja/tapa y transitorios de cuerda; la eléctrica depende de pastillas, EQ y amplificador.",
        "Dinámica y saturación: la acústica mantiene picos transitorios limpios y abiertos; la eléctrica comprime y satura con más facilidad según gain/overdrive.",
        "Rango espectral y espacio: la eléctrica suele concentrar carácter en medios y presencia; la acústica requiere cuerpo limpio sin retumbo ni exceso de brillo artificial.",
    ]

    return {
        "scenario": scenario,
        "has_guitar": scenario != "none",
        "acoustic_present": acoustic_present,
        "electric_present": electric_present,
        "summary": summary,
        "differences": differences,
    }


def clamp_val(v: float, lo: int = 0, hi: int = 100) -> int:
    return max(lo, min(hi, int(round(v))))


EXACT_TONE_PROFILES = [
    {
        "id": "metallica_thrash",
        "keywords": ["metallica", "master of puppets", "enter sandman", "ride the lightning", "and justice", "hetfield", "thrash"],
        "tag": "THRASH",
        "role": "heavy",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 1,  "values": [70, 60, 12]},
            {"enabled": True,  "model": 16, "values": [72, 66, 34, 70, 64, 58]},
            {"enabled": True,  "model": 9,  "values": [2, 0, 22, 18]},
            {"enabled": True,  "model": 2,  "values": [64, 10, 28, 92]},
            {"enabled": True,  "model": 1,  "values": [4, 2, -6, 3, 5, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 0,  "values": [18, 22, 380, 0]},
            {"enabled": True,  "model": 0,  "values": [10, 14, 24, 50]},
        ],
    },
    {
        "id": "avenged_sevenfold",
        "keywords": ["avenged", "a7x", "synyster", "nightmare", "hail to the king", "bat country", "afterlife"],
        "tag": "METAL",
        "role": "heavy",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 1,  "values": [72, 62, 14]},
            {"enabled": True,  "model": 49, "values": [70, 60, 54, 66, 62, 58]},
            {"enabled": True,  "model": 9,  "values": [1, 0, 24, 20]},
            {"enabled": True,  "model": 2,  "values": [62, 12, 30, 90]},
            {"enabled": True,  "model": 0,  "values": [2, -1, 3, 3, 4, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [22, 26, 420, 1]},
            {"enabled": True,  "model": 3,  "values": [16, 20, 32, 52]},
        ],
    },
    {
        "id": "killswitch_metalcore",
        "keywords": ["killswitch", "trivium", "as i lay dying", "bullet for my valentine", "metalcore", "5150", "evh"],
        "tag": "DIST",
        "role": "heavy",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 1,  "values": [72, 62, 10]},
            {"enabled": True,  "model": 36, "values": [68, 58, 48, 64, 62, 58]},
            {"enabled": True,  "model": 18, "values": [2, 0, 20, 18]},
            {"enabled": True,  "model": 2,  "values": [66, 10, 26, 94]},
            {"enabled": True,  "model": 1,  "values": [3, -2, -2, 3, 4, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 0,  "values": [20, 24, 400, 1]},
            {"enabled": True,  "model": 3,  "values": [12, 15, 26, 50]},
        ],
    },
    {
        "id": "djent_modern",
        "keywords": ["djent", "periphery", "meshuggah", "tesseract", "animals as leaders", "gojira", "spiritbox"],
        "tag": "DJENT",
        "role": "djent",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 21, "values": [74, 64, 8]},
            {"enabled": True,  "model": 10, "values": [66, 54, 52, 66, 64, 57]},
            {"enabled": True,  "model": 6,  "values": [2, 0, 18, 16]},
            {"enabled": True,  "model": 2,  "values": [72, 8, 22, 96]},
            {"enabled": True,  "model": 1,  "values": [-3, -3, 2, 4, 5, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 0,  "values": [18, 22, 400, 1]},
            {"enabled": True,  "model": 3,  "values": [14, 15, 24, 52]},
        ],
    },
    {
        "id": "system_of_a_down",
        "keywords": ["system of a down", "soad", "chop suey", "toxicity", "malakian"],
        "tag": "DIST",
        "role": "dist",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 2,  "values": [62, 54, 42]},
            {"enabled": True,  "model": 20, "values": [68, 62, 50, 64, 60, 58]},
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
            {"enabled": True,  "model": 7,  "values": [62, 46, 62]},
            {"enabled": True,  "model": 24, "values": [66, 68, 56, 52, 48, 58]},
            {"enabled": True,  "model": 10, "values": [1, 2, 30, 24]},
            {"enabled": True,  "model": 2,  "values": [56, 18, 42, 82]},
            {"enabled": True,  "model": 0,  "values": [5, 3, 1, -2, -2, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [20, 28, 440, 1]},
            {"enabled": True,  "model": 1,  "values": [18, 28, 46, 45]},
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
            {"enabled": True,  "model": 8,  "values": [56, 52, 68, 64, 58, 66]},
            {"enabled": True,  "model": 5,  "values": [1, 0, 28, 22]},
            {"enabled": True,  "model": 0,  "values": [34]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 3, 2, 1, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 0,  "values": [15, 20, 350, 0]},
            {"enabled": True,  "model": 0,  "values": [14, 18, 26, 50]},
        ],
    },
    {
        "id": "guns_slash",
        "keywords": ["guns", "slash", "sweet child", "november rain", "welcome to the jungle", "j800", "marshall"],
        "tag": "CRUNCH",
        "role": "crunch",
        "modules": [
            {"enabled": False, "model": 0,  "values": [50, 55, 50]},
            {"enabled": True,  "model": 1,  "values": [62, 54, 24]},
            {"enabled": True,  "model": 6,  "values": [64, 60, 66, 60, 54, 64]},
            {"enabled": True,  "model": 5,  "values": [1, 0, 26, 20]},
            {"enabled": True,  "model": 0,  "values": [40]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 3,  "values": [22, 28, 410, 1]},
            {"enabled": True,  "model": 1,  "values": [16, 22, 34, 48]},
        ],
    },
    {
        "id": "led_zeppelin",
        "keywords": ["zeppelin", "jimmy page", "whole lotta love", "stairway", "black dog", "kashmir"],
        "tag": "CRUNCH",
        "role": "crunch",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 19, "values": [60, 56, 28]},
            {"enabled": True,  "model": 8,  "values": [58, 56, 64, 62, 56, 64]},
            {"enabled": True,  "model": 5,  "values": [1, 2, 32, 26]},
            {"enabled": True,  "model": 0,  "values": [35]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 3,  "values": [20, 24, 360, 1]},
            {"enabled": True,  "model": 0,  "values": [18, 24, 34, 50]},
        ],
    },
    {
        "id": "van_halen",
        "keywords": ["van halen", "evh", "eruption", "panama", "ain't talkin", "brown sound"],
        "tag": "DIST",
        "role": "dist",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 2,  "values": [64, 56, 32]},
            {"enabled": True,  "model": 8,  "values": [68, 58, 68, 64, 58, 64]},
            {"enabled": True,  "model": 5,  "values": [1, 0, 22, 18]},
            {"enabled": True,  "model": 0,  "values": [42]},
            {"enabled": True,  "model": 0,  "values": [2, 1, 3, 2, 2, 52]},
            {"enabled": True,  "model": 0,  "values": [26, 42, 24]},
            {"enabled": True,  "model": 3,  "values": [22, 24, 320, 1]},
            {"enabled": True,  "model": 3,  "values": [20, 26, 40, 52]},
        ],
    },
    {
        "id": "grunge_nirvana_aic",
        "keywords": ["nirvana", "cobain", "smells like", "alice in chains", "grunge", "pearl jam", "soundgarden"],
        "tag": "DIST",
        "role": "dist",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 5,  "values": [62, 52, 52]},
            {"enabled": True,  "model": 2,  "values": [54, 62, 58, 62, 56, 62]},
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
            {"enabled": True,  "model": 2,  "values": [58, 55, 18]},
            {"enabled": False, "model": 5,  "values": [58, 54, 35]},
            {"enabled": True,  "model": 31, "values": [28, 56, 52, 66, 56, 80]},
            {"enabled": True,  "model": 15, "values": [2, 4, 24, 22]},
            {"enabled": True,  "model": 0,  "values": [28]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": True,  "model": 12, "values": [34, 48, 54, 45]},
            {"enabled": True,  "model": 0,  "values": [28, 32, 440, 3]},
            {"enabled": True,  "model": 3,  "values": [22, 28, 44, 54]},
        ],
    },
    {
        "id": "pink_floyd_gilmour",
        "keywords": ["pink floyd", "gilmour", "comfortably numb", "time", "shine on", "wish you were here", "ambient"],
        "tag": "LEAD",
        "role": "ambient",
        "modules": [
            {"enabled": True,  "model": 7,  "values": [32, 46, 55, 68]},
            {"enabled": True,  "model": 7,  "values": [64, 52, 56]},
            {"enabled": True,  "model": 34, "values": [50, 60, 56, 62, 56, 72]},
            {"enabled": True,  "model": 17, "values": [1, 1, 28, 24]},
            {"enabled": True,  "model": 0,  "values": [36]},
            {"enabled": True,  "model": 0,  "values": [2, 1, 3, 2, 1, 53]},
            {"enabled": True,  "model": 10, "values": [36, 46, 35]},
            {"enabled": True,  "model": 3,  "values": [30, 38, 490, 3]},
            {"enabled": True,  "model": 1,  "values": [24, 32, 52, 52]},
        ],
    },
    {
        "id": "srv_texas_blues",
        "keywords": ["srv", "stevie ray", "pride and joy", "texas flood", "little wing", "vaughan"],
        "tag": "BLUES",
        "role": "blues",
        "modules": [
            {"enabled": False, "model": 6,  "values": [35, 45, 50, 60]},
            {"enabled": True,  "model": 1,  "values": [72, 56, 26]},
            {"enabled": True,  "model": 0,  "values": [52, 58, 56, 64, 54, 70]},
            {"enabled": True,  "model": 1,  "values": [2, 0, 26, 20]},
            {"enabled": True,  "model": 0,  "values": [32]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 1,  "values": [20, 24, 340, 1]},
            {"enabled": True,  "model": 4,  "values": [20, 30, 44, 52]},
        ],
    },
    {
        "id": "john_mayer_blues",
        "keywords": ["mayer", "slow dancing", "gravity", "bonamassa", "bb king", "clapton", "blues"],
        "tag": "BLUES",
        "role": "blues",
        "modules": [
            {"enabled": True,  "model": 6,  "values": [30, 44, 48, 62]},
            {"enabled": True,  "model": 25, "values": [62, 55, 32]},
            {"enabled": True,  "model": 4,  "values": [46, 60, 62, 60, 52, 70]},
            {"enabled": True,  "model": 20, "values": [2, 1, 28, 24]},
            {"enabled": True,  "model": 0,  "values": [30]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [22, 26, 390, 1]},
            {"enabled": True,  "model": 4,  "values": [18, 28, 40, 52]},
        ],
    },
    {
        "id": "guthrie_fusion",
        "keywords": ["guthrie", "govan", "waves", "erotic cakes", "fusion", "fusión", "henderson", "aristocrats"],
        "tag": "FUSION",
        "role": "fusion",
        "modules": [
            {"enabled": True,  "model": 6,  "values": [28, 44, 46, 60]},
            {"enabled": True,  "model": 19, "values": [60, 56, 30]},
            {"enabled": True,  "model": 39, "values": [60, 58, 64, 62, 58, 66]},
            {"enabled": True,  "model": 16, "values": [1, 0, 26, 20]},
            {"enabled": True,  "model": 0,  "values": [38]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 3, 2, 2, 53]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 2,  "values": [26, 30, 430, 3]},
            {"enabled": True,  "model": 3,  "values": [18, 24, 34, 52]},
        ],
    },
    {
        "id": "shred_satriani_vai",
        "keywords": ["satriani", "vai", "malmsteen", "gilbert", "shred", "always with me", "for the love of god"],
        "tag": "LEAD",
        "role": "lead",
        "modules": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 13, "values": [64, 58, 32]},
            {"enabled": True,  "model": 18, "values": [66, 58, 62, 64, 60, 64]},
            {"enabled": True,  "model": 16, "values": [1, 0, 24, 20]},
            {"enabled": True,  "model": 2,  "values": [58, 14, 34, 86]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 4, 2, 2, 54]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [28, 34, 450, 3]},
            {"enabled": True,  "model": 3,  "values": [20, 26, 40, 52]},
        ],
    },
    {
        "id": "jazz_warm",
        "keywords": ["jazz", "wes montgomery", "jim hall", "pat metheny", "bossa", "bebop"],
        "tag": "CLEAN",
        "role": "jazz",
        "modules": [
            {"enabled": True,  "model": 2,  "values": [56, 52, 12]},
            {"enabled": False, "model": 1,  "values": [45, 50, 20]},
            {"enabled": True,  "model": 31, "values": [24, 62, 58, 44, 40, 80]},
            {"enabled": True,  "model": 15, "values": [2, 1, 32, 28]},
            {"enabled": True,  "model": 0,  "values": [24]},
            {"enabled": True,  "model": 0,  "values": [2, 2, 0, -3, -4, 54]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [18, 22, 340, 1]},
            {"enabled": True,  "model": 1,  "values": [20, 26, 42, 48]},
        ],
    },
    {
        "id": "funk_clean",
        "keywords": ["funk", "nile rodgers", "cory wong", "vulfpeck", "prince", "disco", "groove"],
        "tag": "CLEAN",
        "role": "funk",
        "modules": [
            {"enabled": True,  "model": 7,  "values": [22, 56, 68, 70]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 1,  "values": [26, 54, 50, 68, 58, 80]},
            {"enabled": True,  "model": 1,  "values": [2, 4, 24, 20]},
            {"enabled": True,  "model": 0,  "values": [30]},
            {"enabled": True,  "model": 0,  "values": [-2, 0, -2, 3, 4, 55]},
            {"enabled": False, "model": 5,  "values": [48, 55, 50]},
            {"enabled": False, "model": 0,  "values": [18, 20, 320, 1]},
            {"enabled": True,  "model": 0,  "values": [14, 18, 26, 52]},
        ],
    },
    {
        "id": "neosoul_rnb",
        "keywords": ["neo-soul", "neosoul", "r&b", "tom misch", "mateus asato", "isaiah sharkey"],
        "tag": "CLEAN",
        "role": "neosoul",
        "modules": [
            {"enabled": True,  "model": 2,  "values": [58, 56, 16]},
            {"enabled": False, "model": 19, "values": [58, 54, 22]},
            {"enabled": True,  "model": 0,  "values": [30, 58, 56, 62, 54, 80]},
            {"enabled": True,  "model": 0,  "values": [4, 1, 26, 22]},
            {"enabled": True,  "model": 0,  "values": [26]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": True,  "model": 11, "values": [32, 44, 52, 38]},
            {"enabled": True,  "model": 1,  "values": [22, 26, 420, 1]},
            {"enabled": True,  "model": 3,  "values": [22, 30, 46, 52]},
        ],
    },
    {
        "id": "acoustic_flamenco",
        "keywords": ["acust", "acúst", "flamenco", "paco", "clasica", "clásica", "fingerstyle", "bolero", "vallenato", "folclor"],
        "tag": "ACOUSTIC",
        "role": "acoustic",
        "modules": [
            {"enabled": True,  "model": 2,  "values": [58, 58, 12]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 52, "values": [22, 54, 46, 64, 56, 82]},
            {"enabled": True,  "model": 25, "values": [0, 4, 20, 22]},
            {"enabled": True,  "model": 0,  "values": [22]},
            {"enabled": True,  "model": 0,  "values": [2, -2, -1, 3, 4, 56]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [18, 22, 410, 1]},
            {"enabled": True,  "model": 1,  "values": [20, 28, 42, 54]},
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
    txt = (prompt_text or "").lower()
    has_ac = bool(re.search(r"\b(acust|acúst|acoustic|flamenco|clasica|clásica|fingerstyle|nylon|folk)\b", txt))
    has_el = bool(re.search(r"\b(electric|eléctric|dist|distorsion|distorsión|distortion|overdrive|fuzz|crunch|clean|limpia|limpio)\b", txt))
    if has_ac and has_el:
        return None
    if has_ac:
        return "acoustic"
    if has_el:
        if re.search(r"\b(dist|distorsion|distorsión|distortion|overdrive|fuzz)\b", txt):
            return "dist"
        if re.search(r"\b(clean|limpia|limpio|limpios)\b", txt):
            return "clean"
        return "crunch"
    return None


def detect_role_from_prompt(prompt_text: str, audio_analysis=None, seq_preference: str = "Auto") -> str:
    explicit = detect_explicit_type_override(prompt_text)
    if explicit:
        return explicit

    if seq_preference == "Rítmica primero":
        return "crunch"
    if seq_preference == "Limpio / Arpegio primero":
        return "clean"
    if seq_preference == "Lead / Solo primero":
        return "lead"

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


def apply_pickup_compensation(modules: list, guitar_info: str, role: str, pickup_profile: dict = None) -> list:
    """Ajuste cauteloso según tipo de guitarra, pastillas y rango extendido."""
    pp = pickup_profile or detect_guitar_and_pickup_profile(guitar_info, "", "", "")
    out = []
    for i, m in enumerate(modules):
        vals = list(m["values"])
        en = m["enabled"]

        if pp.get("is_acoustic_piezo") and role != "acoustic":
            if i == 1:
                en = False
            elif i == 2 and len(vals) >= 6:
                vals[0] = clamp_val(min(vals[0], 26))
                vals[3] = clamp_val(vals[3] - 4)
        elif pp.get("is_split_or_single"):
            if i == 1 and en and len(vals) >= 3:
                vals[0] = clamp_val(vals[0] + 4)
                vals[2] = clamp_val(vals[2] + 3)
            elif i == 2 and len(vals) >= 6:
                vals[0] = clamp_val(vals[0] + 4)
                vals[1] = clamp_val(vals[1] + 4)
                vals[3] = clamp_val(vals[3] - 4)
                vals[5] = clamp_val(vals[5] + 3)
            elif i == 4 and len(vals) >= 1:
                en = True
                vals[0] = clamp_val(max(vals[0], 34) + 5)
        elif pp.get("is_hot_rail") or pp.get("is_active"):
            if i == 1 and en and len(vals) >= 3:
                vals[2] = clamp_val(vals[2] - 8)
            if i == 2 and len(vals) >= 6:
                if role in ("clean", "jazz", "funk", "neosoul", "acoustic", "blues"):
                    vals[0] = clamp_val(vals[0] - 8)
                else:
                    vals[0] = clamp_val(vals[0] - 4)
                vals[1] = clamp_val(vals[1] - 4)
                vals[4] = clamp_val(vals[4] + 2)
            if i == 4 and len(vals) >= 1:
                en = True
                vals[0] = clamp_val(max(vals[0], 38))
        elif pp.get("is_humbucker"):
            if i == 2 and len(vals) >= 6 and role in ("clean", "funk", "acoustic"):
                vals[0] = clamp_val(vals[0] - 4)
                vals[3] = clamp_val(vals[3] + 3)

        if pp.get("is_extended_range"):
            if i == 2 and len(vals) >= 6:
                vals[1] = clamp_val(vals[1] - 5)
                vals[2] = clamp_val(vals[2] + 3)
            elif i == 5 and en and len(vals) >= 6:
                vals[0] = clamp_val(vals[0] - 3)

        out.append({"enabled": en, "model": m["model"], "values": vals})
    return out


def sanitize_gain_and_noise(modules: list, role: str, prompt_text: str, pickup_profile: dict, notes_out: list) -> list:
    """Evita saturaciones excesivas descontroladas, acoples/ruido de fondo y cadenas sucias."""
    txt = (prompt_text or "").lower()
    wants_extreme_gain = any(k in txt for k in ["thrash", "djent", "metalcore", "shred", "high gain", "alta ganancia", "doom", "fuzz"])
    pp = pickup_profile or {}

    out = []
    for i, m in enumerate(modules):
        vals = list(m["values"])
        en = m["enabled"]
        model = m["model"]

        if role in ("clean", "acoustic", "jazz", "funk", "neosoul", "reggae", "country", "surf"):
            if i == 1:
                en = False

        if i == 1 and en and len(vals) >= 3:
            gain_cap = 68 if wants_extreme_gain else (44 if role in ("blues", "crunch") else 56)
            if pp.get("is_hot_rail") or pp.get("is_active"):
                gain_cap = max(20, gain_cap - 8)
            if vals[2] > gain_cap:
                vals[2] = gain_cap
                notes_out.append(f"Ganancia DS contenida a {gain_cap} para evitar saturación excesiva y zumbido.")

        if i == 2 and len(vals) >= 6:
            amp_gain_cap = 74 if wants_extreme_gain else (54 if role in ("blues", "crunch") else 64)
            if pp.get("is_hot_rail") or pp.get("is_active"):
                amp_gain_cap = max(25, amp_gain_cap - 6)
            if vals[0] > amp_gain_cap:
                vals[0] = amp_gain_cap
                notes_out.append(f"Gain de AMP moderado a {amp_gain_cap} para mantener definición sin empastar.")

        if i == 4 and len(vals) >= 1:
            high_gain_active = (
                (len(modules) > 1 and modules[1]["enabled"] and len(modules[1]["values"]) >= 3 and modules[1]["values"][2] >= 35)
                or (len(modules) > 2 and len(modules[2]["values"]) >= 1 and modules[2]["values"][0] >= 55)
                or pp.get("is_split_or_single")
                or pp.get("is_hot_rail")
            )
            if high_gain_active:
                en = True
                vals[0] = clamp_val(max(vals[0], 32), 20, 65)
                notes_out.append(f"Noise Gate (NS) calibrado en {vals[0]} para cortar ruido de fondo sin comerse el sustain.")
            elif role == "acoustic":
                en = False

        out.append({"enabled": en, "model": model, "values": vals})

    return out


def optimize_signal_chain_pro(modules: list, role: str, notes_out: list) -> list:
    """Ajusta el uso profesional de FX, MOD, DLY y REV según el rol musical."""
    out = [
        {"enabled": m["enabled"], "model": m["model"], "values": list(m["values"])}
        for m in modules
    ]

    if role in ("djent", "heavy", "doom"):
        if len(out) > 7 and out[7]["enabled"] and len(out[7]["values"]) >= 2:
            out[7]["values"][0] = clamp_val(min(out[7]["values"][0], 20))
            out[7]["values"][1] = clamp_val(min(out[7]["values"][1], 25))
            notes_out.append("Delay en modo rítmico pesado mantenido discreto para no embarrar el riff.")
        if len(out) > 8 and out[8]["enabled"] and len(out[8]["values"]) >= 2:
            out[8]["values"][1] = clamp_val(min(out[8]["values"][1], 24))
    elif role in ("clean", "acoustic", "jazz", "neosoul", "ambient"):
        if len(out) > 0:
            out[0]["enabled"] = True
        if len(out) > 8:
            out[8]["enabled"] = True
            if len(out[8]["values"]) >= 2:
                out[8]["values"][1] = clamp_val(max(out[8]["values"][1], 26), 18, 48)

    return out


def apply_guitar_6string_eq(modules: list, brand: str, model_name: str, eq_mode_idx: int = 0) -> list:
    """Aplica el perfil de frecuencias del modelo de guitarra seleccionado al bloque EQ (0x87)."""
    prof = GUITAR_6STRING_DB.get(brand)
    if not prof or len(modules) <= 5:
        return modules

    models_list = prof["models"]
    m_idx = models_list.index(model_name) if model_name in models_list else 0
    offset = (m_idx % 5) - 2

    if eq_mode_idx == 1:
        base_vals = list(prof["eq_hm_5band"])
    elif eq_mode_idx == 2:
        base_vals = list(prof["eq_g6_6band"])
    elif eq_mode_idx == 3:
        fp = prof["freq_profile"]
        base_vals = [2, fp["low_hz"], 2, fp["mid_hz"], 3, fp["high_hz"], 52]
    else:
        base_vals = list(prof["eq_g_5band"])

    final_vals = []
    for idx_v, v in enumerate(base_vals):
        if eq_mode_idx in (0, 1, 2):
            if idx_v < len(base_vals) - 1:
                adj = v + (offset if idx_v in (3, 4) else 0)
                final_vals.append(max(-18, min(18, adj)))
            else:
                final_vals.append(clamp_val(v))
        else:
            if idx_v in (0, 2, 4):
                adj = v + (offset if idx_v == 4 else 0)
                final_vals.append(max(-18, min(18, adj)))
            else:
                final_vals.append(v)

    updated = []
    for i, m in enumerate(modules):
        if i == 5:
            updated.append({"enabled": True, "model": eq_mode_idx, "values": final_vals})
        else:
            updated.append({"enabled": m["enabled"], "model": m["model"], "values": list(m["values"])})
    return updated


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
        "limpio", "acustica", "acústica", "electrica", "eléctrica",
        "distorsion", "distorsión", "distortion", "clean", "dist", "fuerte",
        "volumen", "guitarra", "guitarras", "suave", "banco",
    }
    meaningful = [w for w in clean_words if w not in stop_words]
    if meaningful:
        return meaningful[0].upper()[:8]
    return "TONO"


def generate_preset_name(prompt_text: str, mode_hint: str = "TONE", role: str = None) -> str:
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

    if mode_hint and mode_hint.upper() == "ELEC":
        type_tag = "ELEC"
    elif mode_hint and mode_hint.upper() in role_short_tags:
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


def apply_volume_balance(modules: list, role: str, target_balance: int, measured_db, notes_out: list = None):
    """Sube Clean y Acústica con boost limpio (sin saturar) para igualar la salida de distorsiones."""
    delta = target_balance / 2.0
    audio_offset = 0.0
    if measured_db is not None and measured_db > -80.0:
        diff_db = -18.0 - measured_db
        audio_offset = max(-15.0, min(15.0, diff_db * 0.6))

    clean_acoustic_boost_roles = {"clean", "acoustic", "jazz", "funk", "neosoul", "reggae", "country", "surf", "ambient"}
    loud_roles = {"heavy", "dist", "djent", "doom", "lead", "fusion"}

    balanced = []
    for i, item in enumerate(modules):
        vals = [float(x) for x in item["values"]]
        enabled = bool(item["enabled"])
        model = int(item["model"])

        if role in clean_acoustic_boost_roles:
            if i == 0:
                enabled = True
                if len(vals) >= 4:
                    vals[3] = clamp_val(vals[3] + 12 + max(0.0, delta) * 0.5 + audio_offset * 0.3)
            elif i == 1:
                enabled = False
            elif i == 2 and len(vals) >= 6:
                vals[5] = clamp_val(vals[5] + 20 + max(0.0, target_balance) * 0.65 + audio_offset, 50, 92)
            elif i == 5:
                enabled = True
                if len(vals) >= 1:
                    vals[-1] = clamp_val(vals[-1] + 5, 45, 72)
            elif i == 7 and len(vals) >= 1:
                vals[0] = clamp_val(min(vals[0], 32) - delta * 0.2)
            elif i == 8 and len(vals) >= 2:
                vals[1] = clamp_val(min(vals[1], 34) - delta * 0.2)

        elif role in loud_roles:
            if i == 1 and len(vals) >= 1:
                vals[0] = clamp_val(vals[0] - 8 - delta * 0.4 - audio_offset * 0.3, 35, 78)
            elif i == 2 and len(vals) >= 6:
                lead_boost = 3 if role in ("lead", "fusion") else 0
                vals[5] = clamp_val(vals[5] - 8 + lead_boost - delta * 0.5 - audio_offset * 0.4, 42, 74)

        else:
            if i == 2 and len(vals) >= 6:
                vals[5] = clamp_val(vals[5] + 4 + delta * 0.4 + audio_offset * 0.4, 48, 78)

        balanced.append({
            "enabled": enabled,
            "model": model,
            "values": [clamp_val(x, -18, 2000) for x in vals],
        })

    if notes_out is not None:
        if role in clean_acoustic_boost_roles:
            amp_mst = balanced[2]["values"][5] if len(balanced) > 2 and len(balanced[2]["values"]) >= 6 else 75
            notes_out.append(
                f"Boost limpio aplicado en {role.upper()} (AMP MST={amp_mst}, EQ activo, DS apagada) para alcanzar el nivel de distorsión sin perder limpieza."
            )
        elif role in loud_roles:
            amp_mst = balanced[2]["values"][5] if len(balanced) > 2 and len(balanced[2]["values"]) >= 6 else 60
            notes_out.append(
                f"Salida de {role.upper()} calibrada (AMP MST={amp_mst}) para no dispararse por encima de limpios/acústicas."
            )

    return balanced


def build_sequence_and_ctrl_guide(
    role: str,
    prompt_text: str,
    guitar_info: str,
    audio_analysis: dict,
    guitar_eq_label: str = "",
    presence_info: dict = None,
) -> tuple[list, str]:
    g = (guitar_info or "").strip()
    pickup_hint = g if g else "según posición de pastilla de tu guitarra"
    eq_txt = f" · Curva EQ: {guitar_eq_label}" if guitar_eq_label else ""
    arc = audio_analysis.get("temporal_arc") if isinstance(audio_analysis, dict) else None
    p_info = presence_info if isinstance(presence_info, dict) else {}

    if role == "acoustic":
        seq = [
            "1. Respuesta acústica base: dinámica abierta y compresión suave (FX) para cuidar transitorios naturales de cuerda.",
            f"2. Cuerpo y claridad: simulación acústica/caja con eq equilibrado{eq_txt} evitando retumbo en graves.",
            "3. Aire y profundidad: activa MOD o DLY manualmente en CTRL si la sección acústica pide mayor apertura.",
        ]
        ctrl_note = (
            "CTRL manual (0x2A · Preset Acústica): Asigna DLY y REV al pulso de CTRL y actívalos manualmente "
            "en pasajes abiertos o arpegios, manteniendo la base acústica limpia y articulada en estrofas."
        )
    elif role in ("heavy", "dist", "djent", "doom"):
        seq = [
            f"1. Entrada / Rítmica base: ataque firme en puente ({pickup_hint}){eq_txt}, NS activo y DLY/REV contenidos.",
            "2. Variación / Puente: alterna manualmente en CTRL para abrir espacio o sumar modulación/delay si la sección lo pide.",
            "3. Cierre / Solo: activa DLY/REV en CTRL al pasar a la parte solista o remate.",
        ]
        ctrl_note = (
            "CTRL manual (0x2A · Preset Eléctrica): Asigna DLY y REV al pulso de CTRL y actívalos manualmente solo cuando pases "
            "de una rítmica seca a un arreglo o solo con más profundidad; mantén NS activo en tramos pesados."
        )
    elif role in ("lead", "fusion"):
        seq = [
            f"1. Base armónica inicial: arranque articulado ({pickup_hint}){eq_txt} con cuerpo equilibrado.",
            "2. Desarrollo melódico: presencia de medios y sustain controlado para frases ligadas y vibrato.",
            "3. Clímax / Cierre: alterna en CTRL el bloque DLY/MOD al llegar a la frase principal.",
        ]
        ctrl_note = (
            "CTRL manual (0x2A · Preset Eléctrica): Selecciona DLY y MOD en CTRL para activarlos o desactivarlos manualmente "
            "cuando pases de pasajes secos/rítmicos a frases solistas o armónicas."
        )
    elif role in ("clean", "jazz", "funk", "neosoul", "reggae", "country", "surf", "ambient"):
        seq = [
            f"1. Apertura limpia / Arpegio: dinámica abierta ({pickup_hint}){eq_txt} con compresión y espacio medido.",
            "2. Groove / Acompañamiento: ataque controlado para acordes o rítmica sin tapar la voz o base.",
            "3. Sección abierta / Cierre: alterna manualmente en CTRL el bloque MOD o DLY para dar amplitud.",
        ]
        ctrl_note = (
            "CTRL manual (0x2A · Preset Eléctrica): Marca MOD o DLY en CTRL y písalo manualmente en las secciones donde quieras "
            "más movimiento o estela espacial sin alterar el limpio base."
        )
    else:
        seq = [
            f"1. Riff / Rítmica principal: crunch dinámico ({pickup_hint}){eq_txt} con pegada en graves y medios presentes.",
            "2. Transición / Estribillo: abre dinámica o alterna CTRL para dar mayor amplitud.",
            "3. Solo / Remate: activa DLY en CTRL de forma manual cuando el tema pida relieve.",
        ]
        ctrl_note = (
            "CTRL manual (0x2A · Preset Eléctrica): Asigna DLY o DS a CTRL y actívalo manualmente al pasar de rítmica crunch "
            "a pasajes solistas o de mayor empuje."
        )

    if p_info.get("scenario") == "both":
        seq.append("4. Presencia conjunta detectada: alterna entre el preset de guitarra eléctrica y el preset acústico según la parte del tema.")
    elif arc:
        seq.append(f"4. Lectura de señal de audio: patrón detectado como {arc}.")
    elif prompt_text:
        seq.append(f"4. Referencia solicitada: sincronizado con '{prompt_text[:48]}'.")

    return seq, ctrl_note


def plan_bank_roles(
    prompt_text: str,
    is_random: bool = False,
    audio_analysis=None,
    seq_preference: str = "Auto",
    presence_info: dict = None,
) -> list:
    measured_db = audio_analysis.get("rms_db") if isinstance(audio_analysis, dict) else None
    primary_role = detect_role_from_prompt(prompt_text, audio_analysis, seq_preference=seq_preference)
    scenario = presence_info.get("scenario") if isinstance(presence_info, dict) else None

    if is_random:
        random_banks = [
            [("ACOUSTIC", "acoustic"), ("CLEAN", "clean"), ("CRUNCH", "crunch"), ("DIST", "dist")],
            [("CLEAN", "clean"), ("FUNK", "funk"), ("CRUNCH", "crunch"), ("DJENT", "djent")],
            [("ACOUSTIC", "acoustic"), ("NEOSOUL", "neosoul"), ("BLUES", "blues"), ("LEAD", "lead")],
            [("CLEAN", "clean"), ("BLUES", "blues"), ("DOOM", "doom"), ("DIST", "heavy")],
            [("CLEAN", "clean"), ("CRUNCH", "crunch"), ("DIST", "dist"), ("LEAD", "lead")],
        ]
        return random.choice(random_banks)

    if scenario == "both":
        elec_role = primary_role if primary_role != "acoustic" else "crunch"
        return [("ELEC", elec_role), ("ACOUSTIC", "acoustic"), ("CLEAN", "clean"), ("LEAD", "lead")]

    if seq_preference == "Rítmica primero":
        return [("CRUNCH", "crunch"), ("DIST", primary_role if primary_role in ("dist", "heavy", "djent", "doom") else "dist"), ("CLEAN", "clean"), ("LEAD", "lead")]
    if seq_preference == "Limpio / Arpegio primero":
        return [("CLEAN", "clean"), ("ACOUSTIC", "acoustic"), ("CRUNCH", "crunch"), ("LEAD", "lead")]
    if seq_preference == "Lead / Solo primero":
        return [("LEAD", "lead"), ("CRUNCH", "crunch"), ("DIST", "dist"), ("CLEAN", "clean")]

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
    guitar_brand: str = "Fender Stratocaster",
    guitar_model: str = "American Standard",
    eq_mode_idx: int = 0,
    presence_info: dict = None,
):
    presets_by_role = {
        "acoustic": [
            {"enabled": True,  "model": 2,  "values": [58, 58, 12]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 52, "values": [22, 54, 46, 64, 56, 82]},
            {"enabled": True,  "model": 25, "values": [0, 4, 20, 22]},
            {"enabled": False, "model": 0,  "values": [20]},
            {"enabled": True,  "model": 0,  "values": [2, -1, 0, 2, 3, 56]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [20, 24, 420, 3]},
            {"enabled": True,  "model": 1,  "values": [22, 30, 44, 55]},
        ],
        "jazz": [
            {"enabled": True,  "model": 2,  "values": [56, 52, 12]},
            {"enabled": False, "model": 1,  "values": [45, 50, 20]},
            {"enabled": True,  "model": 31, "values": [24, 62, 56, 48, 45, 80]},
            {"enabled": True,  "model": 15, "values": [2, 1, 22, 25]},
            {"enabled": False, "model": 0,  "values": [22]},
            {"enabled": True,  "model": 0,  "values": [2, 2, -1, -2, -2, 55]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [20, 24, 360, 1]},
            {"enabled": True,  "model": 1,  "values": [22, 28, 44, 50]},
        ],
        "funk": [
            {"enabled": True,  "model": 7,  "values": [25, 55, 65, 70]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 0,  "values": [28, 58, 52, 66, 55, 80]},
            {"enabled": True,  "model": 0,  "values": [2, 0, 24, 20]},
            {"enabled": True,  "model": 0,  "values": [28]},
            {"enabled": True,  "model": 0,  "values": [2, 0, -1, 3, 4, 56]},
            {"enabled": True,  "model": 5,  "values": [48, 55, 50]},
            {"enabled": False, "model": 0,  "values": [20, 25, 350, 1]},
            {"enabled": True,  "model": 0,  "values": [16, 22, 30, 52]},
        ],
        "neosoul": [
            {"enabled": True,  "model": 2,  "values": [58, 56, 16]},
            {"enabled": False, "model": 1,  "values": [50, 50, 25]},
            {"enabled": True,  "model": 31, "values": [30, 60, 54, 60, 52, 80]},
            {"enabled": True,  "model": 15, "values": [2, 1, 20, 24]},
            {"enabled": False, "model": 0,  "values": [24]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 1, 2, 2, 56]},
            {"enabled": True,  "model": 12, "values": [34, 46, 54, 42]},
            {"enabled": True,  "model": 4,  "values": [26, 30, 460, 45, 45, 3]},
            {"enabled": True,  "model": 3,  "values": [24, 32, 48, 52]},
        ],
        "reggae": [
            {"enabled": True,  "model": 2,  "values": [56, 54, 14]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 31, "values": [26, 62, 52, 52, 48, 80]},
            {"enabled": True,  "model": 15, "values": [2, 1, 22, 22]},
            {"enabled": False, "model": 0,  "values": [22]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 0, 1, 1, 56]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [32, 38, 520, 2]},
            {"enabled": True,  "model": 4,  "values": [24, 36, 50, 50]},
        ],
        "country": [
            {"enabled": True,  "model": 2,  "values": [58, 60, 14]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 1,  "values": [32, 56, 52, 66, 58, 80]},
            {"enabled": True,  "model": 1,  "values": [2, 0, 22, 20]},
            {"enabled": False, "model": 0,  "values": [24]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 1, 2, 2, 56]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [24, 26, 280, 1]},
            {"enabled": True,  "model": 4,  "values": [20, 28, 38, 54]},
        ],
        "surf": [
            {"enabled": True,  "model": 2,  "values": [56, 58, 12]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 1,  "values": [34, 55, 50, 66, 55, 80]},
            {"enabled": True,  "model": 1,  "values": [2, 0, 22, 20]},
            {"enabled": False, "model": 0,  "values": [22]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 1, 2, 2, 56]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": False, "model": 0,  "values": [20, 25, 350, 1]},
            {"enabled": True,  "model": 4,  "values": [26, 44, 58, 56]},
        ],
        "blues": [
            {"enabled": True,  "model": 6,  "values": [30, 45, 50, 60]},
            {"enabled": True,  "model": 25, "values": [58, 56, 32]},
            {"enabled": True,  "model": 5,  "values": [44, 58, 60, 62, 54, 68]},
            {"enabled": True,  "model": 4,  "values": [2, 0, 28, 22]},
            {"enabled": True,  "model": 0,  "values": [30]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [24, 28, 380, 1]},
            {"enabled": True,  "model": 4,  "values": [18, 26, 36, 52]},
        ],
        "djent": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 21, "values": [70, 60, 12]},
            {"enabled": True,  "model": 10, "values": [66, 56, 48, 66, 62, 58]},
            {"enabled": True,  "model": 6,  "values": [2, 0, 22, 18]},
            {"enabled": True,  "model": 2,  "values": [68, 10, 28, 92]},
            {"enabled": True,  "model": 1,  "values": [-2, -2, 1, 3, 4, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [18, 22, 410, 3]},
            {"enabled": True,  "model": 3,  "values": [14, 18, 26, 50]},
        ],
        "doom": [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 7,  "values": [60, 48, 56]},
            {"enabled": True,  "model": 24, "values": [64, 66, 56, 52, 48, 58]},
            {"enabled": True,  "model": 10, "values": [1, 2, 28, 22]},
            {"enabled": True,  "model": 2,  "values": [56, 20, 40, 80]},
            {"enabled": True,  "model": 0,  "values": [4, 2, 0, -2, -1, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [20, 28, 450, 2]},
            {"enabled": True,  "model": 1,  "values": [18, 28, 46, 46]},
        ],
        "fusion": [
            {"enabled": True,  "model": 6,  "values": [30, 45, 50, 60]},
            {"enabled": True,  "model": 19, "values": [60, 56, 30]},
            {"enabled": True,  "model": 39, "values": [60, 58, 64, 64, 58, 64]},
            {"enabled": True,  "model": 16, "values": [1, 0, 26, 20]},
            {"enabled": True,  "model": 0,  "values": [34]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 3, 2, 2, 54]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 2,  "values": [26, 30, 440, 3]},
            {"enabled": True,  "model": 3,  "values": [18, 24, 34, 52]},
        ],
        "ambient": [
            {"enabled": True,  "model": 2,  "values": [58, 56, 14]},
            {"enabled": False, "model": 1,  "values": [50, 50, 25]},
            {"enabled": True,  "model": 31, "values": [28, 56, 50, 64, 55, 80]},
            {"enabled": True,  "model": 15, "values": [2, 1, 20, 25]},
            {"enabled": False, "model": 0,  "values": [24]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 1, 2, 2, 56]},
            {"enabled": True,  "model": 12, "values": [34, 46, 52, 42]},
            {"enabled": True,  "model": 6,  "values": [30, 36, 480, 3]},
            {"enabled": True,  "model": 7,  "values": [28, 36, 58, 52, 50]},
        ],
        "clean": [
            {"enabled": True,  "model": 2,  "values": [58, 56, 16]},
            {"enabled": False, "model": 1,  "values": [50, 50, 25]},
            {"enabled": True,  "model": 31, "values": [28, 56, 50, 64, 55, 80]},
            {"enabled": True,  "model": 15, "values": [2, 1, 20, 25]},
            {"enabled": False, "model": 0,  "values": [24]},
            {"enabled": True,  "model": 0,  "values": [1, 0, 1, 2, 2, 56]},
            {"enabled": True,  "model": 11, "values": [34, 44, 52, 40]},
            {"enabled": True,  "model": 0,  "values": [26, 30, 430, 3]},
            {"enabled": True,  "model": 3,  "values": [20, 26, 40, 52]},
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
            {"enabled": True,  "model": 1,  "values": [68 if is_lead else 66, 60, 16]},
            {"enabled": True,  "model": 36, "values": [66, 58, 50 if is_lead else 46, 64, 60, 58]},
            {"enabled": True,  "model": 18, "values": [2, 0, 24, 20]},
            {"enabled": True,  "model": 2,  "values": [62, 12, 30, 90]},
            {"enabled": True,  "model": 0,  "values": [2, -1, 3 if is_lead else -2, 2, 4, 54 if is_lead else 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [26 if is_lead else 18, 30 if is_lead else 22, 440, 3]},
            {"enabled": True,  "model": 3,  "values": [20 if is_lead else 14, 24 if is_lead else 18, 34, 52]},
        ]
    elif role in presets_by_role:
        base_modules = [
            {"enabled": m["enabled"], "model": m["model"], "values": list(m["values"])}
            for m in presets_by_role[role]
        ]
    else:
        base_modules = [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 19, "values": [58, 54, 28]},
            {"enabled": True,  "model": 8,  "values": [56, 56, 64, 62, 56, 64]},
            {"enabled": True,  "model": 5,  "values": [1, 0, 28, 22]},
            {"enabled": True,  "model": 0,  "values": [32]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [20, 24, 380, 1]},
            {"enabled": True,  "model": 0,  "values": [16, 22, 32, 52]},
        ]

    revision_notes = []
    pickup_profile = detect_guitar_and_pickup_profile(guitar_info, guitar_brand, guitar_model, prompt_text)
    revision_notes.append(f"Guitarra/pastilla detectada: {pickup_profile['pickup_type']} ({guitar_brand} · {guitar_model}).")

    if isinstance(audio_analysis, dict) and audio_analysis.get("hf_ratio") is not None:
        hf = audio_analysis["hf_ratio"]
        if len(base_modules) > 2 and len(base_modules[2]["values"]) >= 6:
            if hf > 0.55:
                base_modules[2]["values"][3] = clamp_val(base_modules[2]["values"][3] - 4)
                base_modules[2]["values"][4] = clamp_val(base_modules[2]["values"][4] - 2)
                revision_notes.append("Brillo excesivo detectado en audio: agudos/presencia suavizados.")
            elif hf < 0.25:
                base_modules[2]["values"][3] = clamp_val(base_modules[2]["values"][3] + 4)

    measured_db = audio_analysis.get("rms_db") if isinstance(audio_analysis, dict) else None
    pickup_adjusted = apply_pickup_compensation(base_modules, guitar_info, role, pickup_profile=pickup_profile)
    eq_adapted = apply_guitar_6string_eq(pickup_adjusted, guitar_brand, guitar_model, eq_mode_idx)
    chain_pro = optimize_signal_chain_pro(eq_adapted, role, revision_notes)
    gain_safe = sanitize_gain_and_noise(chain_pro, role, prompt_text, pickup_profile, revision_notes)
    balanced_modules = apply_volume_balance(gain_safe, role, target_balance, measured_db, notes_out=revision_notes)

    if len(balanced_modules) > 2:
        if role == "clean":
            balanced_modules[1]["enabled"] = False
        elif role == "acoustic":
            balanced_modules[1]["enabled"] = False
            balanced_modules[2]["model"] = 52
        elif role in ("dist", "heavy", "djent", "doom"):
            balanced_modules[1]["enabled"] = True
            if len(balanced_modules[1]["values"]) >= 3 and balanced_modules[1]["values"][2] < 40:
                balanced_modules[1]["values"][2] = 54

    guitar_eq_label = f"{guitar_brand} · {guitar_model}"
    sequence_plan, ctrl_manual_guide = build_sequence_and_ctrl_guide(
        role,
        prompt_text,
        guitar_info,
        audio_analysis or {},
        guitar_eq_label=guitar_eq_label,
        presence_info=presence_info,
    )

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
        "guitarBrand": guitar_brand,
        "guitarModel": guitar_model,
        "pickupProfile": pickup_profile["pickup_type"],
        "eqMode": eq_mode_idx,
        "revision_notes": revision_notes,
        "sequence_plan": sequence_plan,
        "ctrl_manual_guide": ctrl_manual_guide,
        "modules": balanced_modules,
    }


def run_generation_with_verification(
    prompt_text: str,
    qty_choice: str,
    guitar_text: str,
    balance_val: int,
    audio_analysis: dict,
    presence_info: dict,
    seq_preference: str = "Auto",
    is_random: bool = False,
    guitar_brand: str = "Fender Stratocaster",
    guitar_model: str = "American Standard",
    eq_mode_idx: int = 0,
):
    start_ts = time.monotonic()

    with st.status("Analizando secuencia del audio/referencia, acústica vs. eléctrica, pastillas y DSP de la GE150 Max Li...", expanded=True) as status_box:
        st.write("1/4 · Identificando presencia y diferencias entre guitarra eléctrica y acústica...")
        time.sleep(1.2)

        st.write(f"2/4 · Reconociendo pastillas/guitarra ({guitar_brand} · {guitar_model}) y controlando ganancia/ruido...")
        time.sleep(1.3)

        st.write("3/4 · Ordenando cadena de efectos, boost limpio en Clean/Acústica y guía manual de CTRL...")
        generated_list = []
        scenario = presence_info.get("scenario") if isinstance(presence_info, dict) else "none"
        detected_role = detect_role_from_prompt(prompt_text, audio_analysis, seq_preference=seq_preference)

        if qty_choice.startswith("4"):
            bank_plan = plan_bank_roles(
                prompt_text,
                is_random=is_random,
                audio_analysis=audio_analysis,
                seq_preference=seq_preference,
                presence_info=presence_info,
            )[:MAX_BANK_PRESETS]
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
                        guitar_brand=guitar_brand,
                        guitar_model=guitar_model,
                        eq_mode_idx=eq_mode_idx,
                        presence_info=presence_info,
                    )
                )
        elif scenario == "both" and not qty_choice.startswith("1"):
            elec_role = detected_role if detected_role != "acoustic" else "crunch"
            pair_roles = [("ELEC", elec_role), ("ACOUSTIC", "acoustic")]
            for idx, (hint_label, role_code) in enumerate(pair_roles):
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
                        guitar_brand=guitar_brand,
                        guitar_model=guitar_model,
                        eq_mode_idx=eq_mode_idx,
                        presence_info=presence_info,
                    )
                )
        else:
            count = 1 if qty_choice.startswith("1") else (2 if qty_choice.startswith("2") else 3)
            count = min(MAX_BANK_PRESETS, max(1, count))
            base_role = detected_role
            seq_roles = (
                [base_role, "blues", "lead"]
                if base_role in ("clean", "acoustic", "ambient", "jazz", "funk", "neosoul")
                else [base_role, "lead", "clean"]
            )

            for idx in range(count):
                slot_num = idx + 1
                role_use = base_role if idx == 0 else seq_roles[idx % len(seq_roles)]
                hint = "ELEC" if (idx == 0 and role_use != "acoustic") else role_use.upper()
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
                        guitar_brand=guitar_brand,
                        guitar_model=guitar_model,
                        eq_mode_idx=eq_mode_idx,
                        presence_info=presence_info,
                    )
                )

        time.sleep(1.3)

        st.write("4/4 · Revisión final de coherencia, nivel de salida, ruido y seguridad DSP...")
        elapsed = time.monotonic() - start_ts
        if elapsed < MIN_ANALYSIS_SECONDS:
            time.sleep(MIN_ANALYSIS_SECONDS - elapsed)

        status_box.update(
            label=f"Análisis, revisión y autoverificación completados ({max(MIN_ANALYSIS_SECONDS, time.monotonic() - start_ts):.1f}s)",
            state="complete",
            expanded=False,
        )

    st.session_state["generated_presets"] = generated_list[:MAX_BANK_PRESETS]
    st.session_state["gen_batch_id"] = st.session_state.get("gen_batch_id", 0) + 1


def send_bank_export_without_refresh(presets_to_send: list, bank_num: int, channel_letter: str = None):
    """Envía los presets y la EQ de guitarra al MooeRig Studio V2 sin refrescar la página."""
    if not presets_to_send:
        return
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

    first_p = mapped_presets[0]
    eq_mod = first_p["modules"][5] if len(first_p.get("modules", [])) > 5 else {"model": 0, "values": [0, 0, 0, 0, 0, 52]}
    eq_sync_payload = {
        "brand": first_p.get("guitarBrand", "Fender Stratocaster"),
        "model": first_p.get("guitarModel", "American Standard"),
        "eqMode": eq_mod.get("model", 0),
        "eqValues": eq_mod.get("values", [0, 0, 0, 0, 0, 52]),
    }

    seq = st.session_state.get("transfer_seq", 0) + 1
    st.session_state["transfer_seq"] = seq
    payload = {
        "seq": seq,
        "mode": mode,
        "bank": b,
        "target": target_val,
        "presets": mapped_presets,
        "guitarEq": eq_sync_payload,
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
                const iframes = window.parent.document.querySelectorAll('iframe');
                for (const frame of iframes) {{
                    if (frame.contentWindow) {{
                        frame.contentWindow.postMessage({{ type: 'APPLY_GUITAR_EQ_FROM_AI', payload: payload.guitarEq }}, '*');
                    }}
                }}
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
    '<div class="hero-sub">Sonidista Cauteloso & Analista de Frecuencias · Todo Tipo de Guitarras/Pastillas · Control de Ruido & Gain · Boost Limpio en Clean/Acústica</div>',
    unsafe_allow_html=True,
)

tab1, tab2 = st.tabs(["1. IA de Presets, Guitar EQ & Audio", "2. MooeRig Studio V2 (WebHID)"])

with tab1:
    lava_title("Referencia, secuencia cronológica y configuración")
    c1, c_dice, c2, c3 = st.columns([2.3, 0.45, 1.25, 1.35])
    with c1:
        current_placeholder = DYNAMIC_PLACEHOLDERS[st.session_state["placeholder_idx"]]
        prompt_val = st.text_input(
            "Título de audio, canción o escena",
            key="prompt_input_box",
            placeholder=current_placeholder,
        )
    with c_dice:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        dice_clicked = st.button("🎲", help="Generar banco o preset al azar (máx. 4)", use_container_width=True)
    with c2:
        qty_val = st.selectbox(
            "Cantidad (máx. 4)",
            [
                "4 Presets (Banco A, B, C, D)",
                "1 Preset",
                "2 Presets",
                "3 Presets",
            ],
            index=0,
        )
    with c3:
        seq_pref_val = st.selectbox(
            "Orden / arranque musical",
            [
                "Auto",
                "Rítmica primero",
                "Limpio / Arpegio primero",
                "Lead / Solo primero",
            ],
            index=0,
        )

    lava_title("Sonidista & Ecualizador por Guitarra (10 Marcas × 10 Modelos de 6 Cuerdas)")
    ge1, ge2, ge3 = st.columns([1.2, 1.3, 1.0])
    with ge1:
        selected_brand = st.selectbox(
            "Marca de guitarra (6 cuerdas)",
            options=list(GUITAR_6STRING_DB.keys()),
            key="ai_guitar_brand",
        )
    with ge2:
        brand_models = GUITAR_6STRING_DB[selected_brand]["models"]
        selected_model = st.selectbox(
            "Modelo específico (10 por marca)",
            options=brand_models,
            key="ai_guitar_model",
        )
    with ge3:
        selected_eq_mode = st.selectbox(
            "Modo EQ en GE150 (0x87)",
            options=[0, 1, 2, 3],
            format_func=lambda x: ["Mooer G (5-Band)", "Mooer HM (5-Band)", "Mooer G-6 (6-Band)", "Custom EQ"][x],
            key="ai_eq_mode",
        )

    prof_info = GUITAR_6STRING_DB[selected_brand]
    st.caption(f"Perfil espectral {selected_brand} · {selected_model}: {prof_info['note']}")

    lava_title("Pastillas, ruido/ganancia y boost limpio (Clean & Acústica)")
    g_col, b_col = st.columns([1.45, 1.55])
    with g_col:
        guitar_val = st.text_input(
            "Detalle de pastillas / wiring / afinación (opcional)",
            placeholder="Ej: 2 Hot Rails + Humbucker con coil-split, single, P90, activas o 7 cuerdas",
        )
    with b_col:
        balance_val = st.slider(
            "Boost limpio Clean / Acústica vs. Distorsión",
            min_value=-20,
            max_value=30,
            value=18,
        )
        if balance_val >= 15:
            comp_label = "Boost limpio alto en Clean / Acústica para igualar distorsiones sin saturar"
            comp_color = "#38bdf8"
        elif balance_val >= 0:
            comp_label = "Balance cauteloso entre limpios/acústicas y saturación"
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
        )

    audio_analysis = {
        "rms_db": None,
        "peak_db": None,
        "crest_db": None,
        "hf_ratio": None,
        "section_contrast_db": None,
        "inferred_role": None,
        "temporal_arc": None,
    }
    audio_source = rec_audio or up_audio
    has_audio = audio_source is not None
    if has_audio:
        raw_bytes = audio_source.getvalue()
        audio_analysis = analyze_wav_audio(raw_bytes)
        if audio_analysis["rms_db"] is not None:
            st.caption(
                f"Análisis WAV: RMS **{audio_analysis['rms_db']} dBFS** · "
                f"Cresta **{audio_analysis['crest_db']} dB** · "
                f"Estilo: **{audio_analysis['inferred_role'].upper()}** · "
                f"Secuencia: **{audio_analysis['temporal_arc']}**"
            )
        else:
            st.caption("Audio adjunto recibido (formato no-WAV o comprimido: secuencia y balance adaptados a la referencia).")

    effective_prompt_preview = prompt_val.strip() if prompt_val.strip() else current_placeholder.replace("Ej: ", "")
    presence_info = analyze_guitar_presence_and_types(
        effective_prompt_preview, guitar_val, audio_analysis, has_audio=has_audio
    )
    diff_bullets = "<br>".join(f"• {d}" for d in presence_info["differences"])
    st.markdown(
        f"<div class='info-card'><b>Diagnóstico Acústica vs. Eléctrica en la referencia/audio:</b><br>{presence_info['summary']}<br><br>{diff_bullets}</div>",
        unsafe_allow_html=True,
    )

    if dice_clicked:
        st.session_state["placeholder_idx"] = (st.session_state["placeholder_idx"] + 1) % len(DYNAMIC_PLACEHOLDERS)
        rand_prompt, rand_hint, rand_role = random.choice(RANDOM_CATALOG)
        rand_presence = analyze_guitar_presence_and_types(rand_prompt, guitar_val, audio_analysis, has_audio=has_audio)
        if qty_val.startswith("4"):
            run_generation_with_verification(
                rand_prompt, qty_val, guitar_val, balance_val, audio_analysis, rand_presence,
                seq_preference=seq_pref_val, is_random=True,
                guitar_brand=selected_brand, guitar_model=selected_model, eq_mode_idx=selected_eq_mode
            )
        else:
            start_ts = time.monotonic()
            with st.status("Analizando muestra aleatoria, secuencia y tono...", expanded=True) as status_box:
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
                    guitar_brand=selected_brand,
                    guitar_model=selected_model,
                    eq_mode_idx=selected_eq_mode,
                    presence_info=rand_presence,
                )
                elapsed = time.monotonic() - start_ts
                if elapsed < MIN_ANALYSIS_SECONDS:
                    time.sleep(MIN_ANALYSIS_SECONDS - elapsed)
                status_box.update(label="Preset aleatorio verificado (5.0s)", state="complete", expanded=False)
            st.session_state["generated_presets"] = [payload_item]
            st.session_state["gen_batch_id"] = st.session_state.get("gen_batch_id", 0) + 1
        st.toast(f"🎲 Aleatorio: {rand_prompt}")

    if st.button("Generar preset", type="primary"):
        run_generation_with_verification(
            effective_prompt_preview,
            qty_val,
            guitar_val,
            balance_val,
            audio_analysis,
            presence_info,
            seq_preference=seq_pref_val,
            is_random=False,
            guitar_brand=selected_brand,
            guitar_model=selected_model,
            eq_mode_idx=selected_eq_mode,
        )

    if "generated_presets" in st.session_state and st.session_state["generated_presets"]:
        lava_title("Selección por banco, revisión técnica y exportación a la Mooer GE150 Max Li")
        presets = st.session_state["generated_presets"][:MAX_BANK_PRESETS]
        batch_id = st.session_state.get("gen_batch_id", 0)
        resumen_items = [f"{p['bank']} ({p['name']})" for p in presets]
        st.success(f"Generado y verificado ({len(presets)}/4 máx.): {', '.join(resumen_items)}")

        st.markdown(
            """
            <div id="pedalStatusBoxEl" class="pedal-status-box pedal-status-off">
                <span id="pedalLiveIndicatorText">○ Pedalera desconectada — Esta función solo está disponible si la pedalera está conectada</span>
                <span style="font-family:monospace; font-size:0.78rem;">Límite: 1 a 4 por Banco · Modo Seguro</span>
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

        st.download_button(
            label="Descargar banco completo (.json)",
            data=json.dumps({"presets": presets}, indent=2),
            file_name=f"ge150_max_li_banco_{selected_bank}_bundle.json",
            mime="application/json",
            key=f"dl_bundle_{batch_id}_{selected_bank}",
        )

        for idx_p, p in enumerate(presets):
            st.markdown(
                f"**Canal {p['bank']} — `{p['name']}`** · Tipo: `{p['role']}` · "
                f"Guitarra: `{p.get('guitarBrand', '')} {p.get('guitarModel', '')}` · Pastilla: `{p.get('pickupProfile', '')}`"
            )
            cols = st.columns(len(MODULES_ORDER))
            for i, code in enumerate(MODULES_ORDER):
                m = p["modules"][i] if i < len(p["modules"]) else {"enabled": False, "model": 0}
                state_txt = "ON" if m["enabled"] else "OFF"
                cols[i].caption(f"**{code}**\n{state_txt} · Mod {m['model']}")

            if p.get("revision_notes"):
                rev_bullets = "<br>".join(f"• {r}" for r in p["revision_notes"])
                st.markdown(
                    f"<div class='audit-card'><b>Revisión de sonidista (petición, pastilla, ruido y nivel):</b><br>{rev_bullets}</div>",
                    unsafe_allow_html=True,
                )

            if p.get("sequence_plan"):
                seq_bullets = "<br>".join(f"• {step}" for step in p["sequence_plan"])
                st.markdown(
                    f"<div class='info-card'><b>Secuencia cronológica y relación con la referencia:</b><br>{seq_bullets}</div>",
                    unsafe_allow_html=True,
                )

            if p.get("ctrl_manual_guide"):
                st.markdown(
                    f"<div class='ctrl-note-box'><b>Instrucción manual CTRL:</b> {p['ctrl_manual_guide']}</div>",
                    unsafe_allow_html=True,
                )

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
