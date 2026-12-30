// node make.mjs stills 0.5,3,7      -> out/still_0.50.png ...
// node make.mjs render [film.mp4]   -> out/film.mp4
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";
import { existsSync, mkdirSync } from "node:fs";
import path from "node:path";

const [job, value] = process.argv.slice(2);
if (!["stills", "render"].includes(job)) {
  console.error("use: node make.mjs stills <seconds,seconds> | node make.mjs render [name.mp4]");
  process.exit(1);
}
// An installed Chrome saves a download; without one Remotion fetches its own browser once.
const chrome = [
  process.env.CHROME_PATH,
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/usr/bin/google-chrome",
].find((p) => p && existsSync(p));
const shared = {
  browserExecutable: chrome ?? null,
  chromeMode: chrome ? "chrome-for-testing" : "headless-shell",
  chromiumOptions: { gl: process.env.GL ?? "angle" },
  timeoutInMilliseconds: 120000,
};
mkdirSync("out", { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), webpackOverride: (c) => c });
const composition = await selectComposition({ ...shared, serveUrl, id: "Film" });
if (job === "stills") {
  const last = composition.durationInFrames - 1;
  for (const s of (value ?? "0").split(",").map(Number)) {
    const output = `out/still_${s.toFixed(2)}.png`;
    await renderStill({ ...shared, serveUrl, composition, output, frame: Math.min(last, Math.round(s * composition.fps)) });
    console.log(output);
  }
} else {
  const outputLocation = `out/${value ?? "film.mp4"}`;
  let shown = -1;
  await renderMedia({
    ...shared, serveUrl, composition, outputLocation, codec: "h264", crf: 17, concurrency: 3, imageFormat: "jpeg", jpegQuality: 95,
    onProgress: ({ progress }) => {
      const p = Math.floor(progress * 10);
      if (p > shown) console.log(`${(shown = p) * 10}%`);
    },
  });
  console.log(outputLocation);
}
