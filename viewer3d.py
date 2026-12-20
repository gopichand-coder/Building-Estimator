import io
import json
import re
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image


def extract_3d_layout(api_key, plan_bytes, bldg_L=7.4, bldg_B=10.5):
    """Uses Gemini to read exact room layout, true orientation, rectangular size, doors, and windows."""
    from google import genai
    from google.genai import types

    img = Image.open(io.BytesIO(plan_bytes)).convert("RGB")
    prompt = """Analyze this floor plan image and return ONLY valid JSON matching the EXACT orientation and proportions of the drawing:
{
  "total_L": 7.2,
  "total_B": 10.3,
  "rooms": [
    {"name": "Kitchen", "x1": 0.0, "y1": 0.0, "x2": 0.54, "y2": 0.51}
  ],
  "ext_doors": [
    {"wall": "front", "pos": 0.38, "has_steps": true}
  ],
  "int_doors": [
    {"x1": 0.54, "y1": 0.28, "x2": 0.54, "y2": 0.38}
  ],
  "windows": [
    {"wall": "back", "pos": 0.27},
    {"wall": "left", "pos": 0.25},
    {"wall": "right", "pos": 0.16}
  ]
}
CRITICAL RULES:
1. DO NOT ROTATE THE PLAN:
   - x=0.0 is the LEFT edge of the drawing, x=1.0 is the RIGHT edge.
   - y=0.0 is the TOP (back) edge of the drawing, y=1.0 is the BOTTOM (front) edge.
   - If rooms are stacked vertically in a LEFT column and a RIGHT column, keep them in LEFT and RIGHT columns (do NOT turn them into horizontal rows!).
2. Exact OUTER building dimensions in meters:
   - total_L = sum of room widths LEFT-TO-RIGHT + wall thicknesses (e.g. 0.23m outer, 0.15m inner).
   - total_B = sum of room depths TOP-TO-BOTTOM + wall thicknesses (e.g. 0.23m outer, 0.15m inner).
   - Check the tallest column to compute total_B accurately. Keep the exact portrait/landscape ratio!
3. Every room's (x1, y1, x2, y2) must reflect its real position and relative size on the drawing (0.0 to 1.0).
4. Doors (markings labeled D):
   - ext_doors: ONLY outer wall doors (wall = "front" | "back" | "left" | "right", pos = 0.0..1.0 along that wall).
   - int_doors: ONLY interior partition wall doors between two rooms. Place each door ONCE on the exact shared wall line (same x for vertical wall, same y for horizontal wall). No duplicates!
5. Windows (markings labeled W, W1, V):
   - Place each window on its correct outer wall ("front" | "back" | "left" | "right") and exact pos (0.0..1.0).
6. Return ONLY the JSON object, no markdown or extra text."""

    client = genai.Client(api_key=api_key)
    resp = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[prompt, img],
        config=types.GenerateContentConfig(temperature=0.0),
    )
    txt = (resp.text or "").strip()
    m = re.search(r"\{.*\}", txt, re.S)
    if not m:
        raise ValueError("Could not parse 3D layout JSON.")
    return json.loads(m.group(0))


def render_3d_building(d, layout=None, height=470):
    """Renders an interactive Three.js 3D house ONLY from the AI-extracted layout (no fake default house)."""
    if not layout or not layout.get("rooms"):
        st.info("Tap **✨ Generate 3D from Uploaded Plan (AI)** above to build the 3D model for your uploaded plan.")
        return

    L_val = float(layout.get("total_L") or d.get("bldg_L") or 7.2)
    B_val = float(layout.get("total_B") or d.get("bldg_B") or 10.3)

    cfg = {
        "L": max(3.5, L_val),
        "B": max(3.5, B_val),
        "t": max(0.15, float(d.get("outer_t") or 0.23)),
        "pl_h": max(0.30, float(d.get("plinth_h") or 0.60)),
        "h": max(2.40, float(d.get("super_h") or 3.00)),
        "sd": max(0.10, float(d.get("slab_d") or 0.12)),
        "pt": max(0.10, float(d.get("parapet_t") or 0.15)),
        "ph": max(0.0, float(d.get("parapet_h") or 0.60)),
        "dw": max(0.8, min(1.05, float(d.get("door_w") or 1.0))),
        "dh": max(1.8, float(d.get("door_h") or 2.1)),
        "ww": max(0.8, float(d.get("win_w") or 1.2)),
        "wh": max(0.8, float(d.get("win_h") or 1.2)),
        "layout": layout,
    }

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
<style>
  html, body {{ margin: 0; padding: 0; overflow: hidden; background: #0d1b2a; font-family: system-ui, sans-serif; }}
  #c {{ width: 100vw; height: {height - 52}px; display: block; touch-action: none; }}
  #bar {{
    height: 52px; display: flex; align-items: center; justify-content: center; gap: 8px;
    background: #10203a; border-top: 1px solid #2b4c7e; padding: 0 8px; box-sizing: border-box;
  }}
  #dims {{
    position: absolute; top: 8px; left: 8px;
    background: rgba(11,44,107,0.88); color: #fff; border: 1px solid #ff9f4a;
    border-radius: 6px; padding: 4px 8px; font-size: 11px; font-weight: 600;
  }}
  button {{
    background: #1d5bb8; color: #fff; border: 1px solid rgba(255,255,255,0.2);
    border-radius: 8px; padding: 7px 12px; font-size: 12px; font-weight: 600; cursor: pointer;
  }}
  button.alt {{ background: #f2741f; }}
</style>
</head>
<body>
<div id="dims">{cfg['L']:.1f} m × {cfg['B']:.1f} m</div>
<div id="c"></div>
<div id="bar">
  <button id="btnRoof" class="alt">Show Roof</button>
  <button id="btnSpin">Auto Spin</button>
  <button id="btnReset">Reset View</button>
</div>
<script type="importmap">
{{"imports": {{
  "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
  "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
}}}}
</script>
<script type="module">
import * as THREE from 'three';
import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';

const cfg = {json.dumps(cfg)};
const {{ L, B, t, pl_h, h, sd, pt, ph, dw, dh, ww, wh, layout }} = cfg;
const container = document.getElementById('c');
const scene = new THREE.Scene();
scene.background = new THREE.Color('#132540');

const camera = new THREE.PerspectiveCamera(42, container.clientWidth / container.clientHeight, 0.1, 200);
const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setSize(container.clientWidth, container.clientHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.autoRotate = false;
controls.maxPolarAngle = Math.PI / 2 - 0.04;

scene.add(new THREE.HemisphereLight(0xffffff, 0x3b4f6b, 1.25));
const sun = new THREE.DirectionalLight(0xfff5e6, 0.9);
sun.position.set(12, 22, 16);
scene.add(sun);

const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(60, 60),
  new THREE.MeshStandardMaterial({{ color: '#1b2d45', roughness: 0.95 }})
);
ground.rotation.x = -Math.PI / 2;
scene.add(ground);
scene.add(new THREE.GridHelper(32, 32, '#2d4a73', '#223859'));

const mPlinth = new THREE.MeshStandardMaterial({{ color: '#6b7683', roughness: 0.85 }});
const mWall   = new THREE.MeshStandardMaterial({{ color: '#f5f0e6', roughness: 0.7 }});
const mWallIn = new THREE.MeshStandardMaterial({{ color: '#e5dfd3', roughness: 0.75 }});
const mSlab   = new THREE.MeshStandardMaterial({{ color: '#9aa5b1', roughness: 0.75 }});
const mGlass  = new THREE.MeshStandardMaterial({{ color: '#58b4ff', metalness: 0.3, roughness: 0.15, transparent: true, opacity: 0.85 }});
const mFrame  = new THREE.MeshStandardMaterial({{ color: '#2b3645', roughness: 0.5 }});
const mDoor   = new THREE.MeshStandardMaterial({{ color: '#8a5229', roughness: 0.6 }});
const roomColors = ['#e0c9a6', '#c5d8e8', '#d7e3c8', '#e5d4c0', '#d8cbe0', '#cde0da'];

const house = new THREE.Group();
scene.add(house);

function box(w, ht, d, mat, x, y, z, target=house) {{
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, ht, d), mat);
  mesh.position.set(x, y, z);
  target.add(mesh);
  return mesh;
}}

function labelSprite(text, x, y, z) {{
  const cvs = document.createElement('canvas');
  cvs.width = 256; cvs.height = 64;
  const ctx = cvs.getContext('2d');
  ctx.fillStyle = 'rgba(11,44,107,0.88)';
  ctx.fillRect(10, 8, 236, 48);
  ctx.strokeStyle = '#ff9f4a';
  ctx.lineWidth = 3;
  ctx.strokeRect(10, 8, 236, 48);
  ctx.fillStyle = '#ffffff';
  ctx.font = 'bold 26px system-ui';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 128, 33);
  const mat = new THREE.SpriteMaterial({{ map: new THREE.CanvasTexture(cvs), depthTest: false }});
  const sp = new THREE.Sprite(mat);
  sp.position.set(x, y, z);
  sp.scale.set(2.0, 0.5, 1);
  sp.renderOrder = 99;
  house.add(sp);
}}

const toX = (nx) => -L / 2 + nx * L;
const toZ = (ny) => -B / 2 + ny * B;

// Plinth (true rectangular L x B)
box(L + 0.16, pl_h, B + 0.16, mPlinth, 0, pl_h / 2, 0);

// Outer walls
const wy = pl_h + h / 2;
box(L, h, t, mWall, 0, wy, B / 2 - t / 2);
box(L, h, t, mWall, 0, wy, -B / 2 + t / 2);
box(t, h, B - 2 * t, mWall, -L / 2 + t / 2, wy, 0);
box(t, h, B - 2 * t, mWall, L / 2 - t / 2, wy, 0);

// Normalize room bounds to fill 0..1 cleanly without rotating
const rawRooms = layout.rooms || [];
let minX = 1, maxX = 0, minY = 1, maxY = 0;
rawRooms.forEach((r) => {{
  minX = Math.min(minX, r.x1); maxX = Math.max(maxX, r.x2);
  minY = Math.min(minY, r.y1); maxY = Math.max(maxY, r.y2);
}});
const spanX = Math.max(0.05, maxX - minX);
const spanY = Math.max(0.05, maxY - minY);
const normRooms = rawRooms.map((r) => ({{
  ...r,
  x1: (r.x1 - minX) / spanX, x2: (r.x2 - minX) / spanX,
  y1: (r.y1 - minY) / spanY, y2: (r.y2 - minY) / spanY,
}}));

// Store EXACT interior wall segments so doors never float in open floor
const wallSegs = [];
const ptIn = t * 0.72;

normRooms.forEach((r, idx) => {{
  const rw = Math.max(0.4, (r.x2 - r.x1) * (L - 2 * t));
  const rd = Math.max(0.4, (r.y2 - r.y1) * (B - 2 * t));
  const cx = -(L - 2 * t) / 2 + ((r.x1 + r.x2) / 2) * (L - 2 * t);
  const cz = -(B - 2 * t) / 2 + ((r.y1 + r.y2) / 2) * (B - 2 * t);
  box(rw, 0.06, rd, new THREE.MeshStandardMaterial({{ color: roomColors[idx % roomColors.length], roughness: 0.7 }}), cx, pl_h + 0.03, cz);
  labelSprite(r.name || 'ROOM', cx, pl_h + 1.0, cz);
  if (r.x2 < 0.95) {{
    const wx = toX(r.x2);
    const z1 = -(B - 2 * t) / 2 + r.y1 * (B - 2 * t);
    const z2 = -(B - 2 * t) / 2 + r.y2 * (B - 2 * t);
    box(ptIn, h, rd, mWallIn, wx, wy, cz);
    wallSegs.push({{ type: 'v', pos: wx, a: Math.min(z1, z2), b: Math.max(z1, z2) }});
  }}
  if (r.y2 < 0.95) {{
    const wz = toZ(r.y2);
    const x1 = -(L - 2 * t) / 2 + r.x1 * (L - 2 * t);
    const x2 = -(L - 2 * t) / 2 + r.x2 * (L - 2 * t);
    box(rw, h, ptIn, mWallIn, cx, wy, wz);
    wallSegs.push({{ type: 'h', pos: wz, a: Math.min(x1, x2), b: Math.max(x1, x2) }});
  }}
}});

// Interior doors: snap strictly onto the CLOSEST ACTUAL wall segment (mathematically impossible to float!)
const placedDoors = [];
(layout.int_doors || []).forEach((id) => {{
  if (!wallSegs.length) return;
  const mx = toX(((id.x1 + id.x2) / 2 - minX) / spanX);
  const mz = toZ(((id.y1 + id.y2) / 2 - minY) / spanY);
  let best = null, bestDist = 1e9, bx = mx, bz = mz;
  wallSegs.forEach((s) => {{
    let cx = mx, cz = mz;
    const pad = Math.min(dw * 0.5 + 0.12, (s.b - s.a) * 0.45);
    if (s.type === 'v') {{
      cx = s.pos;
      cz = Math.max(s.a + pad, Math.min(s.b - pad, mz));
    }} else {{
      cz = s.pos;
      cx = Math.max(s.a + pad, Math.min(s.b - pad, mx));
    }}
    const dist = Math.hypot(cx - mx, cz - mz);
    if (dist < bestDist) {{ bestDist = dist; best = s; bx = cx; bz = cz; }}
  }});
  if (!best || bestDist > 1.8) return;
  if (placedDoors.some(p => Math.hypot(p.x - bx, p.z - bz) < dw * 0.95)) return;
  placedDoors.push({{ x: bx, z: bz }});
  if (best.type === 'h') box(dw, dh, ptIn + 0.08, mDoor, bx, pl_h + dh / 2, bz);
  else box(ptIn + 0.08, dh, dw, mDoor, bx, pl_h + dh / 2, bz);
}});

// Exterior doors + steps (flush on outer walls)
(layout.ext_doors || []).forEach((ed) => {{
  const pos = Math.max(0.12, Math.min(0.88, ed.pos));
  const g = new THREE.Group();
  let x = 0, z = 0, rot = 0, sx = 0, sz = 0;
  if (ed.wall === 'front') {{ x = toX(pos); z = B / 2 - t / 2; rot = 0; sx = x; sz = B / 2; }}
  else if (ed.wall === 'back') {{ x = toX(pos); z = -B / 2 + t / 2; rot = Math.PI; sx = x; sz = -B / 2; }}
  else if (ed.wall === 'left') {{ x = -L / 2 + t / 2; z = toZ(pos); rot = -Math.PI / 2; sx = -L / 2; sz = z; }}
  else {{ x = L / 2 - t / 2; z = toZ(pos); rot = Math.PI / 2; sx = L / 2; sz = z; }}
  g.position.set(x, pl_h, z); g.rotation.y = rot;
  const f = new THREE.Mesh(new THREE.BoxGeometry(dw + 0.14, dh + 0.08, t + 0.05), mFrame); f.position.y = dh / 2; g.add(f);
  const p = new THREE.Mesh(new THREE.BoxGeometry(dw, dh, t + 0.08), mDoor); p.position.y = dh / 2; g.add(p);
  house.add(g);
  if (ed.has_steps) {{
    const sg = new THREE.Group();
    sg.position.set(sx, 0, sz); sg.rotation.y = rot;
    box(dw + 0.45, pl_h * 0.55, 0.55, mPlinth, 0, pl_h * 0.275, 0.27, sg);
    box(dw + 0.45, pl_h * 0.28, 0.35, mPlinth, 0, pl_h * 0.14, 0.72, sg);
    house.add(sg);
  }}
}});

// Windows (flush on outer walls)
(layout.windows || []).forEach((w) => {{
  const pos = Math.max(0.12, Math.min(0.88, w.pos));
  const g = new THREE.Group();
  let x = 0, z = 0, rot = 0;
  if (w.wall === 'front') {{ x = toX(pos); z = B / 2 - t / 2; rot = 0; }}
  else if (w.wall === 'back') {{ x = toX(pos); z = -B / 2 + t / 2; rot = 0; }}
  else if (w.wall === 'left') {{ x = -L / 2 + t / 2; z = toZ(pos); rot = Math.PI / 2; }}
  else {{ x = L / 2 - t / 2; z = toZ(pos); rot = Math.PI / 2; }}
  g.position.set(x, pl_h + 0.9 + wh / 2, z); g.rotation.y = rot;
  g.add(new THREE.Mesh(new THREE.BoxGeometry(ww + 0.12, wh + 0.12, t + 0.05), mFrame));
  g.add(new THREE.Mesh(new THREE.BoxGeometry(ww, wh, t + 0.08), mGlass));
  house.add(g);
}});

// Roof cutaway
const roofGroup = new THREE.Group();
const ry = pl_h + h + sd / 2;
box(L + 0.12, sd, B + 0.12, mSlab, 0, ry, 0, roofGroup);
if (ph > 0.05) {{
  const py = pl_h + h + sd + ph / 2;
  box(L, ph, pt, mWall, 0, py, B / 2 - pt / 2, roofGroup);
  box(L, ph, pt, mWall, 0, py, -B / 2 + pt / 2, roofGroup);
  box(pt, ph, B - 2 * pt, mWall, -L / 2 + pt / 2, py, 0, roofGroup);
  box(pt, ph, B - 2 * pt, mWall, L / 2 - pt / 2, py, 0, roofGroup);
}}
roofGroup.visible = false;
scene.add(roofGroup);

function resetCam() {{
  const dist = Math.max(L, B) * 1.45 + 3;
  camera.position.set(0, dist * 0.98, dist * 0.82);
  controls.target.set(0, (pl_h + h) * 0.35, 0);
  controls.update();
}}
resetCam();

document.getElementById('btnRoof').onclick = (e) => {{
  roofGroup.visible = !roofGroup.visible;
  e.target.textContent = roofGroup.visible ? 'Hide Roof' : 'Show Roof';
}};
document.getElementById('btnSpin').onclick = (e) => {{
  controls.autoRotate = !controls.autoRotate;
  e.target.textContent = controls.autoRotate ? 'Pause Spin' : 'Auto Spin';
}};
document.getElementById('btnReset').onclick = resetCam;

window.addEventListener('resize', () => {{
  camera.aspect = container.clientWidth / container.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(container.clientWidth, container.clientHeight);
}});

(function animate() {{
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}})();
</script>
</body>
</html>"""
    components.html(html, height=height)
    
