import io
import json
import zipfile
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

PRESETS_ABCD = ["A", "B", "C", "D"]


class ModulePreset(BaseModel):
    enabled: bool = Field(description="Bloque encendido (true) o apagado (false)")
    model: int = Field(ge=0, description="Índice base 0 del modelo en su bloque")
    values: list[float] = Field(description="Valores exactos de perillas según el modelo")


class CtrlConfig(BaseModel):
    target_block: str = Field(
        description="Bloque principal controlado por CTRL (FX, DS, AMP, CAB, NS, EQ, MOD, DLY, REV o NONE)"
    )
    action_summary: str = Field(
        description="Qué hace CTRL en este preset (ej. Desactiva Chorus en MOD, o activa boost sin ganancia GAIN=0 / VOL=82)"
    )
    ctrl_modules: list[ModulePreset] = Field(
        min_length=9,
        max_length=9,
        description="Estado de los 9 bloques cuando CTRL está activo",
    )


class SinglePresetItem(BaseModel):
    preset_letter: str = Field(description="Letra del preset: A, B, C o D")
    song_section: str = Field(description="Sección o rol de guitarra en la canción (ej. Intro, Rítmica, Coro, Solo)")
    name: str = Field(max_length=14, description="Nombre corto en mayúsculas, máx 14 chars")
    guitar_analysis: str = Field(
        description="Análisis técnico de sonidista y guitarrista: ampli, válvula, micro, cabina, ganancia, EQ y efectos escuchados solo en la guitarra"
    )
    ctrl: CtrlConfig
    modules: list[ModulePreset] = Field(
        min_length=9,
        max_length=9,
        description="Estado base de los 9 bloques [0:FX, 1:DS, 2:AMP, 3:CAB, 4:NS, 5:EQ, 6:MOD, 7:DLY, 8:REV]",
    )


class GE150AudioResponse(BaseModel):
    detected_tone_or_song: str = Field(description="Canción, riff, artista o estilo detectado")
    estimated_bpm: int = Field(ge=40, le=260, description="BPM estimado de la muestra")
    presets: list[SinglePresetItem] = Field(
        min_length=1,
        max_length=4,
        description="Cantidad exacta de presets solicitada (1, 2 o 4 para banco completo A-B-C-D en orden de aparición de las guitarras)",
    )


SYSTEM_PROMPT = """
Eres un guitarrista experto y sonidista profesional especializado en la Mooer GE150 Max Li y Mooerig Studio V2.

REGLAS DE ESCUCHA Y ANÁLISIS DE GUITARRA:
1. Cuando recibas audio (grabado o subido), IGNORA voz, batería, bajo y demás instrumentos: analiza ÚNICAMENTE la guitarra.
2. Identifica con exactitud milimétrica:
   - Amplificador (AMP 0..74) y su ganancia/ecualización.
   - Gabinete (CAB 0..45), válvula de potencia (TUBE 0=OFF,1=EL34,2=6L6,3=EL84,4=6V6), micrófono (MIC 0=SM57,1=U87,2=R121,3=MD421,4=C414), CENTER (0..100) y DISTANCE (0..100).
   - Pedales previos en DS (0..27): saturación, overdrive, o clean boost sin ganancia (GAIN=0..8 y VOLUME=75..88), además de FX (0..11), EQ (0..3), MOD (0..24), DELAY (0..8 con tiempo en ms y SUB-D 0..5) y REVERB (0..7).
3. CONFIGURACIÓN CTRL EN CADA PRESET:
   - Define `target_block`, `action_summary` y `ctrl_modules` (los 9 bloques con CTRL activado) según lo que requiera la guitarra (ej. apagar Chorus en MOD, activar/desactivar Delay, o un boost sin ganancia para levantar volumen).
4. CANTIDAD DE PRESETS:
   - Si se piden 1 preset: devuelve 1 preset con `preset_letter` según lo elegido.
   - Si se piden 2 presets: devuelve 2 presets en orden según lo buscado.
   - Si se pide Banco Completo (4 presets): devuelve exactamente 4 presets con `preset_letter` en orden `"A"`, `"B"`, `"C"`, `"D"` siguiendo el orden en que aparecen las guitarras en la canción.

ORDEN ESTRICTO DE LOS 9 BLOQUES EN `modules` Y `ctrl.ctrl_modules`:
[0:FX, 1:DS, 2:AMP, 3:CAB, 4:NS, 5:EQ, 6:MOD, 7:DLY, 8:REV] (`model` base 0).

CATÁLOGO Y RANGOS DE LA MOOER GE150 MAX LI:
- 0 FX (12 modelos, index 0..11):
  0:Cry Wah, 1:535 Wah, 2:Auto Wah, 3:Talk Wah Ah, 4:Talk Wah Oh, 5:Touch Wah, 6:Yellow Comp, 7:Blue Comp, 8:S Comp, 9:Red Comp, 10:Limit, 11:Inter Reducer.
  * Wah/Talk (0,1,3,4): [POS 0..100, PEAK 0..100, LVL 0..100]
  * Auto Wah (2): [RATE 0..100, RANGE 0..100, PEAK 0..100, LVL 0..100]
  * Touch Wah (5): [SENS 0..100, RANGE 0..100, ATK 0..100, LVL 0..100]
  * Yellow/Blue Comp (6,7): [ATK 0..100, THRES 0..100, RATIO 0..100, LVL 0..100]
  * S Comp (8): [SUS 0..100, LVL 0..100]
  * Red Comp (9): [COMP 0..100, LVL 0..100]
  * Limit (10): [THRES 0..100, LVL 0..100]
  * Inter Reducer (11): [THRES 0..100]

- 1 DS (28 modelos, index 0..27):
  0:Tube DR, 1:808, 2:Pure Boost, 3:Flex Boost, 4:D-Drive, 5:Black Rat, 6:Grey Faze, 7:Muffy, 8:MTL Zone, 9:MTL Master, 10:Obsessive Dist, 11:Jimmy OD, 12:Full Drv, 13:Shred, 14:Beebee Pre, 15:Beebee+, 16:Riet, 17:Tight DS, 18:Full DS, 19:Gold Clon, 20:VX Tube OD, 21:Tight Metal, 22:The Juicer, 23:Rumble Drive, 24:Solo, 25:Blues Mood, 26:Blues Crab, 27:Hustle Drive.
  * Todos (0..27): [VOL 0..100, TONE 0..100, GAIN 0..100]

- 2 AMP (75 modelos, index 0..74; 0..54 amps y 55..74 GNR User):
  0:65 US DLX, 1:65 US TW, 2:59 US BASS, 3:US Sonic, 4:US BLUES CL, 5:US BLUES OD, 6:J800, 7:J900, 8:PLX 100, 9:E650 CL, 10:E650 DS, 11:Powerbell CL, 12:Powerbell DS, 13:Blacknight CL, 14:Blacknight DS, 15:MARK III CL, 16:MARK III DS, 17:MARK V CL, 18:MARK V DS, 19:Tri Rec CL, 20:Tri Rec DS, 21:Rock Verb CL, 22:Rock Verb DS, 23:Citrus 30, 24:Citrus 50, 25:Slow 100 CR, 26:Slow 100 DS, 27:DR ZEE 18 JR, 28:DR ZEE Reck, 29:JET 100H CL, 30:Jet 100H OD, 31:JAZZ 120, 32:UK 30 CL, 33:UK 30 OD, 34:HWT 103, 35:PV 5050 CL, 36:PV 5050 DS, 37:Regal Tone CL, 38:Regal Tone OD1, 39:Regal Tone OD2, 40:Carol CL, 41:Carol OD, 42:Cardeff, 43:EV 5050 CL, 44:EV 5050 DS, 45:HT Club CL, 46:HT Club DS, 47:Hugen CL, 48:Hugen OD, 49:Hugen DS, 50:Koche OD, 51:Koche DS, 52:Acoustic 1, 53:Acoustic 2, 54:Acoustic 3, 55..74:GNR User 56..75.
  * Todos (0..74): [GAIN 0..100, BASS 0..100, MID 0..100, TREBLE 0..100, PRES 0..100, MST 0..100]

- 3 CAB (46 modelos, index 0..45; 0..25 cabs y 26..45 IR User):
  0:US DLX 112, 1:US TWN 212, 2:US Bass 410, 3:Sonic 112, 4:Blues 112, 5:1960 412, 6:Eagle P412, 7:Eagle S412, 8:Mark 112, 9:Rec 412, 10:Citrus 412, 11:Citrus 212, 12:Slow 412, 13:Dr Zee 112 (A), 14:Dr Zee 112 (B), 15:Jazz 212, 16:UK 212, 17:HWT 412, 18:PV 5050 412, 19:Regal Tone 110, 20:Two Stones 212, 21:Cardeff 112, 22:EV 5050 412, 23:HT 412, 24:Gas Station 412, 25:Accoustic 112, 26..45:IR User 27..46.
  * 0..25: [TUBE 0..4, MIC 0..4, CENTER 0..100, DISTANCE 0..100]
  * 26..45: [LOWCUT 20..500, HIGHCUT 1.0..20.0, LVL 0..100]

- 4 NS (3 modelos, index 0..2):
  0:Noise Killer, 1:Inter Reducer, 2:Noise Gate.
  * 0,1: [THRES 0..100]
  * 2: [THRES 0..100, ATK 0..100, REL 0..100, DAMP 0..100]

- 5 EQ (4 modelos, index 0..3):
  0:Mooer G -> [100Hz -18..18, 250Hz -18..18, 630Hz -18..18, 1.6kHz -18..18, 4kHz -18..18, LVL 0..100]
  1:Mooer HM -> [80Hz -18..18, 240Hz -18..18, 750Hz -18..18, 2.2kHz -18..18, 6.6kHz -18..18, LVL 0..100]
  2:Mooer G-6 -> [100Hz -18..18, 200Hz -18..18, 400Hz -18..18, 800Hz -18..18, 1.6kHz -18..18, 3.2kHz -18..18, LVL 0..100]
  3:Custom EQ -> [LOW GAIN -18..18, LOW FREQ 20..500, MID GAIN -18..18, MID FREQ 200..4000, HIGH GAIN -18..18, HIGH FREQ 1.0..16.0, LVL 0..100]

- 6 MOD (25 modelos, index 0..24):
  0:Phaser, 1:Step Phaser, 2:Fat Phaser, 3:Flanger, 4:Jet Flanger -> [RATE, DEPTH, F.BACK 0..100]
  5:Tremolo, 6:Stutter -> [RATE, DEPTH, BIAS 0..100]
  7:Vibrato -> [RATE, DEPTH, MIX 0..100]
  8:Pitch Shift -> [PITCH -12..24, DRY 0..100, WET 0..100]
  9:Detune -> [DETUNE -50..50, DRY 0..100, WET 0..100]
  10:Rotary -> [RATE, DEPTH, MIX 0..100]
  11:Ana Chorus, 12:Tri Chorus -> [RATE, DEPTH, TONE, MIX 0..100]
  13:Ring Mod -> [FREQ, TONE, MIX 0..100]
  14:Q-Filter, 15:High Pass, 16:Low Pass -> [FREQ, PEAK, MIX 0..100]
  17:Slow Gear -> [SENS, ATTACK 0..100]
  18:Lofi -> [SAMPLE, BIT, MIX 0..100]
  19:Multi Phaser, 20:Modern Phaser -> [RATE, DEPTH, F.BACK, MIX 0..100]
  21:Flanger Pro -> [RATE, DEPTH, F.BACK, MANUAL, MIX 0..100]
  22:Modern Rotary -> [RATE, DEPTH, BALANCE, MIX 0..100]
  23:Optical Tremolo -> [RATE, DEPTH, WAVE 0..100]
  24:Octave -> [SUB, UPPER, DRY 0..100]

- 7 DELAY (9 modelos, index 0..8; SUB-D 0..5 = 0:OFF,1:1/4,2:1/8,3:1/8D,4:1/8T,5:1/16):
  0:Digital(2000ms), 2:Real(2000ms), 5:Reverse(2000ms), 6:Pingpong(2000ms) -> [LVL, F.BACK 0..100, TIME 20..2000, SUB-D 0..5]
  1:Analog(1000ms) -> [LVL, F.BACK 0..100, TIME 20..1000, SUB-D 0..5]
  3:Tape(1500ms) -> [LVL, F.BACK 0..100, TIME 20..1500, SUB-D 0..5]
  4:Mod(2000ms) -> [LVL, F.BACK 0..100, TIME 20..2000, RATE 0..100, DEPTH 0..100, SUB-D 0..5]
  7:Dynamic(2000ms) -> [LVL, F.BACK 0..100, TIME 20..2000, THRES 0..100, SUB-D 0..5]
  8:Dual Delay(2000ms) -> [LVL, TIME A 20..2000, F.BACK A 0..100, TIME B 20..2000, F.BACK B 0..100, SUB-D 0..5]

- 8 REVERB (8 modelos, index 0..7):
  0:Room, 1:Hall, 2:Church, 3:Plate, 4:Spring, 6:Cave -> [PRE DELAY, LVL, DECAY, TONE 0..100]
  5:Mod -> [PRE DELAY, LVL, DECAY, TONE, MOD 0..100]
  7:Shimmer -> [PRE DELAY, LVL, DECAY, TONE, SHIMMER 0..100]
"""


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


def build_payload(item: dict, bank_num: int, letter: str, use_ctrl: bool) -> dict:
    modules = item["ctrl"]["ctrl_modules"] if use_ctrl else item["modules"]
    return {
        "slot": bank_preset_to_slot(bank_num, letter),
        "bank": format_bank_preset(bank_num, letter),
        "name": str(item.get("name", "TONE"))[:14].upper(),
        "song_section": item.get("song_section", ""),
        "guitar_analysis": item.get("guitar_analysis", ""),
        "modules": modules,
        "ctrl_meta": {
            "target_block": item["ctrl"]["target_block"],
            "action_summary": item["ctrl"]["action_summary"],
        },
    }


def make_zip_bytes(files: list[tuple[str, str]]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname, content in files:
            zf.writestr(fname, content)
    return buf.getvalue()


st.title("🎸 Mooerig AI Studio — GE150 Max Li")
st.caption("Escucha solo la guitarra en tu audio o texto · Banco + Preset (A/B/C/D) · CTRL · Pack x3 o Banco completo (4 presets)")

api_key = st.secrets.get("GEMINI_API_KEY", "").strip()
model_name = st.secrets.get("GEMINI_MODEL", "gemini-2.5-flash")

tab_ai, tab_studio = st.tabs(["🤖 1. IA de Presets & Audio (+ CTRL)", "🎛️ 2. Mooerig Studio V2 (WebHID)"])

with tab_ai:
    c_top1, c_top2, c_top3, c_top4 = st.columns([2.4, 1, 1, 1.3])
    with c_top1:
        text_query = st.text_input(
            "Canción, tono o lo que buscas",
            placeholder="Ej: Sweet Child O Mine, riff + solo, o banco completo en orden de la canción",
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
                response_schema=GE150AudioResponse,
                temperature=0.3,
            )
            with st.spinner("Analizando guitarra y calibrando GE150 Max Li..."):
                try:
                    resp = client.models.generate_content(
                        model=model_name,
                        contents=contents,
                        config=config,
                    )
                    result_data = json.loads(resp.text)
                    st.session_state["ai_result"] = result_data
                    st.session_state["ai_bank_num"] = int(bank_num)
                    st.session_state["ai_start_letter"] = start_letter
                    st.session_state["ai_quantity_mode"] = quantity_mode
                except Exception as exc:
                    st.error(f"Error al procesar la generación: {exc}")

    ai_res = st.session_state.get("ai_result")
    if ai_res:
        b_num = st.session_state.get("ai_bank_num", int(bank_num))
        s_let = st.session_state.get("ai_start_letter", start_letter)
        q_mode = st.session_state.get("ai_quantity_mode", quantity_mode)
        use_ctrl = export_mode == "Modo CTRL activo"

        st.success(
            f"**{ai_res.get('detected_tone_or_song', 'TONO')}** · "
            f"BPM estimado: **{ai_res.get('estimated_bpm', 120)}**"
        )

        items = ai_res.get("presets", [])
        if q_mode.startswith("1 Preset") and items:
            first_item = items[0]
            payload = build_payload(first_item, b_num, s_let, use_ctrl)
            json_single = json.dumps(payload, indent=2)
            slug = payload["name"].lower().replace(" ", "_") or "preset"

            st.markdown(f"### Preset {payload['bank']} — {payload['name']} ({first_item.get('song_section', '')})")
            st.write(first_item.get("guitar_analysis", ""))
            st.info(f"**CTRL:** {first_item['ctrl']['target_block']} · {first_item['ctrl']['action_summary']}")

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
            letters_assigned = []
            if q_mode.startswith("Banco completo"):
                letters_assigned = PRESETS_ABCD[: len(items)]
            else:
                s_idx = PRESETS_ABCD.index(s_let)
                letters_assigned = [PRESETS_ABCD[(s_idx + i) % 4] for i in range(len(items))]

            bank_files: list[tuple[str, str]] = []
            combined_preview = []
            for idx_item, it in enumerate(items):
                let_code = letters_assigned[idx_item]
                pl = build_payload(it, b_num, let_code, use_ctrl)
                combined_preview.append(pl)
                slug = pl["name"].lower().replace(" ", "_") or f"preset_{let_code.lower()}"
                bank_files.append((f"{idx_item + 1}_{pl['bank'].lower()}_{slug}.json", json.dumps(pl, indent=2)))

                st.markdown(f"### Preset {pl['bank']} — {pl['name']} · *{it.get('song_section', '')}*")
                st.write(it.get("guitar_analysis", ""))
                st.caption(f"**CTRL:** {it['ctrl']['target_block']} · {it['ctrl']['action_summary']}")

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
