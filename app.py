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
El botón CTRL debe venir listo para usarse apenas se importe el preset, aplicando estas reglas según el tipo de guitarra:
- CASO A — PRESET DE SOLO / LEAD (ej. Solo de AC/DC, Slash, etc.):
  * En `modules` (estado base al cargar el preset), el bloque `DLY` (Delay, índice 7) o `DS` (Boost, índice 1) debe venir ENCENDIDO (`"enabled": true`) listo para solear.
  * El botón `CTRL` debe programarse sobre ese bloque (`"target_block": "DLY"`, `"target_block_index": 7`) para APAGARLO (`"ctrl_enabled": false`, `"mode": "DISABLE"`) al pulsar CTRL y dejar el tono seco/base.
- CASO B — PRESET CLEAN / LIMPIO (ej. Limpia de Avenged Sevenfold, baladas, arpegios):
  * En `modules` (estado base), `MOD` (Chorus, índice 6, model 11 Ana Chorus o 12 Tri Chorus) debe venir APAGADO (`"enabled": false`) para sonar limpio puro.
  * El botón `CTRL` debe programarse sobre `MOD` (`"target_block": "MOD"`, `"target_block_index": 6`) para ENCENDER el Chorus (`"ctrl_enabled": true`, `"mode": "ENABLE"`) al pulsar CTRL.
- CASO C — PRESET RÍTMICO / RIFF:
  * En `modules` (estado base), `DLY` (índice 7) o `DS` (índice 1) viene APAGADO (`"enabled": false`), y `CTRL` lo ENCIENDE (`"ctrl_enabled": true`, `"mode": "ENABLE"`).
- Asegúrate de que `ctrl.ctrl_modules` tenga los 9 bloques completos (`0..8`) con el bloque objetivo ya cambiado al estado `ctrl_enabled`.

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


def build_ctrl_config(
    item: dict,
    base_modules: list[dict],
    role_tag: str = "",
    query_text: str = "",
) -> tuple[list[dict], dict, list[dict]]:
    """
    Asegura coherencia musical entre estado base y CTRL:
    - SOLO: bloque objetivo (DLY o DS boost) arranca ON en base y CTRL lo apaga (OFF).
    - CLEAN / CHORUS: bloque objetivo (MOD Chorus) arranca OFF en base y CTRL lo enciende (ON).
    """
    ctrl_info = item.get("ctrl") if isinstance(item.get("ctrl"), dict) else {}
    raw_block = str(ctrl_info.get("target_block") or "").strip().upper()
    q_low = f"{query_text} {item.get('song_section', '')} {item.get('name', '')}".lower()

    is_solo = role_tag == "SOLO"
    is_clean = role_tag == "CLEAN" or "clean" in q_low or "limpi" in q_low
    mentions_chorus = "chorus" in q_low or "mod" in q_low

    if raw_block in BLOCK_NAMES:
        target_idx = BLOCK_NAMES.index(raw_block)
    elif is_clean or mentions_chorus:
        target_idx = 6  # MOD (Chorus)
        raw_block = "MOD"
    elif is_solo:
        target_idx = 7  # DLY
        raw_block = "DLY"
    else:
        try:
            target_idx = max(0, min(8, int(ctrl_info.get("target_block_index", 7))))
        except (TypeError, ValueError):
            target_idx = 7
        raw_block = BLOCK_NAMES[target_idx]

    # Ajusta estado base vs CTRL según el propósito musical del preset
    if is_solo and target_idx in (7, 8, 1):
        # En un solo: el efecto (Delay/Boost) viene encendido en base y CTRL lo apaga
        base_modules[target_idx]["enabled"] = True
        target_ctrl_enabled = False
    elif (is_clean or mentions_chorus) and target_idx == 6:
        # En una limpia (ej. Avenged Sevenfold): Chorus empieza apagado y CTRL lo enciende
        if base_modules[6]["model"] not in (11, 12):
            base_modules[6]["model"] = 11  # Ana Chorus
        base_modules[6]["enabled"] = False
        target_ctrl_enabled = True
    else:
        base_enabled = bool(base_modules[target_idx]["enabled"])
        if "ctrl_enabled" in ctrl_info and isinstance(ctrl_info["ctrl_enabled"], bool):
            target_ctrl_enabled = ctrl_info["ctrl_enabled"]
            if target_ctrl_enabled == base_enabled:
                base_modules[target_idx]["enabled"] = not target_ctrl_enabled
        else:
            target_ctrl_enabled = not base_enabled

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

    # Sincroniza los demás bloques con el estado base para que CTRL cambie exactamente el bloque asignado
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
) -> dict:
    section_text = f"{item.get('song_section', '')} {item.get('name', '')} {query_text}"
    role_tag = _detect_role_tag(section_text)
    is_solo = role_tag == "SOLO"

    base_modules = enforce_pedal_volume_limits(item.get("modules"), is_solo=is_solo)
    base_modules, ctrl_meta, ctrl_modules = build_ctrl_config(
        item,
        base_modules,
        role_tag=role_tag,
        query_text=query_text,
    )
    active_modules = ctrl_modules if use_ctrl else base_modules

    return {
        "slot": bank_preset_to_slot(bank_num, letter),
        "bank": format_bank_preset(bank_num, letter),
        "name": derive_preset_name(item, query_text, detected_song),
        "song_section": item.get("song_section", ""),
        "guitar_analysis": item.get("guitar_analysis", ""),
        "pedal_locked": True,
        "edit_source": "PEDAL_ONLY",
        "ctrl_block": ctrl_meta["target_block"],
        "ctrl_block_index": ctrl_meta["target_block_index"],
        "ctrl_mode": ctrl_meta["mode"],
        "ctrl_enabled": ctrl_meta["ctrl_enabled"],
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
st.caption("Solo con Delay desactivable por CTRL · Limpia + Chorus activable por CTRL · Nombres fieles · Límite en distorsiones")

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

        st.success(
            f"**{ai_res.get('detected_tone_or_song', 'TONO')}** · "
            f"BPM estimado: **{ai_res.get('estimated_bpm', 120)}**"
        )

        items = ai_res.get("presets", [])
        if q_mode.startswith("1 Preset") and items:
            first_item = items[0]
            payload = build_payload(first_item, b_num, s_let, use_ctrl, saved_query, detected_song)
            json_single = json.dumps(payload, indent=2)
            slug = payload["name"].lower().replace(" ", "_") or "preset"

            st.markdown(f"### Preset {payload['bank']} — {payload['name']} ({first_item.get('song_section', '')})")
            st.write(first_item.get("guitar_analysis", ""))
            st.info(
                f"**CTRL:** {payload['ctrl_meta']['target_block']} ({payload['ctrl']['mode']}) · "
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
                pl = build_payload(it, b_num, let_code, use_ctrl, saved_query, detected_song)
                combined_preview.append(pl)
                slug = pl["name"].lower().replace(" ", "_") or f"preset_{let_code.lower()}"
                bank_files.append((f"{idx_item + 1}_{pl['bank'].lower()}_{slug}.json", json.dumps(pl, indent=2)))

                st.markdown(f"### Preset {pl['bank']} — {pl['name']} · *{it.get('song_section', '')}*")
                st.write(it.get("guitar_analysis", ""))
                st.caption(
                    f"**CTRL:** {pl['ctrl_meta']['target_block']} ({pl['ctrl']['mode']}) · "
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
