import { defineConfig } from "vite";
import tailwindcss from "@tailwindcss/vite";
import { fileURLToPath } from "node:url";
import { reports, study9 } from "./demo/reports.mjs";
export default defineConfig(({ mode }) => {
  const demo = mode === "portfolio" || mode === "hosted";
  return {
    envDir: false,
    resolve: {
      alias: {
        "#edition": fileURLToPath(
          new URL(
            demo ? "./demo/public.ts" : "./src/edition.ts",
            import.meta.url,
          ),
        ),
      },
    },
    plugins: [
      tailwindcss(),
      demo && {
        name: "public-data",
        enforce: "pre",
        resolveId(id) {
          if (id === "virtual:research" || id === "../../reports/study9.json")
            return "\0" + id;
        },
        load(id) {
          if (id === "\0virtual:research")
            return "export default " + JSON.stringify(reports());
          if (id === "\0../../reports/study9.json")
            return JSON.stringify(study9());
        },
      },
    ],
    build: {
      outDir: mode === "hosted" ? "live" : demo ? "portfolio" : "dist",
      assetsInlineLimit: 0,
      rollupOptions: {
        output: {
          manualChunks: {
            charts: ["recharts"],
          },
        },
      },
    },
    server: { proxy: { "/api": "http://127.0.0.1:8000" } },
  };
});
