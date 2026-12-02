/**
 * Match Up — flip two cards to find the pairs. Each card says its name when it
 * turns over. Starts with 2 pairs and grows to 6 as the kid wins.
 */
import { speak } from "../lib/speech";
import { sfx } from "../lib/sfx";
import type { Item } from "../data/items";
import { bounce, h, icon, makeDeck, pic, pickOne, pool, reward, shuffle, wait, wiggle } from "../lib/ui";
import { line, MATCH_YES, SAY } from "../voice/lines";
import type { Game } from "./types";
import "./match.css";

const LEVELS = [2, 3, 4, 6];

interface Card {
  item: Item;
  el: HTMLButtonElement;
  up: boolean;
  done: boolean;
}

export const match: Game = {
  id: "match",
  title: "Match Up",
  icon: "🧠",
  color: "#00acc1",
  start(scene) {
    const { root } = scene;
    const next = makeDeck(pool, 8);
    const board = h("div", { class: "choice-grid match-board" });
    root.replaceChildren(h("div", { class: "find-wrap" }, board));
    let level = 0;
    let round = 0;
    let said = false;

    async function play() {
      const id = ++round;
      const live = () => scene.alive() && id === round;
      const pairs = LEVELS[Math.min(level, LEVELS.length - 1)];

      // Pictures that look different from each other (no two with the same name).
      const items: Item[] = [];
      while (items.length < pairs) {
        const it = next();
        if (!items.some((x) => x.name === it.name)) items.push(it);
      }
      const cards: Card[] = shuffle([...items, ...items]).map((item) => {
        const el = h(
          "button",
          { class: "m-card pop-in", "aria-label": "Hidden card" },
          h("span", { class: "m-inner" }, h("span", { class: "m-face m-back" }, icon("⭐")), h("span", { class: "m-face m-front" }, pic(item))),
        );
        return { item, el, up: false, done: false };
      });
      cards.forEach((c, i) => (c.el.style.animationDelay = `${i * 60}ms`));
      // Even rows, never an orphan: [portrait columns, landscape columns] by card count.
      const [pc, lc] = ({ 4: [2, 4], 6: [2, 3], 8: [2, 4], 12: [3, 4] } as Record<number, [number, number]>)[cards.length] ?? [3, 4];
      board.style.setProperty("--pc", String(pc));
      board.style.setProperty("--pr", String(cards.length / pc));
      board.style.setProperty("--lc", String(lc));
      board.style.setProperty("--lr", String(cards.length / lc));
      board.replaceChildren(...cards.map((c) => c.el));

      let first: Card | null = null;
      let busy = false;
      let found = 0;

      const flip = (c: Card, up: boolean) => {
        c.up = up;
        c.el.classList.toggle("up", up);
        c.el.setAttribute("aria-label", up ? c.item.name : "Hidden card");
      };

      for (const c of cards) {
        c.el.onclick = async () => {
          if (busy || c.up || c.done || !live()) return;
          sfx.tap();
          flip(c, true);
          if (!first) {
            first = c;
            void speak(line.name(c.item));
            return;
          }
          const a = first;
          first = null;
          busy = true;
          if (a.item === c.item) {
            // A pair!
            a.done = c.done = true;
            found++;
            for (const k of [a, c]) {
              k.el.classList.add("matched");
              bounce(k.el);
            }
            sfx.pop();
            await speak(line.name(c.item));
            if (!live()) return;
            if (found < pairs) {
              void speak(pickOne(MATCH_YES));
              busy = false;
              return;
            }
            // All of them!
            void reward(c.el);
            await wait(500);
            await speak(SAY.matchAll);
            await wait(700);
            level++;
            if (live()) void play();
          } else {
            void speak(line.name(c.item));
            await wait(1100);
            if (!live()) return;
            wiggle(a.el);
            wiggle(c.el);
            await wait(250);
            flip(a, false);
            flip(c, false);
            if (Math.random() < 0.3) void speak(SAY.matchTry);
            busy = false;
          }
        };
      }

      await wait(300);
      if (live() && !said) {
        said = true;
        await speak(SAY.matchIntro);
      }
    }

    void play();
  },
};
