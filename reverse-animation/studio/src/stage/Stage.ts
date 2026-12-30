import * as THREE from "three";
import type { Film, Shot } from "../types";
import { Paint } from "./materials";
import { Figure } from "./people";
import { PLACES, buildThing, seeded } from "./places";

type Ready = { scene: THREE.Scene; people: Figure[]; things: THREE.Object3D[] };

/** How much height the frame shows in metres, and the height it is centred on (for a 1.7 m person). */
const FRAMES = { face: [0.55, 1.48], close: [0.85, 1.42], chest: [1.2, 1.3], waist: [1.45, 1.15], full: [2.5, 0.92], wide: [5.6, 1.7] } as const;
const HOURS = {
  day: { sky: null, sun: 2.6, fill: 1.5, tint: "#FFFFFF" },
  dusk: { sky: "#E98A5B", sun: 2.1, fill: 0.9, tint: "#FFB27A" },
  night: { sky: "#141B33", sun: 0.7, fill: 0.55, tint: "#8FA8FF" },
} as const;

export class Stage {
  private gl: THREE.WebGLRenderer;
  private lens: THREE.PerspectiveCamera;
  private ready = new Map<number, Ready>();

  constructor(canvas: HTMLCanvasElement, private film: Film) {
    this.gl = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    this.gl.setSize(film.width, film.height, false);
    this.gl.shadowMap.enabled = true;
    this.lens = new THREE.PerspectiveCamera(32, film.width / film.height, 0.05, 220);
  }

  private build(shot: Shot): Ready {
    const { film } = this;
    const scene = new THREE.Scene();
    const paint = new Paint(film);
    const hour = HOURS[shot.time ?? "day"];
    const sky = new THREE.Color(hour.sky ?? film.palette.sky);
    scene.background = sky;
    scene.fog = new THREE.Fog(sky, 25, 95);
    const sun = new THREE.DirectionalLight(hour.tint, hour.sun);
    sun.position.set(5, 9, 6);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.normalBias = 0.03;
    Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9 });
    scene.add(sun, new THREE.HemisphereLight(hour.tint, film.palette.ground, hour.fill));
    const place = PLACES[shot.set];
    if (!place) throw new Error(`unknown set "${shot.set}"; add it to PLACES in src/stage/places.ts`);
    // seeded by name, so a place looks the same in every shot
    const kit = { paint, film, rng: seeded([...shot.set].reduce((n, c) => n * 31 + c.charCodeAt(0), 7) >>> 0) };
    scene.add(...place(kit));
    const people = shot.actors.map((a) => {
      const person = film.cast[a.id];
      if (!person) throw new Error(`"${a.id}" is not in the cast`);
      return new Figure(paint, person, film.palette.line);
    });
    const things = (shot.props ?? []).map((p) => buildThing(kit, p));
    if (people.length) scene.add(...people.map((p) => p.root));
    if (things.length) scene.add(...things);
    return { scene, people, things };
  }

  draw(at: number, time: number) {
    const shot = this.film.shots[at];
    if (!this.ready.has(at)) {
      for (const [n, old] of this.ready) {
        old.scene.traverse((o) => {
          if (!(o instanceof THREE.Mesh)) return;
          o.geometry.dispose();
          o.material.dispose();
        });
        this.ready.delete(n);
      }
      this.ready.set(at, this.build(shot));
    }
    const { scene, people, things } = this.ready.get(at)!;
    const t = time - shot.start;
    const k = Math.min(1, Math.max(0, t / (shot.end - shot.start)));
    shot.actors.forEach((a, i) => people[i].pose(a, t, k));
    (shot.props ?? []).forEach((p, i) => things[i].position.set(p.x + ((p.toX ?? p.x) - p.x) * k, p.y ?? 0, p.z + ((p.toZ ?? p.z) - p.z) * k));
    this.aim(shot, people, t, k);
    this.gl.render(scene, this.lens);
  }

  private aim(shot: Shot, people: Figure[], t: number, k: number) {
    const { camera } = shot;
    const who = Math.max(0, shot.actors.findIndex((a) => a.id === camera.focus));
    const actor = shot.actors[who];
    const size = actor ? this.film.cast[actor.id].height / 1.7 : 1;
    const [tall, middle] = FRAMES[camera.frame];
    const spot = people[who]?.root.position ?? new THREE.Vector3();
    const target = new THREE.Vector3(spot.x, middle * size, spot.z);
    let reach = (tall * size) / 2 / Math.tan((this.lens.fov * Math.PI) / 360);
    let side = ((camera.side ?? 0) * Math.PI) / 180;
    const rate = this.film.push / 100;
    if (shot.in === "punch") reach /= this.film.punch;
    if (camera.move === "push in") reach *= Math.exp(-rate * t);
    if (camera.move === "pull out") reach *= Math.exp(rate * t);
    if (camera.move === "snap zoom") reach /= 1 + 0.35 * THREE.MathUtils.smoothstep(k, 0.45, 0.52);
    if (camera.move === "orbit") side += (k - 0.5) * 0.7;
    if (camera.move === "slide") target.x += (k - 0.5) * tall * 0.35;
    const eye = new THREE.Vector3(Math.sin(side) * reach, (camera.lift ?? tall * 0.06), Math.cos(side) * reach).add(target);
    if (camera.move === "handheld") {
      const shake = tall * 0.012;
      eye.x += (Math.sin(t * 2.1) + Math.sin(t * 5.3) * 0.5) * shake;
      eye.y += (Math.sin(t * 2.9 + 1) + Math.sin(t * 6.1) * 0.4) * shake;
    }
    eye.y = Math.max(0.15, eye.y);
    this.lens.position.copy(eye);
    this.lens.lookAt(target);
  }
}
