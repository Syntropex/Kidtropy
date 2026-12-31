import { readdirSync } from "node:fs";
import { defineConfig, type Plugin } from "vite";

/**
 * Writes dist/precache.json: every file the app needs to run offline (the page,
 * its scripts and styles, icons, pictures, clay and sounds). The service worker
 * (public/sw.js) saves them all when it installs. Voice clips are left out on
 * purpose (about 50 MB): a grown-up can save them from the Grown-ups page, and
 * until then a clip that isn't saved falls back to the device's own voice.
 */
function precacheList(): Plugin {
  const publicFiles = (dir: string) =>
    readdirSync(new URL(`./public/${dir}`, import.meta.url))
      .filter((f) => !f.startsWith("."))
      .map((f) => `/${dir}/${f}`);
  return {
    name: "kidtropy-precache",
    apply: "build",
    generateBundle(_, bundle) {
      const built = Object.keys(bundle)
        .filter((f) => f !== "index.html")
        .map((f) => `/${f}`);
      const files = ["/", "/manifest.webmanifest", ...built, ...publicFiles("icons"), ...publicFiles("pics"), ...publicFiles("clay").filter((f) => !f.endsWith(".txt")), ...publicFiles("sounds")];
      this.emitFile({ type: "asset", fileName: "precache.json", source: JSON.stringify(files) });
    },
  };
}

export default defineConfig({
  plugins: [precacheList()],
  build: {
    target: "es2020",
    assetsInlineLimit: 0,
  },
  test: {
    include: ["tests/**/*.test.ts"],
  },
} as any);
