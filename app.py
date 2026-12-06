import io
import json
import math
import re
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
</style>
""", unsafe_allow_html=True)

MODULES_ORDER = ["FX", "DS", "AMP", "CAB", "NS", "EQ", "MOD", "DLY", "REV"]
CHANNELS = ["A", "B", "C", "D"]


def slot_from_bank_channel(bank: int, channel: str) -> int:
    ch_idx = CHANNELS.index(channel)
    return (bank - 1) * 4 + ch_idx + 1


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
                import struct
                count = len(raw) // 2
                samples = struct.unpack("<" + "h" * count, raw)
                peak_max = 32768.0
            else:
                samples = [b - 128 for b in raw]
                peak_max = 128.0
            if not samples:
                return None
            # Promedio en mono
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
        "fuerte", "volumen"
    }
    meaningful = [w for w in clean_words if w not in stop_words]

    if any(k in txt for k in ["clean", "limpia", "limpio", "ambient", "arpegio"]):
        style_tag = "CLEAN"
    elif any(k in txt for k in ["riff", "riffs", "base", "rhythm", "ritmo"]):
        style_tag = "RIFF"
    elif any(k in txt for k in ["lead", "solo"]):
        style_tag = "LEAD"
    elif any(k in txt for k in ["crunch", "overdrive", "od"]):
        style_tag = "CRUNCH"
    elif any(k in txt for k in ["distorsion", "distorsión", "dist", "metal", "heavy", "gain"]):
        style_tag = "DIST"
    else:
        style_tag = mode_hint.upper()

    if "acdc" in "".join(clean_words) or ("ac" in clean_words and "dc" in clean_words):
        artist_tag = "ACDC"
    elif "avenged" in clean_words or "sevenfold" in clean_words or "a7x" in clean_words:
        artist_tag = "AVENGED"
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
    """
    Equilibra el volumen percibido entre limpios, crunch y distorsiones.
    - En CLEAN sube la presencia y salida del AMP/FX para que no quede detrás de las distorsiones.
    - En HEAVY/CRUNCH controla el nivel de salida para evitar picos bruscos.
    - Si hay lectura de dBFS desde un WAV, compensa la desviación respecto a -18 dBFS.
    """
    # Factor base desde el control de balance (-25 a +25)
    delta = target_balance / 2.0

    # Compensación opcional por medición real de audio (referencia -18 dBFS)
    audio_offset = 0.0
    if measured_db is not None and measured_db > -80.0:
        diff_db = -18.0 - measured_db
        audio_offset = max(-15.0, min(15.0, diff_db * 0.6))

    balanced = []
    for i, item in enumerate(modules):
        vals = [float(x) for x in item["values"]]
        enabled = bool(item["enabled"])
        model = int(item["model"])

        if role == "clean":
            if i == 0:  # FX (compresor/boost limpio)
                enabled = True
                if len(vals) >= 4:
                    vals[3] = clamp_val(vals[3] + 8 + delta * 0.4 + audio_offset * 0.3)
            elif i == 2:  # AMP (master / salida limpia más fuerte)
                if len(vals) >= 6:
                    vals[5] = clamp_val(vals[5] + 14 + delta + audio_offset)
            elif i == 7:  # DLY level moderado para no perder ataque
                if len(vals) >= 1:
                    vals[0] = clamp_val(min(vals[0], 34) - delta * 0.2)
            elif i == 8:  # REV level controlado
                if len(vals) >= 2:
                    vals[1] = clamp_val(min(vals[1], 36) - delta * 0.2)

        elif role == "heavy":
            if i == 1:  # DS volume contenido para no dispararse
                if len(vals) >= 1:
                    vals[0] = clamp_val(vals[0] - 6 - delta * 0.4 - audio_offset * 0.3)
            elif i == 2:  # AMP master nivelado
                if len(vals) >= 6:
                    vals[5] = clamp_val(vals[5] - 6 - delta * 0.6 - audio_offset * 0.5)

        else:  # crunch / balanceado
            if i == 2 and len(vals) >= 6:
                vals[5] = clamp_val(vals[5] + 4 + delta * 0.5 + audio_offset * 0.5)

        balanced.append({
            "enabled": enabled,
            "model": model,
            "values": [clamp_val(x, -18, 2000) for x in vals],
        })

    return balanced


def build_preset_payload(
    prompt_text: str,
    guitar_info: str,
    slot: int,
    preset_name: str,
    target_balance: int = 10,
    measured_db=None,
    force_role: str = None,
):
    txt = (prompt_text or "").lower()
    if force_role in ("clean", "crunch", "heavy"):
        role = force_role
    elif any(k in txt for k in ["clean", "limpia", "limpio", "ambient"]):
        role = "clean"
    elif any(k in txt for k in ["metal", "heavy", "distorsion", "distorsión", "avenged", "high gain"]):
        role = "heavy"
    else:
        role = "crunch"

    if role == "clean":
        base_modules = [
            {"enabled": True,  "model": 6,  "values": [35, 45, 50, 62]},
            {"enabled": False, "model": 1,  "values": [50, 50, 25]},
            {"enabled": True,  "model": 31, "values": [28, 56, 50, 64, 55, 72]},
            {"enabled": True,  "model": 15, "values": [2, 1, 20, 25]},
            {"enabled": True,  "model": 0,  "values": [30]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": True,  "model": 11, "values": [35, 45, 55, 40]},
            {"enabled": True,  "model": 6,  "values": [30, 36, 450, 3]},
            {"enabled": True,  "model": 7,  "values": [28, 34, 58, 50, 50]},
        ]
    elif role == "heavy":
        base_modules = [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 1,  "values": [64, 62, 20]},
            {"enabled": True,  "model": 36, "values": [68, 62, 45, 65, 60, 58]},
            {"enabled": True,  "model": 9,  "values": [2, 0, 25, 20]},
            {"enabled": True,  "model": 2,  "values": [62, 15, 35, 85]},
            {"enabled": True,  "model": 0,  "values": [3, -2, -3, 2, 4, 52]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 0,  "values": [24, 30, 420, 3]},
            {"enabled": True,  "model": 3,  "values": [18, 22, 30, 50]},
        ]
    else:
        base_modules = [
            {"enabled": False, "model": 6,  "values": [40, 50, 50, 50]},
            {"enabled": True,  "model": 19, "values": [58, 56, 38]},
            {"enabled": True,  "model": 8,  "values": [58, 58, 62, 62, 55, 64]},
            {"enabled": True,  "model": 5,  "values": [1, 0, 30, 20]},
            {"enabled": True,  "model": 0,  "values": [40]},
            {"enabled": False, "model": 0,  "values": [0, 0, 0, 0, 0, 50]},
            {"enabled": False, "model": 11, "values": [30, 40, 50, 30]},
            {"enabled": True,  "model": 1,  "values": [26, 32, 390, 1]},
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


st.markdown('<div class="hero-title">MoooRig AI - Ge 150 Max Li</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Generador de presets por IA · Balance Clean vs. Distorsión · Nombres fieles al pedido</div>',
    unsafe_allow_html=True,
)

tab1, tab2 = st.tabs(["1. IA de Presets & Audio", "2. Mooerig Studio V2 (WebHID)"])

with tab1:
    c1, c2, c3 = st.columns([2.2, 1.0, 1.3])
    with c1:
        prompt_val = st.text_input(
            "Canción, tono o lo que buscas",
            placeholder="Ej: Tono clean de ACDC, o riff de Avenged Sevenfold",
        )
    with c2:
        preset_init = st.selectbox("Preset inicial", CHANNELS, index=0)
    with c3:
        qty_val = st.selectbox(
            "Cantidad a generar",
            ["1 Preset", "3 Presets (A-C)", "4 Presets (A-D)"],
            index=0,
        )

    g_col, b_col = st.columns([1.6, 1.4])
    with g_col:
        guitar_val = st.text_input(
            "Guitarra / pastillas (opcional)",
            placeholder="Ej: Humbucker / hot rail con coil-split",
        )
    with b_col:
        balance_val = st.slider(
            "Compensación Clean vs. Distorsión",
            min_value=-20,
            max_value=30,
            value=15,
            help="Valores positivos suben más el volumen limpio y moderan picos de distorsión.",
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
            st.caption(f"Nivel estimado de la muestra WAV: **{measured_db} dBFS** (compensación automática aplicada).")
        else:
            st.caption("Audio adjunto recibido (para lectura exacta de dBFS en navegador, usa WAV PCM; en MP3/OGG se aplica el balance por rol y slider).")

    if st.button("Generar preset", type="primary"):
        base_slot = slot_from_bank_channel(1, preset_init)
        count = 1 if qty_val.startswith("1") else (3 if qty_val.startswith("3") else 4)
        generated_list = []

        for idx in range(count):
            s = min(200, base_slot + idx)
            ch_label = CHANNELS[(s - 1) % 4]
            if count > 1:
                if ch_label == "A":
                    hint, role_opt = "CLEAN", "clean"
                elif ch_label == "B":
                    hint, role_opt = "CRUNCH", "crunch"
                elif ch_label == "C":
                    hint, role_opt = "RIFF", "heavy"
                else:
                    hint, role_opt = "LEAD", "heavy"
                p_name = generate_preset_name(prompt_val, hint)
            else:
                p_name = generate_preset_name(prompt_val, "TONE")
                role_opt = None

            generated_list.append(
                build_preset_payload(
                    prompt_val,
                    guitar_val,
                    s,
                    p_name,
                    target_balance=balance_val,
                    measured_db=measured_db,
                    force_role=role_opt,
                )
            )

        st.session_state["generated_presets"] = generated_list

    if "generated_presets" in st.session_state:
        presets = st.session_state["generated_presets"]
        st.success(f"Generado: {', '.join(p['name'] for p in presets)}")

        for p in presets:
            st.markdown(f"**Preset #{p['slot']} ({p['bank']}) — `{p['name']}`** · Perfil: `{p['role']}`")
            cols = st.columns(len(MODULES_ORDER))
            for i, code in enumerate(MODULES_ORDER):
                m = p["modules"][i]
                state_txt = "ON" if m["enabled"] else "OFF"
                cols[i].caption(f"**{code}**\n{state_txt} · Mod {m['model']}")

            st.download_button(
                label=f"Descargar {p['name']} (.json)",
                data=json.dumps(p, indent=2),
                file_name=f"ge150_max_li_slot_{p['slot']}_{p['name'].lower().replace(' ', '_')}.json",
                mime="application/json",
                key=f"dl_{p['slot']}_{p['name']}",
            )

with tab2:
    st.info("Usa el editor HTML de Mooerig Studio V2 para enviar por WebHID y cargar los archivos .json descargados.")
