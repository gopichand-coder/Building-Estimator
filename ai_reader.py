import io
import json
import re
from PIL import Image
from google import genai
from google.genai import types

PROMPT = """You are a senior Civil Engineer and Quantity Surveyor.
Carefully inspect the uploaded Floor Plan and/or Cross-Section (C/S) diagram.
Read the ACTUAL numbers written on these specific drawings (convert mm, cm, or feet/inches to METERS).
Calculate outer_cl (outer wall centreline perimeter), cross_len (total internal partition wall length),
bldg_L (overall outer length), bldg_B (overall outer breadth), and floor_area (sum of internal room areas)
strictly from the dimensions visible in THIS drawing. Never invent or reuse generic numbers.

Return ONLY valid JSON with these exact keys (all dimensions in meters, counts as integers):
{
  "outer_cl": <float>,
  "cross_len": <float>,
  "outer_t": <float>,
  "cross_t": <float>,
  "bldg_L": <float>,
  "bldg_B": <float>,
  "floor_area": <float>,
  "n_doors": <int>,
  "door_w": <float>,
  "door_h": <float>,
  "n_windows": <int>,
  "win_w": <float>,
  "win_h": <float>,
  "n_vents": <int>,
  "trench_w": <float>,
  "exc_depth": <float>,
  "pcc_d": <float>,
  "f1_w": <float>,
  "f1_d": <float>,
  "f2_w": <float>,
  "f2_d": <float>,
  "plinth_h": <float>,
  "super_h": <float>,
  "slab_d": <float>,
  "parapet_t": <float>,
  "parapet_h": <float>,
  "lintel_d": <float>,
  "sunshade_w": <float>,
  "sand_fill_d": <float>,
  "notes": "List the exact room sizes and C/S depths you read from this image"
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
  
