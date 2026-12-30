export type Look = "toon" | "flat" | "ink" | "soft";
export type Palette = { sky: string; far: string; ground: string; accent: string; line: string; light: string };
export type Person = { skin: string; hair: string; top: string; bottom: string; height: number };
export type Actor = {
  id: string;
  action: string;
  x: number;
  z: number;
  /** Degrees; 0 faces the camera side (+z). */
  turn?: number;
  /** End position: the actor travels there over the shot. */
  toX?: number;
  toZ?: number;
  mood?: "calm" | "happy" | "angry" | "scared" | "sad";
};
export type Prop = { kind: string; x: number; z: number; y?: number; size?: number; turn?: number; colour?: string; toX?: number; toZ?: number };
export type Camera = {
  move: "locked" | "push in" | "pull out" | "slide" | "handheld" | "snap zoom" | "orbit";
  frame: "face" | "close" | "chest" | "waist" | "full" | "wide";
  /** Degrees around the subject. */
  side?: number;
  /** Metres added to the camera's height. */
  lift?: number;
  focus?: string;
};
export type Shot = {
  start: number;
  end: number;
  in: "cut" | "whip" | "flash" | "punch" | "fade";
  set: string;
  time?: "day" | "dusk" | "night";
  camera: Camera;
  actors: Actor[];
  props?: Prop[];
};
export type Film = {
  width: number;
  height: number;
  fps: number;
  length: number;
  look: Look;
  palette: Palette;
  cast: Record<string, Person>;
  captionStyle: { y: number; size: number; fill: string; line: string; font: string };
  punch: number;
  push: number;
  audio: string | null;
  shots: Shot[];
  captions: { start: number; end: number; text: string }[];
};
