import type { Film } from "./types";

export const Caption = ({ film, t }: { film: Film; t: number }) => {
  const now = film.captions.find((c) => c.start <= t && t < c.end);
  if (!now) return null;
  const { y, size, fill, line, font } = film.captionStyle;
  const px = (size * Math.min(film.width, film.height)) / 1080;
  const age = Math.min(1, (t - now.start) / 0.1);
  const pop = 1 + 0.12 * Math.sin(age * Math.PI) - 0.15 * (1 - age);
  return (
    <div style={{ position: "absolute", top: `${y}%`, width: "100%", display: "flex", justifyContent: "center", transform: `translateY(-50%) scale(${pop})` }}>
      <span
        style={{
          maxWidth: "86%", textAlign: "center", fontFamily: font, fontWeight: 900, fontSize: px, lineHeight: 1.1, color: fill,
          WebkitTextStroke: `${px * 0.16}px ${line}`, paintOrder: "stroke fill",
        }}
      >
        {now.text}
      </span>
    </div>
  );
};
