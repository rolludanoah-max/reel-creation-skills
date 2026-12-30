import * as THREE from "three";
import type { Film, Prop } from "../types";
import type { Paint } from "./materials";

type Kit = { paint: Paint; film: Film; rng: () => number };
type Place = (kit: Kit) => THREE.Object3D[];

export const seeded = (seed: number) => () => {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 4294967296;
};
const at = <T extends THREE.Object3D>(o: T, x: number, y: number, z: number, turn = 0) => {
  o.position.set(x, y, z);
  o.rotation.y = turn;
  return o;
};
const box = (k: Kit, w: number, h: number, d: number, colour: string, line = 0.03) => k.paint.mesh(new THREE.BoxGeometry(w, h, d), colour, line);
const mix = (a: string, b: string, k: number) => `#${new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString()}`;
const floor = (k: Kit, colour: string) => at(k.paint.mesh(new THREE.BoxGeometry(160, 0.2, 160), colour, 0), 0, -0.1, 0);

const tree = (k: Kit) => {
  const g = new THREE.Group();
  g.add(at(k.paint.mesh(new THREE.CylinderGeometry(0.12, 0.18, 1.6, 10), "#6B4A35"), 0, 0.8, 0));
  for (let i = 0; i < 3; i++) g.add(at(k.paint.mesh(new THREE.IcosahedronGeometry(0.85 - i * 0.15, 2), mix(k.film.palette.ground, k.film.palette.far, 0.3 + i * 0.15), 0.03), (k.rng() - 0.5) * 0.7, 2 + i * 0.5, (k.rng() - 0.5) * 0.6));
  return g;
};

/** Places by name. Subjects stand near the origin; keep the space around it clear. */
export const PLACES: Record<string, Place> = {
  field: (k) => {
    const out: THREE.Object3D[] = [floor(k, k.film.palette.ground)];
    for (let i = 0; i < 9; i++) {
      const hill = k.paint.mesh(new THREE.SphereGeometry(9 + k.rng() * 8, 40, 20), mix(k.film.palette.far, k.film.palette.sky, k.rng() * 0.4), 0.05);
      hill.scale.y = 0.45;
      const a = (i / 9) * Math.PI * 2;
      out.push(at(hill, Math.sin(a) * 48, -1.5, Math.cos(a) * 48));
    }
    for (let i = 0; i < 26; i++) {
      const a = k.rng() * Math.PI * 2;
      const r = 8 + k.rng() * 22;
      const t = at(tree(k), Math.sin(a) * r, 0, Math.cos(a) * r);
      t.scale.setScalar(0.9 + k.rng() * 0.9);
      out.push(t);
    }
    return out;
  },
  street: (k) => {
    const { palette: p } = k.film;
    const out: THREE.Object3D[] = [floor(k, mix(p.ground, "#55565E", 0.8))];
    for (let i = -10; i < 11; i++) out.push(at(box(k, 0.18, 0.02, 1.4, p.light, 0), 0, 0.01, i * 3.2));
    for (const s of [-1, 1]) {
      out.push(at(box(k, 3, 0.16, 90, mix(p.far, "#BBBBBB", 0.6), 0.02), s * 5.5, 0.08, 0));
      for (let i = 0; i < 14; i++) {
        const h = 5 + k.rng() * 9;
        const x = s * (9.5 + k.rng());
        const z = -42 + i * 6.4;
        out.push(at(box(k, 5, h, 5.8, mix(p.far, p.accent, k.rng() * 0.45), 0.04), x, h / 2, z));
        for (let row = 1.4; row < h - 1; row += 1.6)
          for (const c of [-1.6, 0, 1.6]) out.push(at(box(k, 0.06, 0.9, 0.8, k.rng() > 0.45 ? p.light : mix(p.far, p.line, 0.6), 0.015), x - s * 2.52, row, z + c));
      }
    }
    return out;
  },
  room: (k) => {
    const { palette: p } = k.film;
    const wall = mix(p.far, p.light, 0.45);
    const out: THREE.Object3D[] = [
      at(box(k, 9, 0.2, 9, mix(p.ground, "#8A5B3D", 0.7), 0), 0, -0.1, 0),
      at(box(k, 9, 3.6, 0.2, wall, 0), 0, 1.8, -3),
      at(box(k, 0.2, 3.6, 9, mix(wall, p.line, 0.1), 0), -4.4, 1.8, 0),
      at(box(k, 0.2, 3.6, 9, mix(wall, p.line, 0.1), 0), 4.4, 1.8, 0),
      at(box(k, 1.7, 1.3, 0.06, p.sky), 1.7, 2, -2.88),
      at(box(k, 1.5, 0.75, 0.6, p.accent), -2.4, 0.38, -2.5),
    ];
    for (let i = 0; i < 9; i++) out.push(at(box(k, 0.1, 0.35 + k.rng() * 0.2, 0.3, [p.far, p.light, p.ground][i % 3], 0.01), -2.95 + i * 0.13, 0.98, -2.5));
    return out;
  },
  desert: (k) => {
    const sand = mix(k.film.palette.light, "#D9A35B", 0.6);
    const out: THREE.Object3D[] = [floor(k, sand)];
    for (let i = 0; i < 22; i++) {
      const rock = k.paint.mesh(new THREE.DodecahedronGeometry(0.5 + k.rng() * 2.4), mix(sand, k.film.palette.accent, 0.35 + k.rng() * 0.3), 0.04);
      const a = k.rng() * Math.PI * 2;
      const r = 9 + k.rng() * 28;
      out.push(at(rock, Math.sin(a) * r, 0.2, Math.cos(a) * r, k.rng() * 6));
    }
    return out;
  },
  empty: (k) => [floor(k, k.film.palette.ground)],
};

/** Things by name, about life size when size is 1. */
export const THINGS: Record<string, (k: Kit, colour: string) => THREE.Object3D> = {
  box: (k, c) => at(box(k, 1, 1, 1, c), 0, 0.5, 0),
  ball: (k, c) => at(k.paint.mesh(new THREE.SphereGeometry(0.3, 32, 20), c), 0, 0.3, 0),
  tree: (k) => tree(k),
  lamp: (k) => {
    const g = new THREE.Group();
    g.add(at(k.paint.mesh(new THREE.CylinderGeometry(0.05, 0.08, 3.6, 10), k.film.palette.line, 0), 0, 1.8, 0));
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.2, 20, 14), new THREE.MeshBasicMaterial({ color: k.film.palette.light }));
    const glow = new THREE.PointLight(k.film.palette.light, 14, 9);
    g.add(at(bulb, 0, 3.7, 0), at(glow, 0, 3.5, 0));
    return g;
  },
  car: (k, c) => {
    const g = new THREE.Group();
    g.add(at(box(k, 1.7, 0.55, 3.9, c), 0, 0.62, 0), at(box(k, 1.45, 0.5, 1.9, mix(c, "#FFFFFF", 0.15)), 0, 1.13, -0.2));
    g.add(at(box(k, 1.47, 0.34, 1.6, k.film.palette.sky, 0), 0, 1.13, -0.2), at(box(k, 1.2, 0.34, 1.93, k.film.palette.sky, 0), 0, 1.13, -0.2));
    for (const x of [-0.85, 0.85])
      for (const z of [-1.2, 1.25]) {
        const wheel = k.paint.mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.24, 24), "#26262B");
        wheel.rotation.z = Math.PI / 2;
        wheel.position.set(x, 0.36, z);
        g.add(wheel);
      }
    return g;
  },
};

export function buildThing(kit: Kit, prop: Prop) {
  const make = THINGS[prop.kind];
  if (!make) throw new Error(`unknown prop "${prop.kind}"; add it to THINGS in src/stage/places.ts`);
  const holder = new THREE.Group();
  holder.add(make(kit, prop.colour ?? kit.film.palette.accent));
  holder.scale.setScalar(prop.size ?? 1);
  holder.rotation.y = ((prop.turn ?? 0) * Math.PI) / 180;
  return holder;
}
