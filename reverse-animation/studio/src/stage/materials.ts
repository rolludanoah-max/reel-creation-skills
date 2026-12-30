import * as THREE from "three";
import type { Film } from "../types";

const steps = (() => {
  const map = new THREE.DataTexture(new Uint8Array([120, 190, 255]), 3, 1, THREE.RedFormat);
  map.minFilter = map.magFilter = THREE.NearestFilter;
  map.needsUpdate = true;
  return map;
})();

/** Surfaces and outlines for the chosen look. */
export class Paint {
  private made = new Map<string, THREE.Material>();
  constructor(private film: Film) {}

  surface(colour: string): THREE.Material {
    const old = this.made.get(colour);
    if (old) return old;
    const { look } = this.film;
    const paper = new THREE.Color(colour).lerp(new THREE.Color("#F3EEE2"), 0.75);
    const m =
      look === "flat" ? new THREE.MeshBasicMaterial({ color: colour })
      : look === "ink" ? new THREE.MeshToonMaterial({ color: paper, gradientMap: steps })
      : look === "soft" ? new THREE.MeshStandardMaterial({ color: colour, roughness: 0.85 })
      : new THREE.MeshToonMaterial({ color: colour, gradientMap: steps });
    this.made.set(colour, m);
    return m;
  }

  /** The shape grown along its normals and drawn from behind: a clean outline from any angle. */
  private outline(width: number): THREE.Material {
    const key = `line${width}`;
    const old = this.made.get(key);
    if (old) return old;
    const m = new THREE.MeshBasicMaterial({ color: this.film.palette.line, side: THREE.BackSide });
    m.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader.replace("#include <begin_vertex>", `vec3 transformed = position + normal * ${width.toFixed(4)};`);
    };
    m.customProgramCacheKey = () => key;
    this.made.set(key, m);
    return m;
  }

  mesh(shape: THREE.BufferGeometry, colour: string, line = 0.018): THREE.Mesh {
    const mesh = new THREE.Mesh(shape, this.surface(colour));
    mesh.castShadow = mesh.receiveShadow = true;
    if (line && this.film.look !== "soft") mesh.add(new THREE.Mesh(shape, this.outline(this.film.look === "ink" ? line * 1.6 : line)));
    return mesh;
  }
}
