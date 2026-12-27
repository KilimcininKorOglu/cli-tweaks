import * as THREE from 'three';
import { createStage, flags } from '/stage.js';

// A small lantern on a plain floor. Replace everything in this file with your own scene.

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true;
document.body.append(renderer.domElement);

const horizon = new THREE.Color(0x27303f);
const scene = new THREE.Scene();
scene.background = horizon;
scene.fog = new THREE.FogExp2(horizon, 0.05);

const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 80);
camera.setFocalLength(45);

const key = new THREE.DirectionalLight(0xffd9b0, 2.8);
key.position.set(-3, 5, 2.5);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.normalBias = 0.02;
key.shadow.intensity = 0.8;
Object.assign(key.shadow.camera, { left: -1.4, right: 1.4, top: 1.4, bottom: -1.4, near: 1, far: 12 });
scene.add(key, new THREE.HemisphereLight(0x8ea4c9, 0x2b241d, 0.9));

const floor = new THREE.Mesh(
  new THREE.CircleGeometry(40, 64).rotateX(-Math.PI / 2),
  new THREE.MeshStandardMaterial({ color: 0x3a3d44, roughness: 0.9 }),
);
floor.receiveShadow = true;
scene.add(floor);

function buildLantern() {
  const metal = new THREE.MeshStandardMaterial({ color: 0x3f4a4a, roughness: 0.42, metalness: 0.7 });
  const profile = [[0, 0], [0.34, 0], [0.36, 0.05], [0.3, 0.1], [0.3, 0.14], [0, 0.14]];
  const base = new THREE.Mesh(new THREE.LatheGeometry(profile.map(([x, y]) => new THREE.Vector2(x, y)), 48), metal);
  const roof = new THREE.Mesh(new THREE.LatheGeometry([[0.36, 0.72], [0.33, 0.77], [0.12, 0.92], [0, 0.94]].map(([x, y]) => new THREE.Vector2(x, y)), 48), metal);
  roof.material.side = THREE.DoubleSide;
  const candle = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.075, 0.2, 32), new THREE.MeshStandardMaterial({ color: 0xe9dcc0, roughness: 0.7 }));
  candle.position.y = 0.24;
  const drop = [[0, 0], [0.028, 0.02], [0.036, 0.05], [0.026, 0.09], [0.01, 0.13], [0, 0.16]];
  const flame = new THREE.Mesh(new THREE.LatheGeometry(drop.map(([x, y]) => new THREE.Vector2(x, y)), 24), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 1.5, 0.5) }));
  flame.position.y = 0.35;
  const light = new THREE.PointLight(0xff9a45, 1.6);
  light.position.y = 0.45;
  const lantern = new THREE.Group().add(base, roof, candle, flame, light);
  for (let i = 0; i < 6; i++) {
    const angle = (i / 6) * Math.PI * 2;
    const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.62, 12), metal);
    bar.position.set(Math.cos(angle) * 0.29, 0.43, Math.sin(angle) * 0.29);
    lantern.add(bar);
  }
  lantern.traverse((part) => { part.castShadow = part !== flame; });
  return { lantern, flame, light };
}

const { lantern, flame, light } = buildLantern();
scene.add(lantern);

/** Everything follows from T, so the same T always gives the same frame. */
function update(T) {
  const flicker = 1 + Math.sin(T * 7.1) * 0.05 + Math.sin(T * 12.7) * 0.03;
  flame.scale.set(1, flicker, 1);
  light.intensity = 1.6 * flicker;
  const angle = 0.7 + (flags.auto ? T * 0.15 : Math.sin(T * 0.2) * 0.1);
  camera.position.set(Math.sin(angle) * 3.2, 1 + Math.sin(T * 0.5) * 0.02, Math.cos(angle) * 3.2);
  camera.lookAt(-Math.cos(angle) * 0.4, 0.5, Math.sin(angle) * 0.4);
}

await createStage({ renderer, scene, camera, update, hero: lantern, closeUp: flame });
