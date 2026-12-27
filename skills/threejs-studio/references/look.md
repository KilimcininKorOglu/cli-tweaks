# Look: camera, light, material, air, water, post

A frame looks like film because of its light, its air and restrained post effects. More polygons do not help. The numbers here are starting points: tune each one in the frame, for every scene.

The API names were read in the source of three r188, and the code ran in headless Chrome. Search `node_modules/three` before you use an API that this file does not name.

## Contents

1. Hero frame and camera
2. Light
3. Materials and textures
4. Sky, haze and reflections
5. Water
6. Post chain
7. WebGPU
8. Speed
9. Reading the numbers
10. Symptoms and causes

## 1. Hero frame and camera

Build one frame before any camera move: one camera, frozen time. Work in this order: sky and key light, hero, haze, post. The frame must also hold with `?raw=1`. Color grading does not repair missing light.

- Set the lens with `camera.setFocalLength(mm)`: 24 to 28 for wide, 35 to 40 for normal, 50 to 85 for close.
- Put the horizon on a third line and the hero on a crossing of thirds. A centered hero at eye level with the default field of view reads as a tech demo.
- Keep every shot moving a little. A fully still camera looks like a stopped program.
- Keep the camera out of the ground, the water and the objects along its whole path.
- Move at constant speed inside a shot, and compute the position from `T` alone.

```js
const at = (x, y, z) => new THREE.Vector3(x, y, z);
const SHOTS = [
  { seconds: 4, lens: 35, from: at(-6, 1, 16), to: at(-3, 1, 14), look: at(0, 0, 0) },
  { seconds: 3, lens: 70, from: at(4, 2, 12), to: at(3, 1.5, 12), look: at(1, 0, 0) },
];
const starts = SHOTS.map((_, i) => SHOTS.slice(0, i).reduce((sum, shot) => sum + shot.seconds, 0));
const total = starts.at(-1) + SHOTS.at(-1).seconds;

function placeCamera(T) {
  const time = T % total;
  const index = starts.findLastIndex((start) => start <= time);
  const shot = SHOTS[index];
  camera.position.lerpVectors(shot.from, shot.to, (time - starts[index]) / shot.seconds);
  camera.position.y += 0.02 * Math.sin(T * 0.9) + 0.008 * Math.sin(T * 2.3); // a hand holds the camera
  camera.setFocalLength(shot.lens);
  camera.lookAt(shot.look);
}
```

## 2. Light

Keep one vector for the key light. The sun or moon disc, the `DirectionalLight`, the shadows and the glitter on water all read this vector.

- **Fill:** a weak `HemisphereLight`. When a form does not read, change the key and not the fill. A single white `AmbientLight` makes everything flat and plastic.
- **Shadow:** only the key casts one. Use a 2048 map and fit the shadow camera box tightly around the hero. Raise `shadow.normalBias` against striped surfaces and lower it when a shadow separates from its object. `shadow.intensity` below 1 keeps a shadow from turning black.
- **Point lights:** give them no shadow, because each one draws the scene six more times.
- **Units:** light falls with the square of the distance (`decay` is 2). An intensity near `wanted brightness * distance²` works. Old examples such as `new PointLight(0xffffff, 1, 100)` are almost invisible today.
- **HDR:** `new THREE.Color(3, 1.5, 0.5)` is linear and may exceed 1. Give values above 1 to small sources only, such as a bulb or an LED. Keep wide glowing surfaces below 1, because bloom turns them into milk.
- **Generated reference images** often show the sun in the frame and bright faces towards the camera. That is not physical. To match it, add a weak fill without a shadow on purpose, and write it in `BRIEF.md`.

## 3. Materials and textures

- Give each kind of material its own roughness: painted metal 0.35 to 0.5, wet surfaces 0.1 to 0.2, stone and concrete 0.8 to 0.95. These are craft values and not measurements. The same standard material on every object looks like a toy.
- Set `texture.colorSpace = THREE.SRGBColorSpace` on color textures. Leave normal, roughness and other data textures at the default. `renderer.outputColorSpace` is sRGB already.
- A `DataTexture` uses `NearestFilter` without mipmaps, so it looks blocky near and flickers far away. Set `magFilter` to `LinearFilter`, `minFilter` to `LinearMipmapLinearFilter`, `generateMipmaps` and `needsUpdate` to true.
- Build forms with `LatheGeometry`, `ExtrudeGeometry` and bevels instead of piles of spheres and cylinders. Add small parts of a known size, such as a door or a railing, to show the scale.
- End the fragment shader of your own `ShaderMaterial` with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`. Without them the colors are wrong when the scene draws straight to the screen, as with `?raw=1`.

## 4. Sky, haze and reflections

Compose in three depths: a dark, detailed front, the hero in the middle with the strongest contrast, and pale silhouettes in the back that stay darker than the sky.

- `new THREE.FogExp2(color, density)` hides `1 - exp(-(density * distance)²)` of an object. For a share `f` at distance `D`, use `density = Math.sqrt(-Math.log(1 - f)) / D`.
- The fog color equals the sky color at the horizon. Any difference draws a hard line there. Set `fog: false` on the sky itself.
- `three/addons/objects/Sky.js` gives a day sky. The dome below is a night sky, and other colors give other hours.

```js
const keyDirection = new THREE.Vector3(0.35, 0.22, -1).normalize(); // the one key vector
const sky = new THREE.Mesh(new THREE.SphereGeometry(4000, 32, 16), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: {
    keyDirection: { value: keyDirection },
    zenith: { value: new THREE.Color(0x070d22) },
    horizon: { value: new THREE.Color(0x2b3a5e) },
  },
  vertexShader: /* glsl */`
    varying vec3 ray;
    void main() {
      ray = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: /* glsl */`
    uniform vec3 keyDirection, zenith, horizon;
    varying vec3 ray;
    void main() {
      vec3 direction = normalize(ray);
      vec3 color = mix(horizon, zenith, sqrt(max(direction.y, 0.0)));
      float facing = max(dot(direction, keyDirection), 0.0);
      float disc = smoothstep(0.99970, 0.99978, facing);
      color += vec3(0.78, 0.86, 1.0) * (disc * 7.0 + pow(facing, 350.0) * 0.35);
      gl_FragColor = vec4(color, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
}));
sky.renderOrder = -1;
scene.add(sky); // in update(T): sky.position.copy(camera.position)

// Reflections from the same sky. The default far plane of fromScene is 100 and would cut the dome.
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new THREE.Scene().add(sky.clone()), 0.03, 1, 10000).texture;
scene.environmentIntensity = 0.3;
```

`material.envMapIntensity` works only on a material with its own `envMap`. For `scene.environment`, change `scene.environmentIntensity`.

## 5. Water

**Far water:** `three/addons/objects/Water.js` with a normal map that you generate and pass as `waterNormals`. The surface stays flat and only its normals move. Keep `sunColor` at or below 1, because the same color also feeds the diffuse term. `distortionScale` starts at 20, so begin with about 3. For `WebGPURenderer` use `WaterMesh.js`. r188 has no `Water2.js`; older versions had one that loaded two image files by itself and gave a 404 without them.

**Near water:** your own shader with Gerstner waves. Use one wave list three times: to move the vertices, to compute the normal in the fragment shader, and in JavaScript for everything that floats. A normal from the vertex shader loses the glitter far away. Take foam and wakes from the same waves. A separate sliding texture gives the trick away.

```js
const LOOP = 8; // seconds; every wave closes in this time, so the video loops
const TAU = Math.PI * 2;
const waves = [
  { heading: 0.2, length: 31, height: 0.3 },
  { heading: -0.5, length: 19, height: 0.18 },
  { heading: 1.1, length: 11, height: 0.09 },
  { heading: -1.4, length: 6.5, height: 0.045 },
].map(({ heading, length, height }) => {
  const k = TAU / length;
  const cycles = Math.max(1, Math.round((Math.sqrt(9.81 * k) * LOOP) / TAU)); // deep water speed, whole cycles
  return { x: Math.cos(heading) * k, z: Math.sin(heading) * k, height, speed: (cycles * TAU) / LOOP };
});
// waves uniform: waves.map((w) => new THREE.Vector4(w.x, w.z, w.height, w.speed))
const surface = (x, z, T) => waves.reduce((y, w) => y + w.height * Math.cos(w.x * x + w.z * z - w.speed * T), 0);
```

```glsl
// vertex shader; ground is the world position before the wave moves it
for (int i = 0; i < 4; i++) {
  vec4 w = waves[i];
  float phase = dot(w.xy, ground) - w.w * time;
  place.xz -= normalize(w.xy) * w.z * 0.7 * sin(phase);
  place.y += w.z * cos(phase);
}
```

```glsl
// fragment shader
float footprint = length(fwidth(ground)); // size of a pixel on the water
vec2 slope = vec2(0.0);
float squeeze = 1.0;
for (int i = 0; i < 4; i++) {
  vec4 w = waves[i];
  float k = length(w.xy);
  float visible = 1.0 - smoothstep(0.8, 2.5, footprint * k); // drop waves smaller than a pixel
  float phase = dot(w.xy, ground) - w.w * time;
  slope -= w.xy * w.z * visible * sin(phase);
  squeeze -= 0.7 * k * w.z * visible * cos(phase);
}
vec3 normal = normalize(vec3(-slope.x, squeeze, -slope.y));
vec3 view = normalize(cameraPosition - world);
float fresnel = 0.02 + 0.98 * pow(1.0 - max(dot(normal, view), 0.0), 5.0);
vec3 mirrored = reflect(-view, normal);
mirrored.y = abs(mirrored.y); // a wave back that faces down would mirror the ground as a gray stain
```

The factor 0.7 sharpens the crests. The sum of `0.7 * k * height` over all waves must stay below 1, or the surface folds into itself.

## 6. Post chain

Order: `RenderPass`, `UnrealBloomPass` on linear HDR, `OutputPass` once for tone mapping and sRGB, then the finish (color, vignette, grain, dither). Pass the composer to `createStage({ composer })`; `?raw=1` skips it.

```js
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';

// The composer draws into its own target, so antialias on the renderer has no effect. MSAA belongs here.
const target = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, target);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(1, 1), 0.3, 0.3, 1)); // strength, radius, threshold
composer.addPass(new OutputPass());

const finish = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, seed: { value: 0 }, grain: { value: 0.03 }, vignette: { value: 0.25 } },
  vertexShader: /* glsl */`
    varying vec2 at;
    void main() {
      at = uv;
      gl_Position = vec4(position.xy, 0.0, 1.0);
    }`,
  fragmentShader: /* glsl */`
    uniform sampler2D tDiffuse;
    uniform float seed, grain, vignette;
    varying vec2 at;
    float noise(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453) - 0.5; }
    void main() {
      vec3 color = texture2D(tDiffuse, at).rgb;
      float luma = dot(color, vec3(0.2126, 0.7152, 0.0722));
      color *= mix(vec3(0.96, 1.0, 1.05), vec3(1.05, 1.0, 0.94), smoothstep(0.2, 0.8, luma)); // cool shadow, warm light
      color *= 1.0 - vignette * smoothstep(0.35, 0.75, distance(at, vec2(0.5)));
      color += noise(gl_FragCoord.xy + seed) * grain * (1.0 - luma);
      color += noise(gl_FragCoord.yx) / 255.0; // dither against color bands
      gl_FragColor = vec4(color, 1.0);
    }`,
});
composer.addPass(finish); // in update(T): finish.uniforms.seed.value = Math.floor(T * 24) * 13.7
```

- Bloom reads the luminance `0.2126 R + 0.7152 G + 0.0722 B`. Start with strength 0.2 to 0.4, radius 0.2 to 0.4 and threshold 1. Compare the closest shot with and without bloom. When `luma.mean` rises clearly, lower it.
- One NaN pixel spreads over the whole picture through bloom. Write `pow(max(x, 0.0), n)` and divide by `max(d, 1e-4)`.
- Leave out chromatic aberration, lens dirt and glitch unless the story needs them. They are the usual mistake of a first round.
- Use depth of field only in close shots. `BokehPass` has a `maxblur` of 1, which blurs the whole picture; 0.01 is a sane start.
- Switch each effect off alone and compare the same frame. When the frame is not worse without it, delete the effect.

## 7. WebGPU

```js
import * as THREE from 'three/webgpu';
import { pass } from 'three/tsl';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';

const renderer = new THREE.WebGPURenderer({ antialias: true });
const composer = new THREE.RenderPipeline(renderer); // named PostProcessing before r183
const picture = pass(scene, camera).getTextureNode('output');
composer.outputNode = picture.add(bloom(picture, 0.4, 0.3, 1));
```

- `createStage` awaits `renderer.init()` itself. Add `--webgpu` to the studio commands.
- `ShaderMaterial` and `EffectComposer` do not work on this renderer. Write shaders in TSL.
- Without WebGPU the renderer falls back to WebGL 2. `renderer.backend.isWebGPUBackend` tells which one runs.

## 8. Speed

- Target: `fps` above 50 at 1280x720. A browser rarely shows more than the display rate, often 60, so 60 on a strong computer says nothing about a weak one. Write the hardware next to each number.
- `createStage` limits the pixel ratio to 1.5.
- Keep `drawCalls` below 100 per pass over the scene. The composer renders several times per frame, and the stage counts all of them together.
- Draw repeated things in one call:

| Case                              | Tool                                                                                                         |
|-----------------------------------|--------------------------------------------------------------------------------------------------------------|
| Same geometry, same material      | `InstancedMesh` with `setMatrixAt` and `setColorAt`                                                          |
| Different geometry, same material | `BatchedMesh` with `addGeometry`, `addInstance`, `setMatrixAt`; either all geometries have an index, or none |
| Parts that never move             | `mergeGeometries` from `three/addons/utils/BufferGeometryUtils.js`                                           |
| Thousands of far lights           | one `Points` object                                                                                          |

- Use few real lights and one shadow. Other lamps are emissive color plus bloom.
- Create no objects inside `update`. Reuse vectors and matrices.

## 9. Reading the numbers

`shoot --at` reports these for each frame:

| Value         | Meaning                                                                  |
|---------------|--------------------------------------------------------------------------|
| `luma.mean`   | average brightness; a jump between rounds shows what a change really did |
| `luma.dark`   | the darkest 1 %. Near 0: crushed blacks. Clearly above 0: milky blacks   |
| `luma.bright` | the brightest 1 %                                                        |
| `drawCalls`   | a rise from round to round means that objects or materials multiply      |

Add scene parameters of your own where they help, such as one that locks a single shot or switches bloom off. A `console.warn` line lands in `consoleWarnings` and does not change `ok`.

## 10. Symptoms and causes

| Symptom                                           | Cause                                                               | Fix                                                              |
|---------------------------------------------------|---------------------------------------------------------------------|------------------------------------------------------------------|
| First frame is black or one flat color            | NaN in a shader, spread by bloom                                    | look with `?raw=1`; guard `pow` and divisions                    |
| An effect never shows                             | GLSL `smoothstep(a, b, x)` with `a > b` is undefined and can give 0 | keep `a < b`; use `1.0 - smoothstep(a, b, x)` for a falling edge |
| A blend in JavaScript is reversed or constant     | `MathUtils.smoothstep(x, min, max)` takes `x` first, unlike GLSL    | put `x` first                                                    |
| Console warns about `Clock`                       | deprecated since r183                                               | use `T` from the stage, or `THREE.Timer`                         |
| "PCFSoftShadowMap has been removed"               | r188 uses `PCFShadowMap` instead                                    | delete the setting; `PCFShadowMap` is the default                |
| `outputEncoding` or `sRGBEncoding` does nothing   | both are gone                                                       | delete them; use `texture.colorSpace`                            |
| 404 for `examples/js/` or `three.min.js`          | the package holds modules only                                      | import from `three/addons/`                                      |
| Jagged edges with a composer                      | its default target has no MSAA                                      | a target with `samples: 4`                                       |
| Pale or oversaturated colors                      | `OutputPass` is missing, or tone mapping runs twice                 | exactly one `OutputPass`, after bloom                            |
| The whole frame is milky                          | a wide surface exceeds the bloom threshold                          | wide surfaces below 1, HDR only on small sources                 |
| Two rounds cannot be compared                     | `Math.random` places things anew on each load                       | `seededRandom` from `stage.js`                                   |
| `--verify` reports `same: false`                  | motion depends on the frame before                                  | compute it from `T`, or use `createGame` with its fixed step     |
| "All geometries must consistently have \"index\"" | `BatchedMesh` got indexed and non-indexed shapes                    | call `toNonIndexed()` on the indexed ones                        |
