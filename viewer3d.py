import json
import streamlit.components.v1 as components


def render_3d_building(d, height=460):
    """Renders an interactive Three.js 3D architectural view inside Streamlit.
    No Node.js / React / extra pip packages needed."""
    cfg = {
        "L": max(4.0, float(d.get("bldg_L") or 0.0)),
        "B": max(4.0, float(d.get("bldg_B") or 0.0)),
        "t": max(0.15, float(d.get("outer_t") or 0.23)),
        "pl_h": max(0.30, float(d.get("plinth_h") or 0.60)),
        "h": max(2.40, float(d.get("super_h") or 3.00)),
        "sd": max(0.10, float(d.get("slab_d") or 0.12)),
        "pt": max(0.10, float(d.get("parapet_t") or 0.15)),
        "ph": max(0.0, float(d.get("parapet_h") or 0.60)),
        "nd": int(d.get("n_doors") or 1),
        "dw": max(0.8, float(d.get("door_w") or 1.0)),
        "dh": max(1.8, float(d.get("door_h") or 2.1)),
        "nw": int(d.get("n_windows") or 2),
        "ww": max(0.8, float(d.get("win_w") or 1.2)),
        "wh": max(0.8, float(d.get("win_h") or 1.2)),
        "has_data": bool(float(d.get("bldg_L") or 0) > 0 or float(d.get("tot_cl") or 0) > 0 or float(d.get("floor_area") or 0) > 0),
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
  <button id="btnRoof" class="alt">Hide Roof</button>
  <button id="btnSpin">Pause Spin</button>
  <button id="btnReset">Reset View</button>
</div>

<script type="importmap">
{{
  "imports": {{
    "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
  }}
}}
</script>
<script type="module">
import * as THREE from 'three';
import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';

const cfg = {json.dumps(cfg)};
const container = document.getElementById('c');
const scene = new THREE.Scene();
scene.background = new THREE.Color('#0f1f38');

const camera = new THREE.PerspectiveCamera(42, container.clientWidth / container.clientHeight, 0.1, 200);
const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setSize(container.clientWidth, container.clientHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.autoRotate = true;
controls.autoRotateSpeed = 1.2;
controls.maxPolarAngle = Math.PI / 2 - 0.04;

// Lighting
scene.add(new THREE.AmbientLight(0xdce8ff, 0.75));
const sun = new THREE.DirectionalLight(0xfff4e0, 1.35);
sun.position.set(14, 20, 12);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
scene.add(sun);
const rim = new THREE.DirectionalLight(0x6da8ff, 0.45);
rim.position.set(-12, 8, -10);
scene.add(rim);

// Ground + grid
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(60, 60),
  new THREE.MeshStandardMaterial({{ color: '#1b2d45', roughness: 0.95 }})
);
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);
const grid = new THREE.GridHelper(32, 32, '#2d4a73', '#1d3252');
grid.position.y = 0.01;
scene.add(grid);

// Materials
const mPlinth = new THREE.MeshStandardMaterial({{ color: '#5c6773', roughness: 0.9 }});
const mWall   = new THREE.MeshStandardMaterial({{ color: '#efe9dd', roughness: 0.75 }});
const mWallIn = new THREE.MeshStandardMaterial({{ color: '#d8d2c5', roughness: 0.8 }});
const mFloor  = new THREE.MeshStandardMaterial({{ color: '#c2a88d', roughness: 0.65 }});
const mSlab   = new THREE.MeshStandardMaterial({{ color: '#9aa5b1', roughness: 0.8 }});
const mPara   = new THREE.MeshStandardMaterial({{ color: '#e5ddd0', roughness: 0.75 }});
const mGlass  = new THREE.MeshStandardMaterial({{ color: '#5eb5ff', metalness: 0.4, roughness: 0.15, transparent: true, opacity: 0.75 }});
const mFrame  = new THREE.MeshStandardMaterial({{ color: '#2b3645', roughness: 0.5 }});
const mDoor   = new THREE.MeshStandardMaterial({{ color: '#7a4b2a', roughness: 0.65 }});

const {{ L, B, t, pl_h, h, sd, pt, ph, dw, dh, ww, wh }} = cfg;
const house = new THREE.Group();
scene.add(house);

function box(w, ht, d, mat, x, y, z, target=house) {{
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, ht, d), mat);
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  target.add(mesh);
  return mesh;
}}

// Plinth / basement
box(L + 0.16, pl_h, B + 0.16, mPlinth, 0, pl_h / 2, 0);
// Interior floor slab
box(L - 2 * t, 0.04, B - 2 * t, mFloor, 0, pl_h + 0.02, 0);

// Outer walls (4 sides)
const wy = pl_h + h / 2;
box(L, h, t, mWall, 0, wy, B / 2 - t / 2);       // front
box(L, h, t, mWall, 0, wy, -B / 2 + t / 2);      // back
box(t, h, B - 2 * t, mWall, -L / 2 + t / 2, wy, 0); // left
box(t, h, B - 2 * t, mWall, L / 2 - t / 2, wy, 0);  // right

// Simple interior partition walls (gives 3D floor-plan room look!)
box(t * 0.75, h, B - 2 * t, mWallIn, -L * 0.08, wy, 0);
box(L * 0.58 - t, h, t * 0.75, mWallIn, L * 0.21, wy, -B * 0.08);

// Door on front wall
function addDoor(x, z, rotY=0) {{
  const g = new THREE.Group();
  g.position.set(x, pl_h, z);
  g.rotation.y = rotY;
  const f = new THREE.Mesh(new THREE.BoxGeometry(dw + 0.12, dh + 0.08, t + 0.05), mFrame);
  f.position.y = dh / 2;
  g.add(f);
  const p = new THREE.Mesh(new THREE.BoxGeometry(dw, dh, t + 0.08), mDoor);
  p.position.y = dh / 2;
  g.add(p);
  house.add(g);
}}
addDoor(-L * 0.22, B / 2 - t / 2, 0);

// Entry steps
box(dw + 0.5, pl_h * 0.5, 0.55, mPlinth, -L * 0.22, pl_h * 0.25, B / 2 + 0.27);
box(dw + 0.5, pl_h * 0.25, 0.35, mPlinth, -L * 0.22, pl_h * 0.125, B / 2 + 0.72);

// Windows on walls
function addWindow(x, z, rotY=0) {{
  const g = new THREE.Group();
  g.position.set(x, pl_h + 0.9 + wh / 2, z);
  g.rotation.y = rotY;
  g.add(new THREE.Mesh(new THREE.BoxGeometry(ww + 0.12, wh + 0.12, t + 0.05), mFrame));
  g.add(new THREE.Mesh(new THREE.BoxGeometry(ww, wh, t + 0.08), mGlass));
  house.add(g);
}}
addWindow(L * 0.22, B / 2 - t / 2, 0);
addWindow(-L * 0.22, -B / 2 + t / 2, 0);
addWindow(L * 0.22, -B / 2 + t / 2, 0);
addWindow(-L / 2 + t / 2, 0, Math.PI / 2);
addWindow(L / 2 - t / 2, 0, Math.PI / 2);

// Roof group (toggleable for cutaway view!)
const roofGroup = new THREE.Group();
const ry = pl_h + h + sd / 2;
box(L + 0.12, sd, B + 0.12, mSlab, 0, ry, 0, roofGroup);
if (ph > 0.05) {{
  const py = pl_h + h + sd + ph / 2;
  box(L, ph, pt, mPara, 0, py, B / 2 - pt / 2, roofGroup);
  box(L, ph, pt, mPara, 0, py, -B / 2 + pt / 2, roofGroup);
  box(pt, ph, B - 2 * pt, mPara, -L / 2 + pt / 2, py, 0, roofGroup);
  box(pt, ph, B - 2 * pt, mPara, L / 2 - pt / 2, py, 0, roofGroup);
}}
scene.add(roofGroup);

function resetCam() {{
  const dist = Math.max(L, B) * 1.45 + 3;
  camera.position.set(dist * 0.9, dist * 0.72, dist * 0.95);
  controls.target.set(0, (pl_h + h) * 0.45, 0);
  controls.update();
}}
resetCam();

// Buttons
let roofVisible = true;
document.getElementById('btnRoof').onclick = (e) => {{
  roofVisible = !roofVisible;
  roofGroup.visible = roofVisible;
  e.target.textContent = roofVisible ? 'Hide Roof' : 'Show Roof';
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
