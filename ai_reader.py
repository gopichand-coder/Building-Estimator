import io
import json
import re
import time
from PIL import Image
from google import genai
from google.genai import types

PROMPT = """You are a senior Civil Engineer and Quantity Surveyor (Indian IS 1200 Centre Line Method).
Inspect the uploaded Floor Plan and/or Cross-Section (C/S) diagram VERY CAREFULLY.
RULES FOR EXACT ACCURACY:
1. Read ONLY the actual printed numbers on the drawings. Convert mm/cm/ft to METERS (e.g., 300 mm = 0.30, 150 mm = 0.15, 1000 mm = 1.00).
2. List every enclosed room and add their areas for floor_area. (Do NOT include an open verandah in enclosed room area unless labeled as a room.)
3. Overall outer length (bldg_L) and breadth (bldg_B) = sum of room clear spans + all wall thicknesses + verandah width (if any).
4. outer_cl = 2 * ((bldg_L - outer_t) + (bldg_B - outer_t)). Double check this math!
5. n_cross = number of internal cross/partition walls (including wall between room and verandah). cross_len = sum of their CLEAR spans between inner faces of outer walls.
6. From Cross-Section (C/S):
   - trench_w = PCC width, pcc_d = PCC depth
   - 1st footing (bottom-most above PCC): f1_w, f1_d
   - 2nd footing step (if stepped, else 0): s2_w, s2_d
   - 3rd footing step (if stepped, else 0): s3_w, s3_d
   - exc_depth = TOTAL excavation depth from Ground Level (GL) to bottom of PCC.
   - f2_w, plinth_h = basement/plinth wall width & height.
   - super_h = floor-to-ceiling height, slab_d = RCC slab thickness.
   - parapet_t, parapet_h (0 if none shown), lintel_d, sunshade_w, sand_fill_d.
7. If open verandah with pillars: has_verandah=true, ver_open_len (open sides length along centreline), n_pillars, pillar_w. Otherwise false and 0.
8. Count ALL doors (n_doors), windows (n_windows), ventilators (n_vents) visible in the Plan.

Return ONLY valid JSON with these exact keys:
{
  "outer_cl": <float>, "n_cross": <int>, "cross_len": <float>,
  "outer_t": <float>, "cross_t": <float>, "bldg_L": <float>, "bldg_B": <float>,
  "floor_area": <float>, "n_doors": <int>, "door_w": <float>, "door_h": <float>,
  "n_windows": <int>, "win_w": <float>, "win_h": <float>, "n_vents": <int>,
  "trench_w": <float>, "exc_depth": <float>, "pcc_d": <float>,
  "f1_w": <float>, "f1_d": <float>, "s2_w": <float>, "s2_d": <float>,
  "s3_w": <float>, "s3_d": <float>, "f2_w": <float>, "plinth_h": <float>,
  "super_h": <float>, "slab_d": <float>, "parapet_t": <float>, "parapet_h": <float>,
  "lintel_d": <float>, "sunshade_w": <float>, "sand_fill_d": <float>,
  "has_verandah": <bool>, "ver_open_len": <float>, "n_pillars": <int>, "pillar_w": <float>,
  "notes": "Exact rooms, wall thickness, footing steps, and verandah read from this drawing"
}"""


def _validate_and_fix(data):
    ot = max(0.1, float(data.get("outer_t") or 0.30))
    bL = float(data.get("bldg_L") or 0.0)
    bB = float(data.get("bldg_B") or 0.0)
    if bL > ot and bB > ot:
        calc_cl = round(2.0 * ((bL - ot) + (bB - ot)), 2)
        raw_cl = float(data.get("outer_cl") or 0.0)
        if raw_cl <= 0 or abs(raw_cl - calc_cl) > 0.5:
            data["outer_cl"] = calc_cl

    min_exc = round(
        float(data.get("pcc_d") or 0.0)
        + float(data.get("f1_d") or 0.0)
        + float(data.get("s2_d") or 0.0)
        + float(data.get("s3_d") or 0.0),
        2,
    )
    raw_exc = float(data.get("exc_depth") or 0.0)
    if min_exc > 0 and raw_exc < min_exc:
        data["exc_depth"] = min_exc
    return data


def extract_dimensions(api_key, plan_file, cs_file):
    client = genai.Client(api_key=api_key.strip())
    contents = [PROMPT]
    if plan_file is not None:
        contents.append("Floor Plan diagram:")
        contents.append(Image.open(io.BytesIO(plan_file.getvalue())))
    if cs_file is not None:
        contents.append("Cross-Section (C/S) diagram:")
        contents.append(Image.open(io.BytesIO(cs_file.getvalue())))

    last_err = None
    for attempt in range(3):
        try:
            resp = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=contents,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.0,
                ),
            )
            text = (resp.text or "").strip()
            match = re.search(r"\{.*\}", text, re.S)
            if not match:
                raise ValueError("Could not read JSON from AI response.")
            return _validate_and_fix(json.loads(match.group(0)))
        except Exception as e:
            last_err = e
            if attempt < 2:
                time.sleep(2)
    raise last_err
  
