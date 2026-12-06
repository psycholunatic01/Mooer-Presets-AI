import io
import json
import math
import random
import re
import struct
import wave
import streamlit as st

st.set_page_config(page_title="MoooRig AI - Ge 150 Max Li", layout="wide")

st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at 18% 20%, rgba(168, 85, 247, 0.22), transparent 38%),
                radial-gradient(circle at 82% 25%, rgba(56, 189, 248, 0.18), transparent 40%),
                #0b0f19;
}
.hero-title {
    font-size: 2.4rem;
    font-weight: 900;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #ff7eb3, #7afcff, #ffe66d);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.2rem;
}
.hero-sub {
    color: #94a3b8;
    font-size: 0.92rem;
    margin-bottom: 1.2rem;
}
/* Barra de compensación de volumen mejorada */
div[data-testid="stSlider"] > div > div > div > div {
    background: linear-gradient(90deg, #38bdf8 0%, #22c55e 50%, #f59e0b 100%) !important;
    height: 8px !important;
    border-radius: 999px !important;
}
div[data-testid="stSlider"] [role="slider"] {
    background-color: #f8fafc !important;
    border: 3px solid #22c55e !important;
    width: 20px !important;
    height: 20px !important;
    box-shadow: 0 0 12px rgba(34, 197, 94, 0.75) !important;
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
</style>
""", unsafe_allow_html=True)

MODULES_ORDER = ["FX", "DS", "AMP", "CAB", "NS", "EQ", "MOD", "DLY", "REV"]
CHANNELS = ["A", "B", "C", "D"]

DYNAMIC_PLACEHOLDERS = [
    "Ej: Tono clean brillante tipo Soda Stereo con chorus suave",
    "Ej: Riff hard rock clásico estilo AC/DC con pegada y cuerpo",
    "Ej: Guitarra acústica cálida con reverb ambiental para arpegios",
    "Ej: Overdrive blues cremoso tipo John Mayer o Stevie Ray Vaughan",
    "Ej: Distorsión metal moderna tipo Avenged Sevenfold para riffs y solos",
    "Ej: Tono funk limpio con compresor marcado y auto-wah",
    "Ej: Lead melódico estilo Guthrie Govan con delay estéreo y sustain",
    "Ej: Grunge noventero crudo tipo Nirvana o Alice in Chains",
    "Ej: Ambient shimmer limpio para intros atmosféricas",
    "Ej: Rock alternativo estilo Muse con fuzz grueso y definición",
]

RANDOM_PROMPTS_POOL = [
    ("Tono acústico natural y brillante con reverb room", "acoustic"),
    ("Clean cristalino con compresor y chorus estéreo", "clean"),
    ("Blues overdrive cálido con dinámica al toque", "blues"),
    ("Riff rock clásico estilo AC/DC con pegada", "crunch"),
    ("Metal moderno high-gain estilo Avenged Sevenfold", "heavy"),
    ("Solo lead con sustain largo y delay ping-pong", "lead"),
    ("Ambient clean etéreo con shimmer y modulación", "ambient"),
    ("Funk limpio percusivo con compresor y filtro", "clean"),
    ("Hard rock ochentero con chorus y boost en medios", "crunch"),
    ("Balada rock emocional con clean cálido y solo cantabile", "blues"),
]

if "placeholder_idx" not in st.session_state:
    st.session_state["placeholder_idx"] = random.randint(0, len(DYNAMIC_PLACEHOLDERS) - 1)
else:
    st.session_state["placeholder_idx"] = (st.session_state["placeholder_idx"] + 1) % len(DYNAMIC_PLACEHOLDERS)


def estimate_wav_rms_db(audio_bytes: bytes):
    """Calcula RMS y dBFS aproximados si el archivo es WAV PCM."""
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


def generate_preset_name(prompt_text: str, mode_hint: str = "TONE") -> str:
    txt = (prompt_text or "").strip().lower()
    clean_words = re.findall(r"[a-z0-9]+", txt)
    stop_words = {
        "de", "del", "la", "el", "los", "las", "un", "una", "con", "sin",
        "para", "por", "en", "y", "o", "que", "tono", "preset", "haz",
        "quiero", "tipo", "estilo", "cancion", "canción", "solo", "limpia",
        "fuerte", "volumen", "guitarra", "suave", "clasico", "clásico"
    }
    meaningful = [w for w in clean_words if w not in stop_words]

    if mode_hint and mode_hint != "TONE":
        style_tag = mode_hint.upper()
    elif any(k in txt for k in ["acust", "acúst", "acoustic"]):
        style_tag = "ACOUSTIC"
    elif any(k in txt for k in ["clean", "limpia", "limpio", "ambient", "arpegio"]):
        style_tag = "CLEAN"
    elif any(k in txt for k in ["blues", "overdrive", "od"]):
        style_tag = "BLUES"
    elif any(k in txt for k in ["riff", "riffs", "base", "rhythm", "ritmo"]):
        style_tag = "RIFF"
    elif any(k in txt for k in ["lead", "solo"]):
        style_tag = "LEAD"
    elif any(k in txt for k in ["crunch"]):
        style_tag = "CRUNCH"
    elif any(k in txt for k in ["distorsion", "distorsión", "dist", "metal", "heavy", "gain"]):
        style_tag = "DIST"
    else:
        style_tag = "TONE"

    joined = "".join(clean_words)
    if "acdc" in joined or ("ac" in clean_words and "dc" in clean_words):
        artist_tag = "ACDC"
    elif "avenged" in clean_words or "sevenfold" in clean_words or "a7x" in clean_words:
        artist_tag = "AVENGED"
    elif "soda" in clean_words:
        artist_tag = "SODA"
    elif "metallica" in clean_words:
        artist_tag = "METALLICA"
    elif "guns" in clean_words:
        artist_tag = "GNR"
    elif meaningful:
        artist_tag = meaningful[0].upper()
    else:
        artist_tag = "CUSTOM"

    candidate = f"{artist_tag} {style_tag}".strip()
    if len(candidate) > 14:
        artist_short = artist_tag[: max(3, 14 - len(style_tag) - 1)]
        candidate = f"{artist_short} {style_tag}".strip()
    return candidate[:14]


def clamp_val(v: float, lo: int = 0, hi: int = 100) -> int:
    return max(lo, min(hi, int(round(v))))


def apply_volume_balance(modules: list, role: str, target_balance: int, measured_db):
    """Equilibra el volumen percibido entre limpios/acústicas, blues/crunch y distorsiones."""
    delta = target_balance / 2.0
    audio_offset = 0.0
    if measured_db is not None and measured_db > -80.0:
        diff_db = -18.0 - measured_db
        audio_offset = max(-15.0, min(15.0, diff_db * 0.6))

    balanced = []
    for i, item in enumerate(modules):
        vals = [float(x) for x in item["values"]]
        enabled = bool(item["enabled"])
        model = int(item["model"])

        if role in ("clean", "acoustic", "ambient"):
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

        elif role in ("heavy", "lead"):
            if i == 1 and len(vals) >= 1:
                vals[0] = clamp_val(vals[0] - 6 - delta * 0.4 - audio_offset * 0.3)
            elif i == 2 and len(vals) >= 6:
                boost_lead = 4 if role == "lead" else 0
                vals[5] = clamp_val(vals[5] - 6 + boost_lead - delta * 0.6 - audio_offset * 0.5)

        else:  # blues / crunch
            if i == 2 and len(vals) >= 6:
                vals[5] = clamp_val(vals[5] + 5 + delta * 0.5 + audio_offset * 0.5)

        balanced.append({
            "enabled": enabled,
            "model": model,
            "values": [clamp_val(x, -18, 2000) for x in vals],
        })

    return balanced


def detect_role_from_prompt(prompt_text: str, measured_db=None) -> str:
    txt = (prompt_text or "").lower()
    if any(k in txt for k in ["acust", "acúst", "acoustic"]):
        return "acoustic"
    if any(k in txt for k in ["ambient", "shimmer", "atmosf"]):
        return "ambient"
    if any(k in txt for k in ["clean", "limpia", "limpio", "funk"]):
        return "clean"
    if any(k in txt for k in ["blues", "overdrive", "od"]):
        return "blues"
    if any(k in txt for k in ["solo", "lead"]):
        return "lead"
    if any(k in txt for k in ["metal", "heavy", "distorsion", "distorsión", "avenged", "high gain", "fuzz"]):
        return "heavy"
    if any(k in txt for k in ["crunch", "acdc", "ac/dc", "rock"]):
        return "crunch"
    if measured_db is not None:
        return "clean" if measured_db < -22.0 else "crunch"
    return "crunch"


def plan_bank_roles(prompt_text: str, is_random: bool = False, measured_db=None) -> list:
    """
    Define los 4 roles del banco según lo que pida el usuario, el audio o la aleatorización.
    Por defecto arma una progresión musical completa (Clean/Acústica, Blues/OD, Rítmica Dist, Lead),
    pero se adapta si el usuario pide un enfoque específico o usa el dado aleatorio.
    """
    txt = (prompt_text or "").lower()

    if is_random:
        presets_pool = [
            [("ACOUSTIC", "acoustic"), ("BLUES OD", "blues"), ("RIFF", "heavy"), ("LEAD", "lead")],
            [("CLEAN", "clean"), ("CRUNCH", "crunch"), ("DIST", "heavy"), ("SOLO", "lead")],
            [("AMBIENT", "ambient"), ("CLEAN", "clean"), ("BLUES", "blues"), ("LEAD", "lead")],
            [("CLEAN", "clean"), ("BLUES", "blues"), ("RIFF", "crunch"), ("SOLO", "lead")],
            [("ACOUSTIC", "acoustic"), ("CLEAN", "clean"), ("AMBIENT", "ambient"), ("LEAD", "lead")],
        ]
        return random.choice(presets_pool)

    # Si pide un género o artista muy marcado, adapta los 4 canales a ese universo
    if any(k in txt for k in ["acust", "acúst", "acoustic"]):
        return [("ACOUSTIC", "acoustic"), ("WARM AC", "acoustic"), ("AMBIENT", "ambient"), ("AC LEAD", "blues")]
    if any(k in txt for k in ["metal", "heavy", "avenged", "metallica"]):
        return [("CLEAN", "clean"), ("CRUNCH", "crunch"), ("RIFF", "heavy"), ("LEAD", "lead")]
    if any(k in txt for k in ["blues", "mayer", "vaughan"]):
        return [("CLEAN", "clean"), ("BLUES OD", "blues"), ("CRUNCH", "crunch"), ("BLUES LD", "lead")]
    if any(k in txt for k in ["acdc", "ac/dc"]):
        return [("CLEAN", "clean"), ("CRUNCH", "crunch"), ("RIFF", "crunch"), ("SOLO", "lead")]

    # Si subió audio con nivel suave, arranca en clean/acústica y escala
    first_role = ("ACOUSTIC", "acoustic") if (measured_db is not None and measured_db < -26.0) else ("CLEAN", "clean")
    return [first_role, ("BLUES", "blues"), ("DIST", "heavy"), ("LEAD", "lead")]


def build_preset_payload(
    prompt_text: str,
    guitar_info: str,
    slot: int,
    preset_name: str,
    role: str,
    target_balance: int = 15,
    measured_db=None,
):
    if role == "acoustic":
        base_modules = [
            {"enabled": True,  "model": 6,  "values": [32, 42, 48, 65]},
            {"enabled": False, "model": 1,  "values": [50, 50, 20]},
            {"enabled": True,  "model": 52, "values": [24, 54, 46, 66, 58, 74]},  # Acoustic 1
            {"enabled": True,  "model": 25, "values": [2, 1, 20, 22]},            # Acoustic 112
            {"enabled": True,  "model": 0,  "values": [25]},
            {"enabled": True,  "model": 0,  "values": [2, -1, 0, 2, 3, 55]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [22, 28, 420, 3]},
            {"enabled": True,  "model": 1,  "values": [24, 34, 46, 55]},
        ]
    elif role in ("clean", "ambient"):
        is_amb = role == "ambient"
        base_modules = [
            {"enabled": True,  "model": 6,  "values": [35, 45, 50, 64]},
            {"enabled": False, "model": 1,  "values": [50, 50, 25]},
            {"enabled": True,  "model": 31, "values": [28, 56, 50, 64, 55, 74]},
            {"enabled": True,  "model": 15, "values": [2, 1, 20, 25]},
            {"enabled": True,  "model": 0,  "values": [30]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": True,  "model": 12 if is_amb else 11, "values": [36, 48, 55, 42]},
            {"enabled": True,  "model": 6 if is_amb else 0, "values": [32, 38, 460, 3]},
            {"enabled": True,  "model": 7 if is_amb else 3, "values": [30, 38 if is_amb else 28, 60 if is_amb else 45, 52]},
        ]
    elif role == "blues":
        base_modules = [
            {"enabled": True,  "model": 6,  "values": [30, 45, 50, 58]},
            {"enabled": True,  "model": 25, "values": [60, 56, 36]},               # Blues Mood
            {"enabled": True,  "model": 5,  "values": [46, 58, 60, 62, 54, 68]},   # US BLUES OD
            {"enabled": True,  "model": 4,  "values": [1, 0, 28, 22]},             # Blues 112
            {"enabled": True,  "model": 0,  "values": [34]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [26, 30, 380, 1]},
            {"enabled": True,  "model": 4,  "values": [20, 28, 38, 52]},           # Spring
        ]
    elif role in ("heavy", "lead"):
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
    else:  # crunch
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

    if qty_choice.startswith("1 Banco"):
        bank_plan = plan_bank_roles(prompt_text, is_random=is_random, measured_db=measured_db)
        for idx, (hint_label, role_code) in enumerate(bank_plan):
            slot_num = idx + 1
            p_name = generate_preset_name(prompt_text, hint_label)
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
        count = 1 if qty_choice.startswith("1 Preset") else (2 if qty_choice.startswith("2 Presets") else 3)
        base_role = detect_role_from_prompt(prompt_text, measured_db)
        seq_roles = [base_role, "crunch", "lead"] if base_role in ("clean", "acoustic", "ambient") else [base_role, "lead", "clean"]

        for idx in range(count):
            slot_num = idx + 1
            role_use = seq_roles[idx % len(seq_roles)]
            hint = role_use.upper() if count > 1 else "TONE"
            p_name = generate_preset_name(prompt_text, hint)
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

    st.session_state["generated_presets"] = generated_list


st.markdown('<div class="hero-title">MoooRig AI - Ge 150 Max Li</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Generador inteligente de presets y bancos · Balance Clean vs. Distorsión · Modo Aleatorio</div>',
    unsafe_allow_html=True,
)

tab1, tab2 = st.tabs(["1. IA de Presets & Audio", "2. Mooerig Studio V2 (WebHID)"])

with tab1:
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
        dice_clicked = st.button("🎲", help="Generar preset o banco completamente al azar", use_container_width=True)
    with c2:
        qty_val = st.selectbox(
            "Cantidad a generar",
            [
                "1 Preset",
                "2 Presets",
                "3 Presets",
                "1 Banco (4 Presets)",
            ],
            index=0,
        )

    g_col, b_col = st.columns([1.45, 1.55])
    with g_col:
        guitar_val = st.text_input(
            "Guitarra / pastillas (opcional)",
            placeholder="Ej: Humbucker / hot rail con coil-split",
        )
    with b_col:
        balance_val = st.slider(
            "Compensación Clean / Acústica vs. Distorsión",
            min_value=-20,
            max_value=30,
            value=16,
            help="Equilibra la salida de limpios y acústicas frente a distorsiones.",
        )
        if balance_val >= 15:
            comp_label = "Impulso alto para Clean / Acústica + control de picos"
            comp_color = "#38bdf8"
        elif balance_val >= 0:
            comp_label = "Balance equilibrado entre canales"
            comp_color = "#22c55e"
        else:
            comp_label = "Prioridad de salida en Distorsión / Lead"
            comp_color = "#f59e0b"

        st.markdown(
            f"""
            <div class="comp-badge">
                <span style="color:{comp_color}; font-weight:700;">● {comp_label}</span>
                <span style="font-family:monospace; color:#cbd5e1;">Ajuste: <b>{balance_val:+d}</b></span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("#### Muestra de audio (opcional): graba ahora o sube desde tus documentos")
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
        rand_prompt, _ = random.choice(RANDOM_PROMPTS_POOL)
        run_generation(rand_prompt, qty_val, guitar_val, balance_val, measured_db, is_random=True)
        st.toast(f"🎲 Tono aleatorio generado: {rand_prompt}")

    if st.button("Generar preset", type="primary"):
        effective_prompt = prompt_val.strip() if prompt_val.strip() else current_placeholder.replace("Ej: ", "")
        run_generation(effective_prompt, qty_val, guitar_val, balance_val, measured_db, is_random=False)

    if "generated_presets" in st.session_state:
        presets = st.session_state["generated_presets"]
        st.success(f"Generado: {', '.join(f'{p[\"bank\"]} ({p[\"name\"]})' for p in presets)}")

        for p in presets:
            st.markdown(f"**Canal {p['bank']} — `{p['name']}`** · Perfil: `{p['role']}`")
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

        if len(presets) == 4:
            bank_bundle = {
                "type": "GE150_MAX_LI_BANK",
                "presets": presets,
            }
            st.download_button(
                label="Descargar Banco Completo (4 Presets .json)",
                data=json.dumps(bank_bundle, indent=2),
                file_name="ge150_max_li_banco_completo.json",
                mime="application/json",
                key="dl_full_bank_bundle",
            )

with tab2:
    st.info("Usa el editor HTML de Mooerig Studio V2 para enviar por WebHID y cargar los archivos .json descargados.")
