// Stage outside the checkout so CLI discovery cannot select a private parent.
import "./verify.mjs";
import { mkdtempSync, cpSync, copyFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
const stage = mkdtempSync(join(tmpdir(), "bharathealth-static-"));
cpSync(new URL("../portfolio/", import.meta.url), join(stage, "public"), {
  recursive: true,
});
copyFileSync(
  new URL("./vercel.json", import.meta.url),
  join(stage, "vercel.json"),
);
console.log(stage);
