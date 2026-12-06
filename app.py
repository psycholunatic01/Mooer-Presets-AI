import io
import json
import re
import zipfile
from pathlib import Path
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="MooeRig AI - Ge 150 Max Li",
    page_icon="🎸",
    layout="wide",
)

PRESETS_ABCD = ["A", "B", "C", "D"]
BLOCK_NAMES = ["FX", "DS", "AMP", "CAB", "NS", "EQ", "MOD", "DLY", "REV"]

SYSTEM_PROMPT = """
Eres un guitarrista experto y sonidista profesional especializado en la pedalera Mooer GE150 Max Li y Mooerig Studio V2.

REGLAS DE ESCUCHA Y ANÁLISIS DE GUITARRA:
1. Cuando recibas audio (grabado o subido), IGNORA voz, batería, bajo y demás instrumentos: analiza ÚNICAMENTE la guitarra.
2. Identifica con exactitud milimétrica:
   - Amplificador (AMP 0..74) y su ganancia/ecualización.
   - Gabinete (CAB 0..45), válvula de potencia (TUBE 0=OFF,1=EL34,2=6L6,3=EL84,4=6V6), micrófono (MIC 0=SM57,1=U87,2=R121,3=MD421,4=C414), CENTER (0..100) y DISTANCE (0..100).
   - Pedales previos en DS (0..27): saturación, overdrive, o clean boost sin ganancia (GAIN=0..6 y VOLUME controlado), además de FX (0..11), EQ (0..3), MOD (0..24), DELAY (0..8 con tiempo en ms y SUB-D 0..5) y REVERB (0..7).

NOMENCLATURA DE PRESETS (CRÍTICO):
- El campo `name` (máximo 14 caracteres, en MAYÚSCULAS) DEBE partir siempre de lo que pidió el usuario (artista, canción, riff, tono o estilo) y del rol del preset (ej. `ACDC RITMO`, `ACDC SOLO`, `A7X CLEAN`, `ACDC HGAIN`).
- PROHIBIDO usar nombres poéticos, oscuros o desconectados de lo pedido como "guitarra oscura", "ambiente oscuro", "sombra", "abismo" o "místico", salvo que el usuario lo haya pedido explícitamente.

CALIBRACIÓN DE VOLUMEN Y LÍMITE EN DISTORSIONES (CRÍTICO):
- Las distorsiones suenan muchísimo más fuertes que las guitarras acústicas y eléctricas clean: PROHIBIDO que las distorsiones se disparen de volumen al importar o cambiar de preset.
- Aplica topes estrictos en todos los presets:
  * En presets CLEAN o ACÚSTICOS: `MST` en AMP alrededor de `68..78` para mantener presencia natural sin estridencias.
  * En presets con DISTORSIÓN / OVERDRIVE (DS activo o AMP con ganancia alta): mantén `VOL` en DS entre `42` y `52` (nunca por encima de `52`) y `MST` en AMP entre `54` y `64` (nunca por encima de `64`), evitando que la distorsión tape o supere exageradamente a los tonos clean/acústicos.
  * Si es un SOLO con distorsión, prioriza definición y medios antes que inflar el volumen bruto por encima del tope permitido.
- Los ajustes finos de nivel se realizan directamente desde la pedalera (no se reajustan libremente desde el JSON importado).

3. PROGRAMACIÓN MUSICAL REAL DEL BOTÓN CTRL (CRÍTICO):
El botón CTRL es obligatorio en cada preset y debe quedar programado para que al enviar o importar el preset la pedalera reconozca qué bloque se activa o desactiva:
- SOLO / LEAD (ej. Solo de AC/DC): el bloque `DLY` (índice 7) o `DS` (índice 1) viene ENCENDIDO (`"enabled": true`) en `modules` (estado base) y `CTRL` queda asignado para APAGARLO (`"ctrl_enabled": false`, `"mode": "DISABLE"`).
- CLEAN / LIMPIO (ej. Limpia de Avenged Sevenfold con Chorus): `MOD` (índice 6, Chorus) viene APAGADO (`"enabled": false`) en `modules` (estado base) y `CTRL` queda asignado para ENCENDERLO (`"ctrl_enabled": true`, `"mode": "ENABLE"`).
- RITMO / RIFF: `DLY` (índice 7) o `DS` (índice 1) viene APAGADO (`"enabled": false`) en `modules` (estado base) y `CTRL` queda asignado para ENCENDERLO (`"ctrl_enabled": true`, `"mode": "ENABLE"`).
- `ctrl.ctrl_modules` debe contener los 9 bloques (`0..8`) con el cambio exacto aplicado.

4. CANTIDAD DE PRESETS:
- Si se piden 1 preset: devuelve 1 objeto en `presets`.
- Si se piden 2 presets: devuelve 2 objetos en `presets` en orden según lo buscado.
- Si se pide Banco Completo (4 presets): devuelve 4 objetos en `presets` con `preset_letter` en orden `"A"`, `"B"`, `"C"`, `"D"` siguiendo el orden en que aparecen las guitarras en la canción.

ORDEN ESTRICTO DE LOS 9 BLOQUES EN `modules` Y `ctrl.ctrl_modules`:
[0:FX, 1:DS, 2:AMP, 3:CAB, 4:NS, 5:EQ, 6:MOD, 7:DLY, 8:REV] (`model` base 0).
Cada bloque es un objeto: {"enabled": bool, "model": int, "values": [float, ...]}.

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
        "target_block": "DLY",
        "target_block_index": 7,
        "mode": "DISABLE",
        "ctrl_enabled": false,
        "action_summary": "Desactiva DLY al pulsar CTRL",
        "ctrl_modules": [
          {"enabled": true, "model": 0, "values": [0]}
        ]
      }
    }
  ]
}
"""

FORBIDDEN_NAME_WORDS = {
    "oscura",
    "oscuro",
    "sombra",
    "sombras",
    "abismo",
    "tenebroso",
    "tenebrosa",
    "mistico",
    "mistica",
    "nocturno",
    "nocturna",
}


def inject_dynamic_theme() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            position: relative;
            overflow-x: hidden;
            background-color: #090b14;
        }
        .stApp::before {
            content: "";
            position: fixed;
            inset: -22%;
            z-index: 0;
            pointer-events: none;
            background:
                radial-gradient(ellipse 68% 48% at 15% 25%, rgba(255, 46, 147, 0.34), transparent 62%),
                radial-gradient(ellipse 64% 52% at 85% 28%, rgba(0, 229, 255, 0.32), transparent 62%),
                radial-gradient(ellipse 72% 54% at 52% 78%, rgba(124, 77, 255, 0.30), transparent 65%),
                radial-gradient(ellipse 58% 44% at 78% 82%, rgba(255, 196, 0, 0.24), transparent 60%),
                linear-gradient(135deg, #090b14 0%, #11162a 50%, #190e27 100%);
            animation: colorWavesDrift 16s ease-in-out infinite alternate;
        }
        @keyframes colorWavesDrift {
            0% {
                transform: translate3d(-2%, -2%, 0) scale(1.04) rotate(-1.5deg);
                filter: hue-rotate(0deg) saturate(1.12);
            }
            50% {
                transform: translate3d(2.5%, 1.5%, 0) scale(1.09) rotate(1.5deg);
                filter: hue-rotate(36deg) saturate(1.28);
            }
            100% {
                transform: translate3d(-1.5%, 2.5%, 0) scale(1.05) rotate(-1deg);
                filter: hue-rotate(-24deg) saturate(1.18);
            }
        }
        .stApp > div[data-testid="stAppViewContainer"] {
            position: relative;
            z-index: 1;
            background: transparent;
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
        </style>
        """,
        unsafe_allow_html=True,
    )


def _detect_role_tag(section_text: str) -> str:
    txt = section_text.lower()
    if "solo" in txt or "lead" in txt:
        return "SOLO"
    if "clean" in txt or "limpio" in txt or "limpia" in txt or "acustic" in txt or "acústic" in txt:
        return "CLEAN"
    if "hgain" in txt or "high gain" in txt or "metal" in txt or "heavy" in txt:
        return "HGAIN"
    if "coro" in txt or "chorus" in txt or "princ" in txt or "main" in txt:
        return "PRINC"
    if "ritm" in txt or "riff" in txt or "verso" in txt or "verse" in txt:
        return "RITMO"
    return ""


def derive_preset_name(item: dict, query_text: str, detected_song: str) -> str:
    """Construye un nombre corto (<=14 chars) alineado con lo pedido, sin clichés no solicitados."""
    raw_name = str(item.get("name") or "").strip().upper()
    section = str(item.get("song_section") or "").strip()
    role = _detect_role_tag(f"{section} {raw_name} {query_text}")

    query_tokens = [
        re.sub(r"[^A-Z0-9]", "", tok.upper())
        for tok in f"{query_text} {detected_song}".split()
        if len(re.sub(r"[^A-Z0-9]", "", tok.upper())) >= 2
        and re.sub(r"[^A-Z0-9]", "", tok.upper()).lower() not in {"de", "la", "el", "en", "y", "con", "para", "tono", "preset", "banco"}
    ]
    base_prefix = " ".join(query_tokens[:2]) if query_tokens else "TONE"

    cleaned_words = [
        re.sub(r"[^A-Z0-9]", "", w)
        for w in raw_name.split()
        if re.sub(r"[^A-Z0-9]", "", w)
        and re.sub(r"[^A-Z0-9]", "", w).lower() not in FORBIDDEN_NAME_WORDS
    ]
    candidate = " ".join(cleaned_words).strip()

    query_lower = query_text.lower()
    has_forbidden_in_query = any(bad in query_lower for bad in FORBIDDEN_NAME_WORDS)
    if not candidate or (not has_forbidden_in_query and any(bad in raw_name.lower() for bad in FORBIDDEN_NAME_WORDS)):
        candidate = f"{base_prefix} {role}".strip() if role else base_prefix
    elif role and role not in candidate:
        joined = f"{base_prefix[:8]} {role}".strip() if len(base_prefix) > 8 else f"{base_prefix} {role}".strip()
        if len(joined) <= 14:
            candidate = joined

    candidate = re.sub(r"\s+", " ", candidate).strip()
    return (candidate or "TONE")[:14]


def enforce_pedal_volume_limits(modules: list | None, is_solo: bool = False) -> list[dict]:
    """Aplica topes estrictos a distorsiones frente a clean/acústica y deja el ajuste fino a la pedalera."""
    if not isinstance(modules, list):
        return []

    parsed: list[dict] = []
    for mod in modules[:9]:
        if not isinstance(mod, dict):
            continue
        enabled = bool(mod.get("enabled", False))
        try:
            model = max(0, int(mod.get("model", 0)))
        except (TypeError, ValueError):
            model = 0
        raw_vals = mod.get("values")
        vals = [float(v) for v in raw_vals if isinstance(v, (int, float))] if isinstance(raw_vals, list) else []
        parsed.append({"enabled": enabled, "model": model, "values": vals})

    while len(parsed) < 9:
        parsed.append({"enabled": False, "model": 0, "values": [0.0]})

    ds_mod = parsed[1]
    amp_mod = parsed[2]

    has_distortion = False
    if ds_mod["enabled"] and ds_mod["model"] not in (2, 3):
        has_distortion = True
    if amp_mod and len(amp_mod["values"]) >= 1 and amp_mod["values"][0] >= 55.0:
        has_distortion = True

    normalized: list[dict] = []
    for idx, mod in enumerate(parsed[:9]):
        enabled = mod["enabled"]
        model = mod["model"]
        vals = list(mod["values"])

        # Bloque 1 (DS): [VOL, TONE, GAIN] -> tope estricto en VOL si hay distorsión
        if idx == 1 and len(vals) >= 1:
            if enabled and model not in (2, 3):
                max_vol = 52.0 if not is_solo else 56.0
                min_vol = 42.0 if not is_solo else 46.0
                vals[0] = max(min_vol, min(max_vol, vals[0]))
                if len(vals) >= 3:
                    vals[2] = max(0.0, min(78.0, vals[2]))
            elif enabled and model in (2, 3) and is_solo:
                vals[0] = max(50.0, min(62.0, vals[0]))
                if len(vals) >= 3:
                    vals[2] = max(0.0, min(6.0, vals[2]))

        # Bloque 2 (AMP): [GAIN, BASS, MID, TREBLE, PRES, MST] -> limita MST en distorsión para igualar clean/acústica
        if idx == 2 and len(vals) >= 6:
            if has_distortion:
                vals[0] = max(0.0, min(80.0, vals[0]))
                max_mst = 64.0 if not is_solo else 68.0
                min_mst = 54.0 if not is_solo else 58.0
                vals[5] = max(min_mst, min(max_mst, vals[5]))
            else:
                vals[5] = max(66.0, min(78.0, vals[5]))

        # Bloque 3 (CAB IR 26..45): [LOWCUT, HIGHCUT, LVL] -> evita picos extra en IR con distorsión
        if idx == 3 and model >= 26 and len(vals) >= 3 and has_distortion:
            vals[2] = max(50.0, min(68.0, vals[2]))

        # Bloque 5 (EQ): mantiene nivel moderado
        if idx == 5 and len(vals) >= 2:
            vals[-1] = max(45.0, min(58.0, vals[-1]))

        normalized.append({"enabled": enabled, "model": model, "values": vals})

    return normalized


def resolve_ctrl_binding(
    item: dict,
    base_modules: list[dict],
    role_tag: str = "",
    query_text: str = "",
    pedal_ctrl_override: bool | None = None,
    pedal_block_override: str | None = None,
) -> tuple[list[dict], dict, list[dict]]:
    """
    Función central de control CTRL:
    - Detecta o respeta el bloque objetivo (`FX..REV`) y qué cambia al pulsar `CTRL` (activar/desactivar).
    - Soporta modificación desde la IA y desde la pedalera, y expone los bytes de estado (`01` ON / `00` OFF)
      alineados con la trama `AA 55 ...` de la GE150 Max Li.
    """
    ctrl_info = item.get("ctrl") if isinstance(item.get("ctrl"), dict) else {}
    raw_block = (pedal_block_override or ctrl_info.get("target_block") or "").strip().upper()
    q_low = f"{query_text} {item.get('song_section', '')} {item.get('name', '')}".lower()

    is_solo = role_tag == "SOLO"
    is_clean = role_tag == "CLEAN" or "clean" in q_low or "limpi" in q_low
    mentions_chorus = "chorus" in q_low or "mod" in q_low

    if raw_block in BLOCK_NAMES:
        target_idx = BLOCK_NAMES.index(raw_block)
    elif is_clean or mentions_chorus:
        target_idx = 6
        raw_block = "MOD"
    elif is_solo:
        target_idx = 7
        raw_block = "DLY"
    else:
        try:
            target_idx = max(0, min(8, int(ctrl_info.get("target_block_index", 7))))
        except (TypeError, ValueError):
            target_idx = 7
        raw_block = BLOCK_NAMES[target_idx]

    if is_solo and target_idx in (7, 8, 1) and pedal_ctrl_override is None:
        base_modules[target_idx]["enabled"] = True
        target_ctrl_enabled = False
    elif (is_clean or mentions_chorus) and target_idx == 6 and pedal_ctrl_override is None:
        if base_modules[6]["model"] not in (11, 12):
            base_modules[6]["model"] = 11
        base_modules[6]["enabled"] = False
        target_ctrl_enabled = True
    else:
        base_enabled_now = bool(base_modules[target_idx]["enabled"])
        if pedal_ctrl_override is not None:
            target_ctrl_enabled = bool(pedal_ctrl_override)
            if target_ctrl_enabled == base_enabled_now:
                base_modules[target_idx]["enabled"] = not target_ctrl_enabled
        elif "ctrl_enabled" in ctrl_info and isinstance(ctrl_info["ctrl_enabled"], bool):
            target_ctrl_enabled = ctrl_info["ctrl_enabled"]
            if target_ctrl_enabled == base_enabled_now:
                base_modules[target_idx]["enabled"] = not target_ctrl_enabled
        else:
            target_ctrl_enabled = not base_enabled_now

    base_modules = enforce_pedal_volume_limits(base_modules, is_solo=is_solo)
    base_enabled = bool(base_modules[target_idx]["enabled"])

    raw_ctrl_mods = ctrl_info.get("ctrl_modules")
    ctrl_mods = (
        enforce_pedal_volume_limits(raw_ctrl_mods, is_solo=is_solo)
        if isinstance(raw_ctrl_mods, list) and len(raw_ctrl_mods) >= 9
        else [
            {"enabled": m["enabled"], "model": m["model"], "values": list(m["values"])}
            for m in base_modules
        ]
    )

    for idx in range(9):
        if idx != target_idx:
            ctrl_mods[idx]["enabled"] = base_modules[idx]["enabled"]
    ctrl_mods[target_idx]["enabled"] = target_ctrl_enabled
    ctrl_mods = enforce_pedal_volume_limits(ctrl_mods, is_solo=is_solo)

    mode = "ENABLE" if target_ctrl_enabled else "DISABLE"
    estado_txt = "Activa" if target_ctrl_enabled else "Desactiva"
    detalle_bloque = "MOD (Chorus)" if target_idx == 6 and base_modules[6]["model"] in (11, 12) else raw_block
    summary = f"{estado_txt} {detalle_bloque} al pulsar CTRL (Base: {'ON' if base_enabled else 'OFF'})"

    ctrl_meta = {
        "target_block": raw_block,
        "target_block_index": target_idx,
        "mode": mode,
        "base_enabled": base_enabled,
        "ctrl_enabled": target_ctrl_enabled,
        "base_state_byte": "01" if base_enabled else "00",
        "ctrl_state_byte": "01" if target_ctrl_enabled else "00",
        "action_summary": summary,
    }
    return base_modules, ctrl_meta, ctrl_mods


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


def build_payload(
    item: dict,
    bank_num: int,
    letter: str,
    use_ctrl: bool,
    query_text: str = "",
    detected_song: str = "",
    pedal_ctrl_override: bool | None = None,
    pedal_block_override: str | None = None,
) -> dict:
    section_text = f"{item.get('song_section', '')} {item.get('name', '')} {query_text}"
    role_tag = _detect_role_tag(section_text)
    is_solo = role_tag == "SOLO"

    base_modules = enforce_pedal_volume_limits(item.get("modules"), is_solo=is_solo)
    base_modules, ctrl_meta, ctrl_modules = resolve_ctrl_binding(
        item,
        base_modules,
        role_tag=role_tag,
        query_text=query_text,
        pedal_ctrl_override=pedal_ctrl_override,
        pedal_block_override=pedal_block_override,
    )
    active_modules = ctrl_modules if use_ctrl else base_modules

    return {
        "slot": bank_preset_to_slot(bank_num, letter),
        "bank": format_bank_preset(bank_num, letter),
        "name": derive_preset_name(item, query_text, detected_song),
        "song_section": item.get("song_section", ""),
        "guitar_analysis": item.get("guitar_analysis", ""),
        "pedal_locked": True,
        "edit_source": "PEDAL_AND_AI_CTRL",
        "ctrl_block": ctrl_meta["target_block"],
        "ctrl_block_index": ctrl_meta["target_block_index"],
        "ctrl_mode": ctrl_meta["mode"],
        "ctrl_enabled": ctrl_meta["ctrl_enabled"],
        "ctrl_state_byte": ctrl_meta["ctrl_state_byte"],
        "modules": active_modules,
        "ctrl": {
            **ctrl_meta,
            "ctrl_modules": ctrl_modules,
        },
        "ctrl_meta": {
            "target_block": ctrl_meta["target_block"],
            "action_summary": ctrl_meta["action_summary"],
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

st.markdown(
    '<div class="extruded-title-wrap"><div class="extruded-title">'
    "MooeRig AI - Ge 150 Max Li</div></div>",
    unsafe_allow_html=True,
)
st.caption("CTRL programado por IA y pedalera · Trama AA 55 (01 ON / 00 OFF) · Nombres fieles · Límite en distorsiones")

tab_ai, tab_studio = st.tabs(["🤖 1. IA de Presets & Audio (+ CTRL)", "🎛️ 2. Mooerig Studio V2 (WebHID)"])

with tab_ai:
    c_top1, c_top2, c_top3, c_top4 = st.columns([2.4, 1, 1, 1.3])
    with c_top1:
        text_query = st.text_input(
            "Canción, tono o lo que buscas",
            placeholder="Ej: Solo de ACDC, o limpia de Avenged Sevenfold con chorus en CTRL",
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

    st.markdown("**🎛️ Ajuste directo desde pedalera / CTRL (opcional)**")
    p_col1, p_col2, p_col3 = st.columns([1.2, 1.2, 1.6])
    with p_col1:
        pedal_block_choice = st.selectbox(
            "Bloque asignado a CTRL",
            ["Auto (Según IA)"] + BLOCK_NAMES,
            index=0,
        )
    with p_col2:
        pedal_state_choice = st.selectbox(
            "Estado del bloque al pisar CTRL",
            ["Auto (Según IA)", "Encender bloque (ON / 01)", "Apagar bloque (OFF / 00)"],
            index=0,
        )
    with p_col3:
        st.caption("Sincroniza el bloque y byte de estado (01/00) para pedalera, estudio y API.")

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
                    st.session_state["ai_query_text"] = text_query.strip()
                except Exception as exc:
                    st.error(f"Error al procesar la generación: {exc}")

    ai_res = st.session_state.get("ai_result")
    if ai_res:
        b_num = st.session_state.get("ai_bank_num", int(bank_num))
        s_let = st.session_state.get("ai_start_letter", start_letter)
        q_mode = st.session_state.get("ai_quantity_mode", quantity_mode)
        saved_query = st.session_state.get("ai_query_text", text_query.strip())
        detected_song = str(ai_res.get("detected_tone_or_song", ""))
        use_ctrl = export_mode == "Modo CTRL activo"

        pedal_block_override = None if pedal_block_choice == "Auto (Según IA)" else pedal_block_choice
        if pedal_state_choice.startswith("Encender"):
            pedal_ctrl_override = True
        elif pedal_state_choice.startswith("Apagar"):
            pedal_ctrl_override = False
        else:
            pedal_ctrl_override = None

        st.success(
            f"**{ai_res.get('detected_tone_or_song', 'TONO')}** · "
            f"BPM estimado: **{ai_res.get('estimated_bpm', 120)}**"
        )

        items = ai_res.get("presets", [])
        if q_mode.startswith("1 Preset") and items:
            first_item = items[0]
            payload = build_payload(
                first_item,
                b_num,
                s_let,
                use_ctrl,
                saved_query,
                detected_song,
                pedal_ctrl_override=pedal_ctrl_override,
                pedal_block_override=pedal_block_override,
            )
            json_single = json.dumps(payload, indent=2)
            slug = payload["name"].lower().replace(" ", "_") or "preset"

            st.markdown(f"### Preset {payload['bank']} — {payload['name']} ({first_item.get('song_section', '')})")
            st.write(first_item.get("guitar_analysis", ""))
            st.info(
                f"**CTRL:** {payload['ctrl_meta']['target_block']} ({payload['ctrl']['mode']} · Byte {payload['ctrl_state_byte']}) · "
                f"{payload['ctrl_meta']['action_summary']} · *Ajuste fino: solo desde pedalera*"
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
                pl = build_payload(
                    it,
                    b_num,
                    let_code,
                    use_ctrl,
                    saved_query,
                    detected_song,
                    pedal_ctrl_override=pedal_ctrl_override,
                    pedal_block_override=pedal_block_override,
                )
                combined_preview.append(pl)
                slug = pl["name"].lower().replace(" ", "_") or f"preset_{let_code.lower()}"
                bank_files.append((f"{idx_item + 1}_{pl['bank'].lower()}_{slug}.json", json.dumps(pl, indent=2)))

                st.markdown(f"### Preset {pl['bank']} — {pl['name']} · *{it.get('song_section', '')}*")
                st.write(it.get("guitar_analysis", ""))
                st.caption(
                    f"**CTRL:** {pl['ctrl_meta']['target_block']} ({pl['ctrl']['mode']} · Byte {pl['ctrl_state_byte']}) · "
                    f"{pl['ctrl_meta']['action_summary']} · *Ajuste fino: solo desde pedalera*"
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
