import io
import json
import re
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image


def extract_3d_layout(api_key, plan_bytes, bldg_L=7.4, bldg_B=10.5):
    """Uses Gemini to trace exact walls, open porches/balconies, rooms, doors, and windows."""
    from google import genai
    from google.genai import types

    img = Image.open(io.BytesIO(plan_bytes)).convert("RGB")
    prompt = """Trace this architectural floor plan into EXACT 3D geometry JSON.
Return ONLY valid JSON with this structure:
{
  "total_L": 15.0,
  "total_B": 10.9,
  "walls": [
    {"x1": 0.0, "y1": 0.0, "x2": 0.46, "y2": 0.0, "ext": true},
    {"x1": 0.46, "y1": 0.0, "x2": 0.46, "y2": 0.22, "ext": true},
    {"x1": 0.16, "y1": 0.0, "x2": 0.16, "y2": 0.31, "ext": false}
  ],
  "rooms": [
    {"name": "Walk-in Closet", "x1": 0.0, "y1": 0.0, "x2": 0.16, "y2": 0.31, "outdoor": false},
    {"name": "Front Porch", "x1": 0.46, "y1": 0.0, "x2": 0.65, "y2": 0.22, "outdoor": true},
    {"name": "Balcony", "x1": 0.0, "y1": 0.72, "x2": 0.31, "y2": 1.0, "outdoor": true}
  ],
  "doors": [
    {"x1": 0.48, "y1": 0.22, "x2": 0.54, "y2": 0.22, "ext": true},
    {"x1": 0.08, "y1": 0.31, "x2": 0.14, "y2": 0.31, "ext": false}
  ],
  "windows": [
    {"x1": 0.06, "y1": 0.0, "x2": 0.14, "y2": 0.0}
  ]
}

CRITICAL RULES:
1. DO NOT ROTATE: x=0.0 is LEFT, x=1.0 is RIGHT, y=0.0 is TOP, y=1.0 is BOTTOM.
2. total_L (left-to-right) and total_B (top-to-bottom) MUST be exact outer dimensions in meters (1 ft = 0.3048 m).
3. WALLS ARE CRITICAL — TRACE ONLY REAL SOLID WALLS DRAWN IN THE PLAN:
   - Use "ext": true for thick outer/perimeter walls, "ext": false for thinner interior partition walls.
   - If the building has recessed Front Porch, Balcony, or outdoor Patio/Deck, trace the stepped outer walls AROUND the indoor area — do NOT enclose open porches/balconies/patios with outer walls!
   - Do NOT put walls across open-concept spaces (e.g., open Hallway/Entry/Dining/Sitting/Kitchen) where no wall line is drawn.
   - Keep walls strictly horizontal (y1==y2) or vertical (x1==x2) to match the plan cleanly.
4. ROOMS: List every labeled space (set "outdoor": true for Balcony, Front Porch, Patio, Deck, Terrace, Veranda).
5. DOORS: Trace every door opening (swing arc or "D" mark) with its exact (x1,y1)-(x2,y2) segment lying directly ON its wall. Set "ext": true only for exterior entry/balcony/patio doors.
6. WINDOWS: Trace every window (double lines or "W" mark) with its exact (x1,y1)-(x2,y2) segment lying directly ON its outer wall, never overlapping a door.
7. Return ONLY the raw JSON object, no markdown or commentary."""

    client = genai.Client(api_key=api_key)
    last_err = None
    for model_name in ("gemini-2.5-flash", "gemini-3.5-flash-lite"):
        try:
            resp = client.models.generate_content(
                model=model_name,
                contents=[prompt, img],
                config=types.GenerateContentConfig(temperature=0.0),
            )
            txt = (resp.text or "").strip()
            m = re.search(r"\{.*\}", txt, re.S)
            if m:
                return json.loads(m.group(0))
        except Exception as e:
            last_err = e
            continue
    raise ValueError(f"Could not extract 3D layout: {last_err}")


def render_3d_building(d, layout=None, height=480):
    """Renders an interactive Three.js 3D house from traced wall segments, rooms, doors, and windows."""
    if not layout or (not layout.get("walls") and not layout.get("rooms")):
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
  new THREE.PlaneGeometry(70, 70),
  new THREE.MeshStandardMaterial({{ color: '#1b2d45', roughness: 0.95 }})
);
ground.rotation.x = -Math.PI / 2;
scene.add(ground);
scene.add(new THREE.GridHelper(36, 36, '#2d4a73', '#223859'));

const mPlinth = new THREE.MeshStandardMaterial({{ color: '#6b7683', roughness: 0.85 }});
const mDeck   = new THREE.MeshStandardMaterial({{ color: '#a89a88', roughness: 0.85 }});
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
  cvs.width = 280; cvs.height = 64;
  const ctx = cvs.getContext('2d');
  ctx.fillStyle = 'rgba(11,44,107,0.88)';
  ctx.fillRect(8, 8, 264, 48);
  ctx.strokeStyle = '#ff9f4a';
  ctx.lineWidth = 3;
  ctx.strokeRect(8, 8, 264, 48);
  ctx.fillStyle = '#ffffff';
  ctx.font = 'bold 24px system-ui';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 140, 33);
  const mat = new THREE.SpriteMaterial({{ map: new THREE.CanvasTexture(cvs), depthTest: false }});
  const sp = new THREE.Sprite(mat);
  sp.position.set(x, y, z);
  sp.scale.set(2.1, 0.48, 1);
  sp.renderOrder = 99;
  house.add(sp);
}}

// Compute overall normalized bounding box across all rooms & walls
const rawRooms = layout.rooms || [];
const rawWalls = layout.walls || [];
let minX = 1, maxX = 0, minY = 1, maxY = 0;
rawRooms.forEach((r) => {{
  minX = Math.min(minX, r.x1, r.x2); maxX = Math.max(maxX, r.x1, r.x2);
  minY = Math.min(minY, r.y1, r.y2); maxY = Math.max(maxY, r.y1, r.y2);
}});
rawWalls.forEach((w) => {{
  minX = Math.min(minX, w.x1, w.x2); maxX = Math.max(maxX, w.x1, w.x2);
  minY = Math.min(minY, w.y1, w.y2); maxY = Math.max(maxY, w.y1, w.y2);
}});
if (maxX <= minX) {{ minX = 0; maxX = 1; }}
if (maxY <= minY) {{ minY = 0; maxY = 1; }}
const spanX = Math.max(0.05, maxX - minX);
const spanY = Math.max(0.05, maxY - minY);
const toX = (nx) => -L / 2 + ((nx - minX) / spanX) * L;
const toZ = (ny) => -B / 2 + ((ny - minY) / spanY) * B;

const wy = pl_h + h / 2;
const ptIn = t * 0.65;
const roofGroup = new THREE.Group();
roofGroup.visible = false;
scene.add(roofGroup);

// Draw floors & plinth per room (outdoor porches/balconies get open deck pad, no roof!)
rawRooms.forEach((r, idx) => {{
  const x1 = toX(Math.min(r.x1, r.x2)), x2 = toX(Math.max(r.x1, r.x2));
  const z1 = toZ(Math.min(r.y1, r.y2)), z2 = toZ(Math.max(r.y1, r.y2));
  const rw = Math.max(0.4, x2 - x1), rd = Math.max(0.4, z2 - z1);
  const cx = (x1 + x2) / 2, cz = (z1 + z2) / 2;
  const isOut = !!r.outdoor || /porch|balcony|patio|deck|terrace|veranda/i.test(r.name || '');
  if (isOut) {{
    box(rw, pl_h * 0.72, rd, mDeck, cx, pl_h * 0.36, cz);
    labelSprite(r.name || 'OUTDOOR', cx, pl_h + 0.75, cz);
  }} else {{
    box(rw + 0.08, pl_h, rd + 0.08, mPlinth, cx, pl_h / 2, cz);
    box(rw, 0.06, rd, new THREE.MeshStandardMaterial({{ color: roomColors[idx % roomColors.length], roughness: 0.7 }}), cx, pl_h + 0.03, cz);
    labelSprite(r.name || 'ROOM', cx, pl_h + 1.0, cz);
    box(rw + 0.1, sd, rd + 0.1, mSlab, cx, pl_h + h + sd / 2, cz, roofGroup);
  }}
}});

// Draw ONLY the real walls traced from the plan
const wallSegs = [];
rawWalls.forEach((w) => {{
  const x1 = toX(w.x1), z1 = toZ(w.y1), x2 = toX(w.x2), z2 = toZ(w.y2);
  const len = Math.hypot(x2 - x1, z2 - z1);
  if (len < 0.25) return;
  const ang = Math.atan2(z2 - z1, x2 - x1);
  const thk = w.ext ? t : ptIn;
  const mat = w.ext ? mWall : mWallIn;
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(len + thk * 0.5, h, thk), mat);
  mesh.position.set((x1 + x2) / 2, wy, (z1 + z2) / 2);
  mesh.rotation.y = -ang;
  house.add(mesh);
  wallSegs.push({{ x1, z1, x2, z2, len, ang, thk, ext: !!w.ext }});
}});

// Helper: project a point onto the closest real wall segment
function snapToWall(mx, mz, preferExt=false) {{
  let best = null, bestDist = 1e9, bx = mx, bz = mz;
  wallSegs.forEach((s) => {{
    if (preferExt && !s.ext) return;
    const dx = s.x2 - s.x1, dz = s.z2 - s.z1;
    const l2 = dx * dx + dz * dz;
    if (l2 < 0.01) return;
    const pad = Math.min(0.45 / s.len, 0.35);
    const u = Math.max(pad, Math.min(1 - pad, ((mx - s.x1) * dx + (mz - s.z1) * dz) / l2));
    const px = s.x1 + u * dx, pz = s.z1 + u * dz;
    const dist = Math.hypot(px - mx, pz - mz);
    if (dist < bestDist) {{ bestDist = dist; best = s; bx = px; bz = pz; }}
  }});
  return {{ seg: best, dist: bestDist, x: bx, z: bz }};
}}

// Doors snapped cleanly onto their exact wall segment
const placedOpenings = [];
(layout.doors || []).forEach((dr) => {{
  const mx = toX((dr.x1 + dr.x2) / 2), mz = toZ((dr.y1 + dr.y2) / 2);
  let snap = snapToWall(mx, mz, !!dr.ext);
  if (!snap.seg || snap.dist > 1.5) snap = snapToWall(mx, mz, false);
  if (!snap.seg || snap.dist > 1.8) return;
  if (placedOpenings.some(p => Math.hypot(p.x - snap.x, p.z - snap.z) < dw * 0.85)) return;
  placedOpenings.push({{ x: snap.x, z: snap.z, half: dw * 0.5 }});
  const g = new THREE.Group();
  g.position.set(snap.x, pl_h, snap.z);
  g.rotation.y = -snap.seg.ang;
  const f = new THREE.Mesh(new THREE.BoxGeometry(dw + 0.12, dh + 0.06, snap.seg.thk + 0.05), mFrame);
  f.position.y = dh / 2; g.add(f);
  const p = new THREE.Mesh(new THREE.BoxGeometry(dw, dh, snap.seg.thk + 0.08), mDoor);
  p.position.y = dh / 2; g.add(p);
  house.add(g);
}});

// Windows snapped cleanly onto outer walls (skipping any overlap with doors or windows)
(layout.windows || []).forEach((wn) => {{
  const mx = toX((wn.x1 + wn.x2) / 2), mz = toZ((wn.y1 + wn.y2) / 2);
  let snap = snapToWall(mx, mz, true);
  if (!snap.seg || snap.dist > 1.5) snap = snapToWall(mx, mz, false);
  if (!snap.seg || snap.dist > 1.8) return;
  const wLen = Math.max(0.8, Math.min(ww * 1.4, Math.hypot(toX(wn.x2) - toX(wn.x1), toZ(wn.y2) - toZ(wn.y1)) || ww));
  if (placedOpenings.some(p => Math.hypot(p.x - snap.x, p.z - snap.z) < p.half + wLen * 0.5 + 0.15)) return;
  placedOpenings.push({{ x: snap.x, z: snap.z, half: wLen * 0.5 }});
  const g = new THREE.Group();
  g.position.set(snap.x, pl_h + 0.9 + wh / 2, snap.z);
  g.rotation.y = -snap.seg.ang;
  g.add(new THREE.Mesh(new THREE.BoxGeometry(wLen + 0.1, wh + 0.1, snap.seg.thk + 0.05), mFrame));
  g.add(new THREE.Mesh(new THREE.BoxGeometry(wLen, wh, snap.seg.thk + 0.08), mGlass));
  house.add(g);
}});

function resetCam() {{
  const dist = Math.max(L, B) * 1.35 + 3;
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
    
