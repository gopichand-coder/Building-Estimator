import io
import json
import re
import streamlit.components.v1 as components
from PIL import Image


def extract_3d_layout(api_key, plan_bytes, bldg_L=7.4, bldg_B=8.6):
    """Uses Gemini to read the exact rooms, doors, windows, and steps from the uploaded Floor Plan."""
    from google import genai
    from google.genai import types

    img = Image.open(io.BytesIO(plan_bytes)).convert("RGB")
    prompt = """Analyze this architectural floor plan image and return ONLY valid JSON describing the building layout in normalized coordinates from 0.0 to 1.0 (x: left=0 to right=1, y: back/top=0 to front/bottom=1):
{
  "rooms": [
    {"name": "KITCHEN", "x1": 0.0, "y1": 0.0, "x2": 0.37, "y2": 0.5, "w_m": 2.5, "h_m": 4.0}
  ],
  "ext_doors": [
    {"wall": "front", "pos": 0.22, "has_steps": true}
  ],
  "int_doors": [
    {"x1": 0.22, "y1": 0.5, "x2": 0.32, "y2": 0.5}
  ],
  "windows": [
    {"wall": "back", "pos": 0.20},
    {"wall": "left", "pos": 0.25}
  ]
}
Return ONLY the JSON object, no markdown or extra text."""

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


def _default_layout():
    return {
        "rooms": [
            {"name": "KITCHEN", "x1": 0.0, "y1": 0.0, "x2": 0.38, "y2": 0.5},
            {"name": "BED",     "x1": 0.38, "y1": 0.0, "x2": 1.0, "y2": 0.5},
            {"name": "HALL",    "x1": 0.0, "y1": 0.5, "x2": 1.0, "y2": 1.0},
        ],
        "ext_doors": [
            {"wall": "front", "pos": 0.23, "has_steps": True},
            {"wall": "front", "pos": 0.77, "has_steps": True},
        ],
        "int_doors": [
            {"x1": 0.20, "y1": 0.5, "x2": 0.34, "y2": 0.5},
            {"x1": 0.72, "y1": 0.5, "x2": 0.86, "y2": 0.5},
        ],
        "windows": [
            {"wall": "back",  "pos": 0.20},
            {"wall": "back",  "pos": 0.70},
            {"wall": "left",  "pos": 0.25},
            {"wall": "left",  "pos": 0.75},
            {"wall": "right", "pos": 0.25},
            {"wall": "right", "pos": 0.75},
        ],
    }


def render_3d_building(d, layout=None, height=470):
    """Bright, clean interactive Three.js 3D house matching the uploaded Floor Plan layout."""
    cfg = {
        "L": max(4.0, float(d.get("bldg_L") or 7.4)),
        "B": max(4.0, float(d.get("bldg_B") or 8.6)),
        "t": max(0.15, float(d.get("outer_t") or 0.23)),
        "pl_h": max(0.30, float(d.get("plinth_h") or 0.60)),
        "h": max(2.40, float(d.get("super_h") or 3.00)),
        "sd": max(0.10, float(d.get("slab_d") or 0.12)),
        "pt": max(0.10, float(d.get("parapet_t") or 0.15)),
        "ph": max(0.0, float(d.get("parapet_h") or 0.60)),
        "dw": max(0.8, float(d.get("door_w") or 1.0)),
        "dh": max(1.8, float(d.get("door_h") or 2.1)),
        "ww": max(0.8, float(d.get("win_w") or 1.2)),
        "wh": max(0.8, float(d.get("win_h") or 1.2)),
        "layout": layout if (layout and layout.get("rooms")) else _default_layout(),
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
  button {{
    background: #1d5bb8; color: #fff; border: 1px solid rgba(255,255,255,0.2);
    border-radius: 8px; padding: 7px 12px; font-size: 12px; font-weight: 600; cursor: pointer;
  }}
  button.alt {{ background: #f2741f; }}
</style>
</head>
<body>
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

// Bright even architectural lighting (no dark room shadows)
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
const roomColors = ['#e0c9a6', '#c5d8e8', '#d7e3c8', '#e5d4c0', '#d8cbe0'];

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
  sp.scale.set(2.3, 0.58, 1);
  sp.renderOrder = 99;
  house.add(sp);
}}

const toX = (nx) => -L / 2 + nx * L;
const toZ = (ny) => -B / 2 + ny * B;

// Plinth
box(L + 0.16, pl_h, B + 0.16, mPlinth, 0, pl_h / 2, 0);

// Outer walls
const wy = pl_h + h / 2;
box(L, h, t, mWall, 0, wy, B / 2 - t / 2);
box(L, h, t, mWall, 0, wy, -B / 2 + t / 2);
box(t, h, B - 2 * t, mWall, -L / 2 + t / 2, wy, 0);
box(t, h, B - 2 * t, mWall, L / 2 - t / 2, wy, 0);

// Auto-stretch AI room coordinates to fill 0..1 edge-to-edge inside outer walls!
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

// Rooms: bright floors, always-visible labels, interior partitions
normRooms.forEach((r, idx) => {{
  const rw = Math.max(0.5, (r.x2 - r.x1) * (L - 2 * t));
  const rd = Math.max(0.5, (r.y2 - r.y1) * (B - 2 * t));
  const cx = -(L - 2 * t) / 2 + ((r.x1 + r.x2) / 2) * (L - 2 * t);
  const cz = -(B - 2 * t) / 2 + ((r.y1 + r.y2) / 2) * (B - 2 * t);
  box(rw, 0.06, rd, new THREE.MeshStandardMaterial({{ color: roomColors[idx % roomColors.length], roughness: 0.7 }}), cx, pl_h + 0.03, cz);
  labelSprite(r.name || 'ROOM', cx, pl_h + 1.0, cz);
  const ptIn = t * 0.75;
  if (r.x2 < 0.96) box(ptIn, h, rd, mWallIn, toX(r.x2), wy, cz);
  if (r.y2 < 0.96) box(rw, h, ptIn, mWallIn, cx, wy, toZ(r.y2));
}});

// Interior doors
(layout.int_doors || []).forEach((id) => {{
  const nx1 = (id.x1 - minX) / spanX, nx2 = (id.x2 - minX) / spanX;
  const ny1 = (id.y1 - minY) / spanY, ny2 = (id.y2 - minY) / spanY;
  const dx = toX((nx1 + nx2) / 2);
  const dz = toZ((ny1 + ny2) / 2);
  const horiz = Math.abs(id.x2 - id.x1) >= Math.abs(id.y2 - id.y1);
  box(horiz ? dw : t + 0.06, dh, horiz ? t + 0.06 : dw, mDoor, dx, pl_h + dh / 2, dz);
}});

// Exterior doors + steps
(layout.ext_doors || []).forEach((ed) => {{
  const g = new THREE.Group();
  let x = 0, z = 0, rot = 0, sx = 0, sz = 0;
  if (ed.wall === 'front') {{ x = toX(ed.pos); z = B / 2 - t / 2; rot = 0; sx = x; sz = B / 2; }}
  else if (ed.wall === 'back') {{ x = toX(ed.pos); z = -B / 2 + t / 2; rot = Math.PI; sx = x; sz = -B / 2; }}
  else if (ed.wall === 'left') {{ x = -L / 2 + t / 2; z = toZ(ed.pos); rot = -Math.PI / 2; sx = -L / 2; sz = z; }}
  else {{ x = L / 2 - t / 2; z = toZ(ed.pos); rot = Math.PI / 2; sx = L / 2; sz = z; }}
  g.position.set(x, pl_h, z); g.rotation.y = rot;
  const f = new THREE.Mesh(new THREE.BoxGeometry(dw + 0.14, dh + 0.08, t + 0.06), mFrame); f.position.y = dh / 2; g.add(f);
  const p = new THREE.Mesh(new THREE.BoxGeometry(dw, dh, t + 0.09), mDoor); p.position.y = dh / 2; g.add(p);
  house.add(g);
  if (ed.has_steps) {{
    const sg = new THREE.Group();
    sg.position.set(sx, 0, sz); sg.rotation.y = rot;
    box(dw + 0.45, pl_h * 0.55, 0.55, mPlinth, 0, pl_h * 0.275, 0.27, sg);
    box(dw + 0.45, pl_h * 0.28, 0.35, mPlinth, 0, pl_h * 0.14, 0.72, sg);
    house.add(sg);
  }}
}});

// Windows
(layout.windows || []).forEach((w) => {{
  const g = new THREE.Group();
  let x = 0, z = 0, rot = 0;
  if (w.wall === 'front') {{ x = toX(w.pos); z = B / 2 - t / 2; rot = 0; }}
  else if (w.wall === 'back') {{ x = toX(w.pos); z = -B / 2 + t / 2; rot = 0; }}
  else if (w.wall === 'left') {{ x = -L / 2 + t / 2; z = toZ(w.pos); rot = Math.PI / 2; }}
  else {{ x = L / 2 - t / 2; z = toZ(w.pos); rot = Math.PI / 2; }}
  g.position.set(x, pl_h + 0.9 + wh / 2, z); g.rotation.y = rot;
  g.add(new THREE.Mesh(new THREE.BoxGeometry(ww + 0.12, wh + 0.12, t + 0.06), mFrame));
  g.add(new THREE.Mesh(new THREE.BoxGeometry(ww, wh, t + 0.09), mGlass));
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
  camera.position.set(0, dist * 0.95, dist * 0.85);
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
    
