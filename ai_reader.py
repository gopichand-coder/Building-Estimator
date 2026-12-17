import json
import re
from PIL import Image
from google import genai

PROMPT = """You are a senior Civil Engineer and Quantity Surveyor.
Analyze these two architectural drawings: (1) Floor Plan and (2) Cross-Section (C/S).
Extract all building dimensions in METERS (convert mm/cm/feet to meters if needed).
If any dimension is not clearly visible, use a standard Indian residential default.
Return ONLY a valid JSON object (no markdown, no explanation) with these exact keys:
{
  "outer_cl": 31.6,
  "cross_len": 6.0,
  "outer_t": 0.30,
  "cross_t": 0.20,
  "bldg_L": 9.8,
  "bldg_B": 6.6,
  "floor_area": 54.0,
  "n_doors": 2,
  "door_w": 1.0,
  "door_h": 2.0,
  "n_windows": 4,
  "win_w": 1.5,
  "win_h": 1.0,
  "n_vents": 2,
  "trench_w": 0.80,
  "exc_depth": 0.90,
  "pcc_d": 0.10,
  "f1_w": 0.60,
  "f1_d": 0.15,
  "f2_w": 0.45,
  "f2_d": 0.15,
  "plinth_h": 0.60,
  "super_h": 3.00,
  "slab_d": 0.125,
  "parapet_t": 0.20,
  "parapet_h": 0.90,
  "lintel_d": 0.15,
  "sunshade_w": 0.60,
  "sand_fill_d": 0.15,
  "notes": "Brief 1-line summary of rooms and dimensions read"
}"""


def extract_dimensions(api_key, plan_file, cs_file):
    client = genai.Client(api_key=api_key.strip())
    contents = [PROMPT]
    if plan_file is not None:
        contents.append(Image.open(plan_file))
    if cs_file is not None:
        contents.append(Image.open(cs_file))

    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
    )
    text = (resp.text or "").strip()
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise ValueError("Could not read JSON from AI response.")
    return json.loads(match.group(0))
  
