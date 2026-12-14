// usage: node render.mjs scene.json
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
import http from 'http';
import fs from 'fs';
import path from 'path';

const scene = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const root = '/';
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0]);
  if (p === '/index.html') { res.writeHead(200, {'Content-Type': 'text/html'}); res.end(page()); return; }
  if (p.startsWith('/three/')) p = path.join(path.dirname(new URL(import.meta.url).pathname), 'node_modules/three/', p.slice(7));
  fs.readFile(p, (e, d) => {
    if (e) { res.writeHead(404); res.end(); return; }
    const t = p.endsWith('.js') ? 'text/javascript' : 'application/octet-stream';
    res.writeHead(200, {'Content-Type': t}); res.end(d);
  });
});
function page() { return `<!doctype html><html><head><style>body{margin:0;background:#fff}</style>
<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
</head><body><script type="module">
import * as THREE from 'three';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
window.renderView = async (view) => {
  const W = view.width, H = view.height;
  const renderer = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true});
  renderer.setPixelRatio(view.dpr || 1);
  renderer.setSize(W, H);
  renderer.setClearColor(view.bg || '#ffffff');
  document.body.innerHTML=''; document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, 1.6));
  const d1 = new THREE.DirectionalLight(0xffffff, 1.8); d1.position.set(...(view.light || [-1, -2, 3])); scene.add(d1);
  const d2 = new THREE.DirectionalLight(0xffffff, 0.6); d2.position.set(2, 1, 1); scene.add(d2);
  const loader = new STLLoader();
  for (const p of view.parts) {
    const buf = await (await fetch(p.file)).arrayBuffer();
    const g = loader.parse(buf); g.computeVertexNormals();
    const m = new THREE.MeshStandardMaterial({color: p.color, metalness: p.metal ?? 0.05, roughness: p.rough ?? 0.55, flatShading: false, side: THREE.DoubleSide, transparent: (p.opacity??1) < 1, opacity: p.opacity ?? 1});
    const mesh = new THREE.Mesh(g, m); scene.add(mesh);
  }
  const cam = view.ortho ? new THREE.OrthographicCamera(-view.ortho*W/H, view.ortho*W/H, view.ortho, -view.ortho, 0.1, 5000)
                         : new THREE.PerspectiveCamera(view.fov || 30, W/H, 1, 5000);
  cam.up.set(...(view.up || [0,0,1]));
  cam.position.set(...view.eye); cam.lookAt(new THREE.Vector3(...view.target));
  renderer.render(scene, cam);
  return renderer.domElement.toDataURL('image/png');
};
window.ready = true;
</script></body></html>`; }

server.listen(0, async () => {
  const port = server.address().port;
  const browser = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']});
  const pg = await browser.newPage();
  pg.on('console', m => console.log('page:', m.text()));
  await pg.goto(`http://localhost:${port}/index.html`);
  await pg.waitForFunction('window.ready === true');
  for (const v of scene.views) {
    const url = await pg.evaluate(async (v) => await window.renderView(v), v);
    fs.writeFileSync(v.out, Buffer.from(url.split(',')[1], 'base64'));
    console.log('wrote', v.out);
  }
  await browser.close(); server.close();
});
