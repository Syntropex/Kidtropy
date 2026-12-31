import { existsSync, readdirSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { abcItems, ABC_WORDS } from "../src/data/abc";
import { byId, ITEMS } from "../src/data/items";
import CLAY from "../src/data/clay.json";
import CLAY_ITEMS from "../src/data/clay-items.json";
import PICS from "../src/data/pics.json";
import MANIFEST from "../src/voice/manifest.json";
import SOUNDS from "../src/voice/sounds.json";
import { clipId, line, splitLine } from "../src/voice/lines";
import { COLORS } from "../src/games/colors";
import { PALETTE } from "../src/games/draw-shared";
import { everySentence } from "../src/voice/all-lines";

const root = new URL("..", import.meta.url).pathname;

describe("voice clips", () => {
  const clips = new Set(MANIFEST.clips);
  const sentences = everySentence();

  it("every sentence the app says has a recorded clip (run `npm run voice`)", () => {
    const missing = sentences.filter((s) => !clips.has(clipId(s)));
    expect(missing).toEqual([]);
  });

  it("every clip in the manifest exists on disk", () => {
    const gone = MANIFEST.clips.filter((id) => !existsSync(`${root}public/voice/${id}.mp3`));
    expect(gone).toEqual([]);
  });

  it("splits lines into sentences and sounds", () => {
    expect(splitLine("Yes! It's a cow! [[snd:cow]] Cows give us milk.")).toEqual([
      { say: "Yes!" },
      { say: "It's a cow!" },
      { snd: "cow" },
      { say: "Cows give us milk." },
    ]);
  });

  it("uses the real sound when there is one", () => {
    const cow = ITEMS.find((i) => i.id === "cow")!;
    expect(line.saysWhat(cow)).toContain("[[snd:cow]]");
  });
});

describe("sounds and pictures", () => {
  it("every listed sound file exists", () => {
    for (const id of SOUNDS) expect(existsSync(`${root}public/sounds/${id}.mp3`), id).toBe(true);
  });

  it("every picture file exists", () => {
    for (const id of Object.values(PICS as Record<string, string>)) expect(existsSync(`${root}public/pics/${id}.webp`), id).toBe(true);
  });

  it("every clay picture exists, and stands for something in the catalog", () => {
    for (const id of [...Object.values(CLAY as Record<string, string>), ...Object.values(CLAY_ITEMS as Record<string, string>)]) expect(existsSync(`${root}public/clay/${id}.webp`), id).toBe(true);
    for (const id of Object.keys(CLAY_ITEMS)) expect(byId.has(id), id).toBe(true);
    // The games name theirs in the code: clayImg("drum").
    const dir = `${root}src/games/`;
    for (const f of readdirSync(dir).filter((x) => x.endsWith(".ts"))) {
      for (const m of readFileSync(dir + f, "utf8").matchAll(/clayImg\("([\w-]+)"/g)) expect(existsSync(`${root}public/clay/${m[1]}.webp`), `${m[1]} in ${f}`).toBe(true);
    }
    for (const c of COLORS) for (const v of ["car", "truck", "race"]) expect(existsSync(`${root}public/clay/${v}_${c.name}.webp`), `${v}_${c.name}`).toBe(true);
    for (const c of PALETTE) expect(existsSync(`${root}public/clay/wax_${c.id}.webp`), `wax_${c.id}`).toBe(true);
  });

  it("ABC words exist and start with their letter", () => {
    for (const L of Object.keys(ABC_WORDS)) {
      for (const item of abcItems(L)) expect(item.name.charAt(0).toUpperCase(), item.name).toBe(L);
    }
  });
});
