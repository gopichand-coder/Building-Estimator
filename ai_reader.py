import io
import json
import re
import time
from PIL import Image
from google import genai
from google.genai import types

PROMPT = """You are a senior Civil Engineer and Quantity Surveyor (Indian IS 1200 Centre Line Method).
Inspect the uploaded Floor Plan and/or Cross-Section (C/S) diagram carefully.
Read the ACTUAL dimensions printed on these drawings and convert mm/cm/ft to METERS:
- List every room (e.g., Kitchen 2.5x4.0, Bed 4.0x4.0, Hall 6.8x4.0) and sum their areas for floor_area.
- Compute overall outer length (bldg_L), outer breadth (bldg_B), and outer_cl = 2*((bldg_L - outer_t) + (bldg_B - outer_t)).
- Count n_cross (number of internal cross/partition walls) and sum their clear spans for cross_len.
- From the Cross-Section (C/S), read trench_w (PCC width), pcc_d (PCC depth), f1_w & f1_d (RR/1st footing below GL),
  exc_depth (pcc_d + f1_d below GL), f2_w & plinth_h (basement/plinth wall above GL), super_h (ceiling height),
  slab_d (RCC slab thickness), parapet_t & parapet_h (0 if no parapet shown).
- Count total doors (n_doors), windows (n_windows), ventilators (n_vents).

Return ONLY valid JSON with these exact keys:
{
  "outer_cl": <float>, "n_cross": <int>, "cross_len": <float>,
  "outer_t": <float>, "cross_t": <float>, "bldg_L": <float>, "bldg_B": <float>,
  "floor_area": <float>, "n_doors": <int>, "door_w": <float>, "door_h": <float>,
  "n_windows": <int>, "win_w": <float>, "win_h": <float>, "n_vents": <int>,
  "trench_w": <float>, "exc_depth": <float>, "pcc_d": <float>,
  "f1_w": <float>, "f1_d": <float>, "f2_w": <float>, "plinth_h": <float>,
  "super_h": <float>, "slab_d": <float>, "parapet_t": <float>, "parapet_h": <float>,
  "lintel_d": <float>, "sunshade_w": <float>, "sand_fill_d": <float>,
  "notes": "Exact rooms, wall thickness, and C/S footing sizes read from this drawing"
}"""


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
                    temperature=0.1,
                ),
            )
            text = (resp.text or "").strip()
            match = re.search(r"\{.*\}", text, re.S)
            if not match:
                raise ValueError("Could not read JSON from AI response.")
            return json.loads(match.group(0))
        except Exception as e:
            last_err = e
            if attempt < 2:
                time.sleep(2)
    raise last_err
  
