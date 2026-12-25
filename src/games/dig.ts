/**
 * Dino Dig — rub the dirt away with your finger to find what's buried.
 */
import { byId, type Item } from "../data/items";
import { sfx } from "../lib/sfx";
import { speak } from "../lib/speech";
import { bounce, capitalize, h, icon, makeDeck, pic, reward, wait } from "../lib/ui";
import { warmClay } from "./clay-pics";
import type { Game } from "./types";
import { line, SAY } from "../voice/lines";

const PRIZES: Item[] = [
  ...["trex", "longneck", "triceratops", "stegosaurus", "pterodactyl", "egg", "bone", "fossil", "gem"].map((id) => byId.get(id)!),
];

/** The ground: layers of clay with grass on top (public/clay/soil.webp), loaded with the first dig. */
let soil: HTMLImageElement | null = null;
function loadSoil(): Promise<HTMLImageElement> {
  const img = (soil ??= Object.assign(new Image(), { src: "/clay/soil.webp" }));
  return img.complete ? Promise.resolve(img) : new Promise((done) => img.addEventListener("load", () => done(img), { once: true }));
}

export const dig: Game = {
  id: "dig",
  title: "Dino Dig",
  icon: "🦴",
  color: "#8d6e63",
  start(scene) {
    const { root } = scene;
    const next = makeDeck(() => PRIZES, 4);
    let round = 0;
    warmClay(["pick"]);

    function play() {
      const id = ++round;
      const live = () => scene.alive() && id === round;
      const prize = next();
      const prizeEl = h("div", { class: "dig-prize" }, pic(prize));
      const canvas = h("canvas", { class: "dig-dirt", "aria-label": "Dirt. Rub it with your finger to dig." });
      const tool = h("div", { class: "dig-tool", "aria-hidden": "true" }, icon("⛏️"));
      const pit = h("div", { class: "dig-pit" }, prizeEl, canvas, tool);
      const word = h("div", { class: "big-word", "aria-live": "polite" });
      const again = h("button", { class: "go-btn hidden", "aria-label": "Dig again" }, icon("⛏️"), " Again!");
      root.replaceChildren(h("div", { class: "dig-wrap" }, h("div", { class: "dig-frame clay-frame" }, pit), word, again));

      const ctx = canvas.getContext("2d")!;
      let w = 0;
      let hgt = 0;
      const dpr = Math.min(2, window.devicePixelRatio || 1);

      function paintDirt() {
        const r = pit.getBoundingClientRect();
        w = r.width;
        hgt = r.height;
        canvas.width = Math.round(w * dpr);
        canvas.height = Math.round(hgt * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.globalCompositeOperation = "source-over";
        ctx.fillStyle = "#8a5230";
        ctx.fillRect(0, 0, w, hgt);
        // The picture goes on whatever is still there, even if digging has begun.
        void loadSoil().then((img) => {
          if (!live()) return;
          ctx.globalCompositeOperation = "source-atop";
          ctx.drawImage(img, 0, 0, w, hgt);
        });
      }
      paintDirt();

      let digging = false;
      let last: { x: number; y: number } | null = null;
      let strokes = 0;
      let found = false;
      let lastSound = 0;

      // In the dirt's own drawing size (w x hgt), which stays put if the pit is
      // resized by turning the device: the canvas is just shown bigger or smaller.
      const pos = (e: PointerEvent) => {
        const r = canvas.getBoundingClientRect();
        return { x: ((e.clientX - r.left) / r.width) * w, y: ((e.clientY - r.top) / r.height) * hgt };
      };

      function scrape(p: { x: number; y: number }) {
        const radius = Math.max(22, Math.min(w, hgt) * 0.08);
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo((last ?? p).x, (last ?? p).y);
        ctx.lineTo(p.x, p.y);
        // The cut edge of the ground is a little darker, so it looks thick.
        ctx.globalCompositeOperation = "source-atop";
        ctx.strokeStyle = "rgba(51, 25, 13, 0.16)";
        ctx.lineWidth = radius * 2 + 12;
        ctx.stroke();
        ctx.globalCompositeOperation = "destination-out";
        ctx.strokeStyle = "#000";
        ctx.lineWidth = radius * 2;
        ctx.stroke();
        last = p;
        tool.style.transform = `translate(${p.x}px, ${p.y}px)`;
        const now = performance.now();
        if (now - lastSound > 90) {
          sfx.dig();
          lastSound = now;
        }
        if (++strokes % 12 === 0) check();
      }

      function cleared(): number {
        const sw = 40;
        const sh = 40;
        const tmp = document.createElement("canvas");
        tmp.width = sw;
        tmp.height = sh;
        const t = tmp.getContext("2d")!;
        t.drawImage(canvas, 0, 0, sw, sh);
        const data = t.getImageData(0, 0, sw, sh).data;
        let clear = 0;
        // Only count the middle, where the prize is.
        let total = 0;
        for (let y = 6; y < sh - 6; y++) {
          for (let x = 6; x < sw - 6; x++) {
            total++;
            if (data[(y * sw + x) * 4 + 3] < 40) clear++;
          }
        }
        return clear / total;
      }

      async function check() {
        if (found || cleared() < 0.55) return;
        found = true;
        canvas.classList.add("gone");
        tool.classList.add("hidden");
        bounce(prizeEl);
        word.textContent = capitalize(prize.name);
        void reward(prizeEl);
        await speak(line.digFound(prize));
        if (!live()) return;
        again.classList.remove("hidden");
        again.classList.add("pop-in");
      }

      canvas.addEventListener("pointerdown", (e) => {
        if (found) return;
        digging = true;
        last = null;
        canvas.setPointerCapture(e.pointerId);
        tool.classList.add("active");
        scrape(pos(e));
      });
      canvas.addEventListener("pointermove", (e) => {
        if (digging && !found) scrape(pos(e));
      });
      const up = () => {
        digging = false;
        last = null;
        tool.classList.remove("active");
        void check();
      };
      canvas.addEventListener("pointerup", up);
      canvas.addEventListener("pointercancel", up);
      prizeEl.onclick = () => found && void speak(line.tapItem(prize));
      again.onclick = () => {
        sfx.whoosh();
        play();
      };

      void (async () => {
        await wait(200);
        if (live()) await speak(round === 1 ? SAY.digFirst : SAY.digAgain);
      })();
    }

    play();
  },
};
