import json
from pathlib import Path
import streamlit as st
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

st.set_page_config(
    page_title="Mooerig AI Studio — GE150 Max Li",
    page_icon="🎸",
    layout="wide",
)


class ModulePreset(BaseModel):
    enabled: bool = Field(description="Bloque encendido (true) o apagado (false)")
    model: int = Field(ge=0, description="Índice base 0 del modelo en su bloque")
    values: list[float] = Field(description="Valores exactos de las perillas según el modelo")


class CtrlConfig(BaseModel):
    target_block: str = Field(
        description="Bloque principal controlado por CTRL (FX, DS, AMP, CAB, NS, EQ, MOD, DLY, REV o NONE)"
    )
    action_summary: str = Field(
        description="Qué hace CTRL en este preset (ej. Activa/sube DS para el solo o activa DLY)"
    )
    ctrl_modules: list[ModulePreset] = Field(
        min_length=9,
        max_length=9,
        description="Estado de los 9 bloques cuando CTRL está activo",
    )


class GE150UnifiedPreset(BaseModel):
    slot: int = Field(default=1, ge=1, le=200)
    bank: str = Field(default="1A", max_length=4)
    name: str = Field(max_length=14, description="Nombre corto en mayúsculas, máx 14 chars")
    ctrl: CtrlConfig
    modules: list[ModulePreset] = Field(
        min_length=9,
        max_length=9,
        description="Estado base de los 9 bloques [0:FX, 1:DS, 2:AMP, 3:CAB, 4:NS, 5:EQ, 6:MOD, 7:DLY, 8:REV]",
    )


SYSTEM_PROMPT = """
Eres un ingeniero de sonido experto en la Mooer GE150 Max Li y en su formato JSON de Mooerig Studio V2.
Cuando el usuario pida un tono, artista o canción (por ejemplo 'Sweet Child O Mine'), genera un preset listo para descargar e importar con exactitud milimétrica:

1. ORDEN ESTRICTO DE LOS 9 BLOQUES EN `modules` Y `ctrl.ctrl_modules`:
   [0:FX, 1:DS, 2:AMP, 3:CAB, 4:NS, 5:EQ, 6:MOD, 7:DLY, 8:REV]
   Todos los índices `model` son base 0 (`0` a `N-1`).

2. CONFIGURACIÓN `ctrl`:
   Configura `target_block`, `action_summary` y `ctrl_modules` (los 9 bloques con CTRL activado) para que al pulsar CTRL en la pedalera se active el cambio musical clave (ej. boost de ganancia/volumen en DS/AMP o activación de Delay/Wah/Modulación para el solo o puente).

3. CATÁLOGO Y RECORRIDOS EXACTOS DE LA GE150 MAX LI:
   - Bloque 0 — FX (12 modelos, index 0..11):
     0:Cry Wah, 1:535 Wah, 2:Auto Wah, 3:Talk Wah Ah, 4:Talk Wah Oh, 5:Touch Wah, 6:Yellow Comp, 7:Blue Comp, 8:S Comp, 9:Red Comp, 10:Limit, 11:Inter Reducer.
     * Wah/Talk (0,1,3,4): [POSITION 0..100, PEAK 0..100, LEVEL 0..100]
     * Auto Wah (2): [RATE 0..100, RANGE 0..100, PEAK 0..100, LEVEL 0..100]
     * Touch Wah (5): [SENS 0..100, RANGE 0..100, ATTACK 0..100, LEVEL 0..100]
     * Yellow/Blue Comp (6,7): [ATTACK 0..100, THRES 0..100, RATIO 0..100, LEVEL 0..100]
     * S Comp (8): [SUSTAIN 0..100, LEVEL 0..100]
     * Red Comp (9): [COMP 0..100, LEVEL 0..100]
     * Limit (10): [THRES 0..100, LEVEL 0..100]
     * Inter Reducer (11): [THRES 0..100]

   - Bloque 1 — DS (28 modelos, index 0..27):
     0:Tube DR, 1:808, 2:Pure Boost, 3:Flex Boost, 4:D-Drive, 5:Black Rat, 6:Grey Faze, 7:Muffy, 8:MTL Zone, 9:MTL Master, 10:Obsessive Dist, 11:Jimmy OD, 12:Full Drv, 13:Shred, 14:Beebee Pre, 15:Beebee+, 16:Riet, 17:Tight DS, 18:Full DS, 19:Gold Clon, 20:VX Tube OD, 21:Tight Metal, 22:The Juicer, 23:Rumble Drive, 24:Solo, 25:Blues Mood, 26:Blues Crab, 27:Hustle Drive.
     * Todos (0..27): [VOLUME 0..100, TONE 0..100, GAIN 0..100]

   - Bloque 2 — AMP (75 modelos, index 0..74; 0..54 amps y 55..74 GNR User):
     0:65 US DLX, 1:65 US TW, 2:59 US BASS, 3:US Sonic, 4:US BLUES CL, 5:US BLUES OD, 6:J800, 7:J900, 8:PLX 100, 9:E650 CL, 10:E650 DS, 11:Powerbell CL, 12:Powerbell DS, 13:Blacknight CL, 14:Blacknight DS, 15:MARK III CL, 16:MARK III DS, 17:MARK V CL, 18:MARK V DS, 19:Tri Rec CL, 20:Tri Rec DS, 21:Rock Verb CL, 22:Rock Verb DS, 23:Citrus 30, 24:Citrus 50, 25:Slow 100 CR, 26:Slow 100 DS, 27:DR ZEE 18 JR, 28:DR ZEE Reck, 29:JET 100H CL, 30:Jet 100H OD, 31:JAZZ 120, 32:UK 30 CL, 33:UK 30 OD, 34:HWT 103, 35:PV 5050 CL, 36:PV 5050 DS, 37:Regal Tone CL, 38:Regal Tone OD1, 39:Regal Tone OD2, 40:Carol CL, 41:Carol OD, 42:Cardeff, 43:EV 5050 CL, 44:EV 5050 DS, 45:HT Club CL, 46:HT Club DS, 47:Hugen CL, 48:Hugen OD, 49:Hugen DS, 50:Koche OD, 51:Koche DS, 52:Acoustic 1, 53:Acoustic 2, 54:Acoustic 3, 55..74:GNR User 56..75.
     * Todos (0..74): [GAIN 0..100, BASS 0..100, MID 0..100, TREBLE 0..100, PRES 0..100, MST 0..100]

   - Bloque 3 — CAB (46 modelos, index 0..45; 0..25 gabinetes y 26..45 IR User):
     0:US DLX 112, 1:US TWN 212, 2:US Bass 410, 3:Sonic 112, 4:Blues 112, 5:1960 412, 6:Eagle P412, 7:Eagle S412, 8:Mark 112, 9:Rec 412, 10:Citrus 412, 11:Citrus 212, 12:Slow 412, 13:Dr Zee 112 (A), 14:Dr Zee 112 (B), 15:Jazz 212, 16:UK 212, 17:HWT 412, 18:PV 5050 412, 19:Regal Tone 110, 20:Two Stones 212, 21:Cardeff 112, 22:EV 5050 412, 23:HT 412, 24:Gas Station 412, 25:Accoustic 112, 26..45:IR User 27..46.
     * Gabinetes internos (0..25): [TUBE index 0..4 (0=OFF,1=EL34,2=6L6,3=EL84,4=6V6), MIC index 0..4 (0=SM57,1=U87,2=R121,3=MD421,4=C414), CENTER 0..100, DISTANCE 0..100]
     * IR User (26..45): [LOW CUT 20..500, HIGH CUT 1.0..20.0, LEVEL 0..100]

   - Bloque 4 — NS (3 modelos, index 0..2):
     0:Noise Killer, 1:Inter Reducer, 2:Noise Gate.
     * 0,1: [THRES 0..100]
     * 2 (Noise Gate): [THRES 0..100, ATTACK 0..100, RELEASE 0..100, DAMP 0..100]

   - Bloque 5 — EQ (4 modelos, index 0..3):
     0:Mooer G -> [100Hz -18..18, 250Hz -18..18, 630Hz -18..18, 1.6kHz -18..18, 4kHz -18..18, LEVEL 0..100]
     1:Mooer HM -> [80Hz -18..18, 240Hz -18..18, 750Hz -18..18, 2.2kHz -18..18, 6.6kHz -18..18, LEVEL 0..100]
     2:Mooer G-6 -> [100Hz -18..18, 200Hz -18..18, 400Hz -18..18, 800Hz -18..18, 1.6kHz -18..18, 3.2kHz -18..18, LEVEL 0..100]
     3:Custom EQ -> [LOW GAIN -18..18, LOW FREQ 20..500, MID GAIN -18..18, MID FREQ 200..4000, HIGH GAIN -18..18, HIGH FREQ 1.0..16.0, LEVEL 0..100]

   - Bloque 6 — MOD (25 modelos, index 0..24):
     0:Phaser, 1:Step Phaser, 2:Fat Phaser, 3:Flanger, 4:Jet Flanger -> [RATE 0..100, DEPTH 0..100, F.BACK 0..100]
     5:Tremolo, 6:Stutter -> [RATE 0..100, DEPTH 0..100, BIAS 0..100]
     7:Vibrato -> [RATE 0..100, DEPTH 0..100, MIX 0..100]
     8:Pitch Shift -> [PITCH -12..24, DRY 0..100, WET 0..100]
     9:Detune -> [DETUNE -50..50, DRY 0..100, WET 0..100]
     10:Rotary -> [RATE 0..100, DEPTH 0..100, MIX 0..100]
     11:Ana Chorus, 12:Tri Chorus -> [RATE 0..100, DEPTH 0..100, TONE 0..100, MIX 0..100]
     13:Ring Mod -> [FREQ 0..100, TONE 0..100, MIX 0..100]
     14:Q-Filter, 15:High Pass, 16:Low Pass -> [FREQ 0..100, PEAK 0..100, MIX 0..100]
     17:Slow Gear -> [SENS 0..100, ATTACK 0..100]
     18:Lofi -> [SAMPLE 0..100, BIT 0..100, MIX 0..100]
     19:Multi Phaser, 20:Modern Phaser -> [RATE 0..100, DEPTH 0..100, F.BACK 0..100, MIX 0..100]
     21:Flanger Pro -> [RATE 0..100, DEPTH 0..100, F.BACK 0..100, MANUAL 0..100, MIX 0..100]
     22:Modern Rotary -> [RATE 0..100, DEPTH 0..100, BALANCE 0..100, MIX 0..100]
     23:Optical Tremolo -> [RATE 0..100, DEPTH 0..100, WAVE 0..100]
     24:Octave -> [SUB 0..100, UPPER 0..100, DRY 0..100]

   - Bloque 7 — DELAY (9 modelos, index 0..8; SUB-D index 0..5 = 0:OFF,1:1/4,2:1/8,3:1/8D,4:1/8T,5:1/16):
     0:Digital (max 2000ms), 2:Real (max 2000ms), 5:Reverse (max 2000ms), 6:Pingpong (max 2000ms) -> [LEVEL 0..100, F.BACK 0..100, TIME 20..maxMs, SUB-D 0..5]
     1:Analog (max 1000ms) -> [LEVEL 0..100, F.BACK 0..100, TIME 20..1000, SUB-D 0..5]
     3:Tape (max 1500ms) -> [LEVEL 0..100, F.BACK 0..100, TIME 20..1500, SUB-D 0..5]
     4:Mod (max 2000ms) -> [LEVEL 0..100, F.BACK 0..100, TIME 20..2000, RATE 0..100, DEPTH 0..100, SUB-D 0..5]
     7:Dynamic (max 2000ms) -> [LEVEL 0..100, F.BACK 0..100, TIME 20..2000, THRES 0..100, SUB-D 0..5]
     8:Dual Delay (max 2000ms) -> [LEVEL 0..100, TIME A 20..2000, F.BACK A 0..100, TIME B 20..2000, F.BACK B 0..100, SUB-D 0..5]

   - Bloque 8 — REVERB (8 modelos, index 0..7):
     0:Room, 1:Hall, 2:Church, 3:Plate, 4:Spring, 6:Cave -> [PRE DELAY 0..100, LEVEL 0..100, DECAY 0..100, TONE 0..100]
     5:Mod -> [PRE DELAY 0..100, LEVEL 0..100, DECAY 0..100, TONE 0..100, MOD 0..100]
     7:Shimmer -> [PRE DELAY 0..100, LEVEL 0..100, DECAY 0..100, TONE 0..100, SHIMMER 0..100]
"""


def compute_bank(slot: int) -> str:
    channels = ["A", "B", "C", "D"]
    z = max(1, min(200, int(slot))) - 1
    return f"{(z // 4) + 1}{channels[z % 4]}"


def load_studio_html() -> str:
    html_path = Path(__file__).with_name("mooerig_studio.html")
    if html_path.exists():
        return html_path.read_text(encoding="utf-8")
    return ""


st.title("🎸 Mooerig AI Studio — GE150 Max Li")
st.caption("IA generadora + consola WebHID unificada con configuración CTRL lista para descargar e importar")

api_key = st.secrets.get("GEMINI_API_KEY", "").strip()
model_name = st.secrets.get("GEMINI_MODEL", "gemini-2.5-flash")

tab_ai, tab_studio = st.tabs(["🤖 1. IA de Presets (+ CTRL)", "🎛️ 2. Mooerig Studio V2 (WebHID)"])

with tab_ai:
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        prompt_query = st.text_input(
            "Pide tu tono o canción",
            placeholder="Ej: Sweet Child O Mine riff y solo con CTRL",
        )
    with col2:
        slot_num = st.number_input("Slot (1-200)", min_value=1, max_value=200, value=1)
    with col3:
        export_mode = st.selectbox("Estado al exportar", ["Base (Normal)", "Modo CTRL activo"])

    guitar_setup = st.text_input(
        "Guitarra / pastillas (opcional)",
        placeholder="Ej: Humbucker / hot rail con coil-split",
    )

    if st.button("⚡ Generar Preset Completo", type="primary"):
        if not api_key:
            st.warning("Configura GEMINI_API_KEY en st.secrets para generar presets.")
        elif not prompt_query.strip():
            st.warning("Escribe el tono, canción o estilo que necesitas.")
        else:
            full_prompt = (
                f"Genera un preset para: {prompt_query.strip()}. "
                f"Slot: {int(slot_num)} ({compute_bank(int(slot_num))})."
            )
            if guitar_setup.strip():
                full_prompt += f" Setup de guitarra: {guitar_setup.strip()}."

            client = genai.Client(api_key=api_key)
            config = types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                response_schema=GE150UnifiedPreset,
                temperature=0.35,
            )
            with st.spinner("Calculando bloques, perillas y estado CTRL..."):
                try:
                    resp = client.models.generate_content(
                        model=model_name,
                        contents=full_prompt,
                        config=config,
                    )
                    data = json.loads(resp.text)
                    data["slot"] = int(slot_num)
                    data["bank"] = compute_bank(int(slot_num))
                    data["name"] = str(data.get("name", "TONE"))[:14].upper()
                    st.session_state["generated_preset"] = data
                except Exception as exc:
                    st.error(f"Error al generar preset: {exc}")

    preset = st.session_state.get("generated_preset")
    if preset:
        active_modules = (
            preset["ctrl"]["ctrl_modules"]
            if export_mode == "Modo CTRL activo"
            else preset["modules"]
        )
        importable_payload = {
            "slot": preset["slot"],
            "bank": preset["bank"],
            "name": preset["name"],
            "modules": active_modules,
            "ctrl_meta": {
                "target_block": preset["ctrl"]["target_block"],
                "action_summary": preset["ctrl"]["action_summary"],
            },
        }
        json_str = json.dumps(importable_payload, indent=2)
        file_slug = preset["name"].lower().replace(" ", "_") or "preset"

        st.success(
            f"Listo: **{preset['name']}** ({preset['bank']} / Slot #{preset['slot']}) — "
            f"**CTRL:** {preset['ctrl']['target_block']} · {preset['ctrl']['action_summary']}"
        )
        st.download_button(
            "📥 Descargar .json listo para Importar",
            data=json_str,
            file_name=f"{file_slug}_ge150.json",
            mime="application/json",
        )
        st.json(importable_payload)

with tab_studio:
    studio_html = load_studio_html()
    if studio_html:
        st.components.v1.html(studio_html, height=1150, scrolling=True)
    else:
        st.info(
            "Crea el archivo `mooerig_studio.html` en la raíz del repositorio junto a `app.py` "
            "para cargar la consola WebHID aquí mismo."
        )
