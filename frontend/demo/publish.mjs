const live = process.argv.includes("--live");
import {
  readFileSync,
  writeFileSync,
  copyFileSync,
  readdirSync,
} from "node:fs";
const root = new URL("../", import.meta.url);
const output = new URL(live ? "live/" : "portfolio/", root);
const origin = "https://bharathealth-ai.vercel.app/";
const title = "BharatHealth AI · Multilingual health research";
const description = live
  ? "Ask general health questions in four languages, compare topics and inspect the evidence behind each answer. Educational research prototype."
  : "Explore synthetic conversations in four languages, inspect public health sources and see how retrieval and safety rules shape responses.";
const index = new URL("index.html", output);
const html = readFileSync(index, "utf8")
  .replace(
    /<title>.*?<\/title>/,
    `<title>${title}</title>
<link rel="canonical" href="${origin}">
<meta name="robots" content="index,follow">
<meta property="og:type" content="website">
<meta property="og:site_name" content="BharatHealth AI">
<meta property="og:title" content="${title}">
<meta property="og:description" content="${description}">
<meta property="og:url" content="${origin}">
<meta property="og:image" content="${origin}preview.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="BharatHealth AI · Health, in your language. Copper sunrise over a landscape.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="${origin}preview.jpg">
<meta name="twitter:title" content="${title}">
<meta name="twitter:description" content="${description}">`,
  )
  .replace(
    "BharatHealth AI multilingual health education with cited sources",
    description,
  );
writeFileSync(index, html);
copyFileSync(new URL("demo/preview.jpg", root), new URL("preview.jpg", output));
writeFileSync(new URL("robots.txt", output), "User-agent: *\nAllow: /\n");

const { packages } = JSON.parse(
  readFileSync(new URL("package-lock.json", root)),
);
const notices = [
  "BharatHealth AI · Third-party notices",
  "Original source documents are linked in the evidence index. Project summaries and translations have not been independently validated. No endorsement is implied.",
];
for (const [path, info] of Object.entries(packages)) {
  if (!path || info.dev) continue;
  const folder = new URL(path + "/", root);
  const files = readdirSync(folder).filter((f) =>
    /^(licen[cs]e|copying|notice)(\.|$)/i.test(f),
  );
  if (!files.length && path.startsWith("node_modules/@radix-ui/"))
    files.push("../react-dialog/LICENSE");
  if (!files.length) throw Error("Missing notice for " + path);
  notices.push(
    [
      path.slice(13) + " " + info.version + " · " + info.license,
      ...files.map((f) => readFileSync(new URL(f, folder), "utf8")),
    ].join("\n"),
  );
}
writeFileSync(new URL("notices.txt", output), notices.join("\n\n"));
