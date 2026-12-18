// المسرح: المُصيِّر، الإضاءة السينمائية، ومراحل ما بعد المعالجة (توهّج، تدرّج لوني، حبيبات، تعتيم أطراف).
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

export const W = 1080, H = 1920;

const Grade = {
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uWarm: { value: 0.5 }, uVig: { value: 0.55 }, uGrain: { value: 0.045 }, uFade: { value: 0 }, uFlash: { value: 0 }, uSat: { value: 1.06 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform float uTime, uWarm, uVig, uGrain, uFade, uFlash, uSat; varying vec2 vUv;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + uTime*61.7)*43758.5453); }
    void main(){
      vec3 c = texture2D(tDiffuse, vUv).rgb;
      float l = dot(c, vec3(0.299,0.587,0.114));
      vec3 sh = vec3(0.05,0.32,0.36), hi = vec3(1.0,0.72,0.38);
      c = mix(c, c + (sh-0.2)*0.12, (1.0-l)*(1.0-uWarm*0.6));
      c = mix(c, c * (0.85 + hi*0.25), l*(0.35+0.4*uWarm));
      c = mix(vec3(l), c, uSat);
      vec2 d = vUv-0.5; d.x *= 0.5625;
      c *= 1.0 - uVig*smoothstep(0.18, 0.62, length(d));
      c += (hash(vUv*vec2(1080.0,1920.0)) - 0.5) * uGrain;
      c = mix(c, vec3(1.0,0.95,0.85), uFlash);
      c *= 1.0 - uFade;
      gl_FragColor = vec4(c, 1.0);
    }`,
};

export function makeStage(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.35, 0.6, 0.85);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const grade = new ShaderPass(Grade);
  composer.addPass(grade);
  return { renderer, scene, camera, composer, bloom, grade };
}

// عدسة بالمليمتر → زاوية رؤية عمودية لإطار عمودي (حسّاس 24×36 مستدير عمودياً)
export function lens(camera, mm) {
  camera.fov = 2 * Math.atan(18 / mm) * 180 / Math.PI;
  camera.updateProjectionMatrix();
}

export function keyLight(scene, color = '#FFD9A8', intensity = 2.4, pos = [3, 6, 4], target = [0, 0.8, 0], size = 6) {
  const d = new THREE.DirectionalLight(color, intensity);
  d.position.set(...pos); d.target.position.set(...target);
  d.castShadow = true; d.shadow.mapSize.set(2048, 2048); d.shadow.bias = -0.0004; d.shadow.normalBias = 0.02; d.shadow.radius = 4;
  const c = d.shadow.camera; c.left = -size; c.right = size; c.top = size; c.bottom = -size; c.near = 0.5; c.far = 40;
  scene.add(d); scene.add(d.target);
  return d;
}

export function gradTex(stops, w = 4, h = 256) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); const gr = g.createLinearGradient(0, 0, 0, h);
  for (const [o, col] of stops) gr.addColorStop(o, col);
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
