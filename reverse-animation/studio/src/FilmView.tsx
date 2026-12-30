import { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { Caption } from "./Caption";
import { Stage } from "./stage/Stage";
import type { Film } from "./types";

/** One canvas for the whole film; shots change what is drawn on it, transitions act on top of it. */
export const FilmView = ({ film }: { film: Film }) => {
  const t = (useCurrentFrame() + 0.001) / film.fps;
  const canvas = useRef<HTMLCanvasElement>(null);
  const stage = useRef<Stage | null>(null);
  const at = Math.max(0, film.shots.findLastIndex((s) => s.start <= t));
  const shot = film.shots[at];
  const next = film.shots[at + 1];

  useLayoutEffect(() => {
    if (!stage.current) stage.current = new Stage(canvas.current!, film);
    stage.current.draw(at, t);
  }, [film, at, t]);

  const since = t - shot.start;
  const left = shot.end - t;
  const arriving = shot.in === "whip" ? Math.max(0, 1 - since / 0.16) : 0;
  const leaving = next?.in === "whip" ? Math.max(0, 1 - left / 0.12) : 0;
  const whip = arriving ** 2 * 60 - leaving ** 2 * 60;
  const flash = shot.in === "flash" ? Math.max(0, 1 - since / 0.2) : 0;
  const dark = Math.max(shot.in === "fade" ? 1 - since / 0.35 : 0, next?.in === "fade" ? 1 - left / 0.35 : 0, 0);
  return (
    <AbsoluteFill style={{ backgroundColor: film.palette.line, overflow: "hidden" }}>
      <canvas
        ref={canvas}
        width={film.width}
        height={film.height}
        style={{
          width: "100%",
          height: "100%",
          transform: `translateX(${whip}%) scale(${1 + Math.abs(whip) / 45})`,
          filter: whip ? `blur(${Math.abs(whip) * 0.45}px)` : undefined,
        }}
      />
      <AbsoluteFill style={{ backgroundColor: "white", opacity: flash }} />
      <AbsoluteFill style={{ backgroundColor: "black", opacity: dark }} />
      <Caption film={film} t={t} />
      {film.audio ? <Audio src={staticFile(film.audio)} /> : null}
    </AbsoluteFill>
  );
};
