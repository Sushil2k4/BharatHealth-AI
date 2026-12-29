import { readFileSync, readdirSync } from "node:fs";
const dir = new URL("../portfolio/", import.meta.url);
for (const name of readdirSync(dir, { recursive: true })) {
  if (name === "assets") continue;
  if (
    !/^(index\.html|mark\.svg|plates\.webp|preview\.jpg|robots\.txt|notices\.txt|assets[\\/][\w.-]+\.(css|js|woff2?))$/.test(
      name,
    )
  )
    throw Error("Unexpected public file " + name);
  const text = readFileSync(new URL(name.replaceAll("\\", "/"), dir), "latin1");
  if (
    /mishra|divyansh|robinsha|university|research team|faculty guide|localhost|127\.0\.0\.1|\/api\/|[A-Z]:\\\\Users|(?:gsk_|hf_|ghp_|AIza|AQ\.)[a-z0-9_-]{24,}/i.test(
      text,
    )
  )
    throw Error("Unexpected private marker in " + name);
}
