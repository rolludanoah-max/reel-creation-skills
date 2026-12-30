import * as THREE from "three";
import type { Actor, Person } from "../types";
import type { Paint } from "./materials";

type Limb = { root: THREE.Group; joint: THREE.Group };
type Pose = { hip?: number; lean?: number; turn?: number; nod?: number; armL?: number[]; armR?: number[]; legL?: number[]; legR?: number[]; roll?: number };

/** Poses by name. t is seconds into the shot, k is 0 to 1 across it. Arm and leg pairs are [swing, bend]. */
export const ACTIONS: Record<string, (t: number, k: number) => Pose> = {
  idle: (t) => ({ hip: Math.sin(t * 2.2) * 0.012, armL: [0.06, 0.15], armR: [-0.04, 0.15], nod: Math.sin(t * 1.3) * 0.03 }),
  talk: (t) => ({ hip: Math.sin(t * 5) * 0.012, nod: Math.sin(t * 6) * 0.08, armR: [-0.35 + Math.sin(t * 5) * 0.2, 1.5], armL: [-0.15, 0.4], turn: Math.sin(t * 2) * 0.08 }),
  walk: (t) => stride(t * 6.5, 0.55, 0.35, 0.03, 0.05),
  run: (t) => stride(t * 11, 0.95, 1.2, 0.07, 0.28),
  jump: (t, k) => {
    const up = Math.sin(Math.min(1, k * 1.2) * Math.PI);
    return { hip: up * 0.9 - (k < 0.1 ? 0.15 : 0), armL: [-2.6 * up, 0.2], armR: [-2.6 * up, 0.2], legL: [-0.5 * up, 0.9 * up], legR: [0.3 * up, 0.6 * up] };
  },
  wave: (t) => ({ armR: [-2.7, 0.4 + Math.sin(t * 10) * 0.35], armL: [0.05, 0.15], nod: 0.05 }),
  point: (t) => ({ armR: [-1.5, 0.02], armL: [0.05, 0.2], lean: 0.08, hip: Math.sin(t * 2) * 0.008 }),
  shock: (t) => ({ lean: -0.18, armL: [-1.1, 1.3], armR: [-1.1, 1.3], hip: Math.sin(t * 40) * 0.006, nod: -0.12 }),
  sit: () => ({ hip: -0.42, legL: [-1.5, 1.5], legR: [-1.5, 1.5], armL: [-0.5, 0.6], armR: [-0.5, 0.6] }),
  fall: (_, k) => {
    const e = Math.min(1, k * 2.2) ** 2;
    return { roll: -1.5 * e, hip: -0.65 * e, armL: [-1.8 * e, 0.3], armR: [-1.4 * e, 0.5], legL: [-0.3 * e, 0.4 * e] };
  },
};

function stride(p: number, swing: number, bend: number, bob: number, lean: number): Pose {
  const s = Math.sin(p);
  return {
    hip: Math.abs(Math.cos(p)) * bob, lean, turn: s * 0.1,
    legL: [s * swing, Math.max(0, Math.cos(p)) * bend * 1.2 + 0.05], legR: [-s * swing, Math.max(0, -Math.cos(p)) * bend * 1.2 + 0.05],
    armL: [-s * swing * 0.9, 0.3 + bend * 0.6], armR: [s * swing * 0.9, 0.3 + bend * 0.6],
  };
}

export class Figure {
  readonly root = new THREE.Group();
  private body = new THREE.Group();
  private chest = new THREE.Group();
  private head = new THREE.Group();
  private limbs: Record<"armL" | "armR" | "legL" | "legR", Limb>;
  private lids: THREE.Mesh[] = [];
  private brows: THREE.Mesh[] = [];
  private mouth: THREE.Mesh;

  constructor(paint: Paint, person: Person, line: string) {
    const ball = (r: number, colour: string, edge?: number) => paint.mesh(new THREE.SphereGeometry(r, 32, 24), colour, edge);
    const tube = (r: number, len: number, colour: string) => paint.mesh(new THREE.CapsuleGeometry(r, len, 8, 20), colour);
    const limb = (parent: THREE.Group, x: number, y: number, r: number, len: number, colours: string[], end: THREE.Object3D): Limb => {
      const root = new THREE.Group();
      const joint = new THREE.Group();
      root.position.set(x, y, 0);
      joint.position.y = -len;
      const upper = tube(r, len, colours[0]);
      const lower = tube(r * 0.88, len, colours[1]);
      upper.position.y = lower.position.y = -len / 2;
      end.position.y = -len;
      joint.add(lower, end);
      root.add(upper, joint);
      parent.add(root);
      return { root, joint };
    };
    this.root.add(this.body);
    this.body.add(this.chest);
    const torso = tube(0.17, 0.3, person.top);
    torso.position.y = 0.24;
    const belt = tube(0.155, 0.06, person.bottom);
    this.chest.add(torso, belt, this.head);
    this.head.position.y = 0.66;

    const skull = ball(0.2, person.skin);
    skull.scale.set(0.95, 1.06, 0.95);
    const hair = paint.mesh(new THREE.SphereGeometry(0.222, 32, 20, 0, Math.PI * 2, 0, Math.PI * 0.5), person.hair);
    hair.position.set(0, 0.035, -0.03);
    hair.rotation.x = -0.3;
    this.head.add(skull, hair);
    for (const side of [-1, 1]) {
      const white = ball(0.045, "#FFFFFF", 0.007);
      white.position.set(side * 0.075, 0.015, 0.165);
      white.scale.set(0.85, 1.15, 0.5);
      const pupil = ball(0.021, line, 0);
      pupil.position.set(side * 0.072, 0.012, 0.192);
      const brow = paint.mesh(new THREE.BoxGeometry(0.075, 0.014, 0.02), person.hair, 0);
      brow.position.set(side * 0.078, 0.095, 0.185);
      this.lids.push(white, pupil);
      this.brows.push(brow);
      this.head.add(white, pupil, brow);
    }
    this.mouth = ball(0.03, line, 0);
    this.mouth.position.set(0, -0.095, 0.178);
    this.head.add(this.mouth);
    // faces stay clean: no shadows from brows, hair or eyes
    this.head.traverse((o) => (o.receiveShadow = o.castShadow = false));
    skull.castShadow = true;

    const foot = () => {
      const f = tube(0.065, 0.11, line);
      const g = new THREE.Group();
      f.rotation.x = Math.PI / 2;
      f.position.set(0, -0.03, 0.05);
      g.add(f);
      return g;
    };
    this.limbs = {
      armL: limb(this.chest, 0.235, 0.42, 0.055, 0.25, [person.top, person.skin], ball(0.065, person.skin)),
      armR: limb(this.chest, -0.235, 0.42, 0.055, 0.25, [person.top, person.skin], ball(0.065, person.skin)),
      legL: limb(this.body, 0.09, 0, 0.078, 0.36, [person.bottom, person.bottom], foot()),
      legR: limb(this.body, -0.09, 0, 0.078, 0.36, [person.bottom, person.bottom], foot()),
    };
    this.root.scale.setScalar(person.height / 1.7);
  }

  pose(actor: Actor, t: number, k: number) {
    const make = ACTIONS[actor.action];
    if (!make) throw new Error(`unknown action "${actor.action}"; add it to ACTIONS in src/stage/people.ts`);
    const p = make(t, k);
    const toX = actor.toX ?? actor.x;
    const toZ = actor.toZ ?? actor.z;
    const travels = toX !== actor.x || toZ !== actor.z;
    const heading = travels && actor.turn === undefined ? Math.atan2(toX - actor.x, toZ - actor.z) : ((actor.turn ?? 0) * Math.PI) / 180;
    this.root.position.set(actor.x + (toX - actor.x) * k, 0, actor.z + (toZ - actor.z) * k);
    this.root.rotation.y = heading;
    this.body.position.y = 0.82 + (p.hip ?? 0);
    this.body.rotation.x = p.roll ?? 0;
    this.chest.rotation.set(p.lean ?? 0, p.turn ?? 0, 0);
    this.head.rotation.x = (p.nod ?? 0) - (p.lean ?? 0) * 0.6;
    for (const name of ["armL", "armR", "legL", "legR"] as const) {
      const [swing, bend] = p[name] ?? [0, 0.1];
      const arm = name.startsWith("arm");
      this.limbs[name].root.rotation.set(swing, 0, arm ? (name === "armL" ? 0.12 : -0.12) : 0);
      this.limbs[name].joint.rotation.x = arm ? -bend : bend;
    }
    this.face(actor, t);
  }

  private face(actor: Actor, t: number) {
    const mood = actor.mood ?? "calm";
    const blink = t % 2.7 > 2.58 ? 0.1 : mood === "scared" ? 1.3 : mood === "sad" ? 0.75 : 1;
    this.lids.forEach((m, i) => (m.scale.y = (i % 2 ? 1 : 1.15) * blink));
    const slant = { calm: 0, happy: 0.1, angry: -0.45, scared: 0.35, sad: 0.4 }[mood];
    this.brows.forEach((b, i) => {
      b.rotation.z = (i ? -1 : 1) * slant;
      b.position.y = 0.095 + (mood === "scared" ? 0.025 : mood === "angry" ? -0.012 : 0);
    });
    const open = actor.action === "talk" ? 0.35 + Math.abs(Math.sin(t * 13) * Math.cos(t * 5)) * 0.9 : mood === "scared" ? 1.2 : 0.18;
    this.mouth.scale.set(mood === "happy" ? 1.5 : 1, open, 0.35);
  }
}
