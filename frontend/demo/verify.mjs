const live = process.argv.includes("--live");
import { readFileSync, readdirSync, lstatSync } from "node:fs";
const dir = new URL(live ? "../live/" : "../portfolio/", import.meta.url);
const html = readFileSync(new URL("index.html", dir), "utf8");
for (const required of [
  '<html lang="en">',
  'rel="canonical"',
  'property="og:image"',
  'name="description"',
  "twitter:card",
  "bharathealth-ai.vercel.app/",
])
  if (!html.includes(required)) throw Error("Missing " + required);
for (const name of readdirSync(dir, { recursive: true })) {
  if (lstatSync(new URL(name.replaceAll("\\", "/"), dir)).isSymbolicLink())
    throw Error("Symlink in site");
  if (name === "assets") continue;
  if (
    !/^(index\.html|mark\.svg|plates\.webp|preview\.jpg|robots\.txt|notices\.txt|assets[\\/][\w.-]+\.(css|js|woff2?))$/.test(
      name,
    )
  )
    throw Error("Unexpected public file " + name);
  const text = readFileSync(new URL(name.replaceAll("\\", "/"), dir), "latin1");
  if (
    /free project|private developer research|mishra|divyansh|robinsha|university|research team|faculty guide|localhost|127\.0\.0\.1|\/api\/(?!chat\b)|[A-Z]:\\\\Users|(?:gsk_|hf_|ghp_|AIza|AQ\.)[a-z0-9_-]{24,}/i.test(
      text,
    )
  )
    throw Error("Unexpected private marker in " + name);
}
