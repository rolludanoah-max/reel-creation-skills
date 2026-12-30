import { Composition } from "remotion";
import data from "../film.json";
import { FilmView } from "./FilmView";
import type { Film } from "./types";

const film = data as unknown as Film;

export const Root = () => (
  <Composition
    id="Film"
    component={FilmView}
    width={film.width}
    height={film.height}
    fps={film.fps}
    durationInFrames={Math.max(1, Math.round(film.length * film.fps))}
    defaultProps={{ film }}
  />
);
