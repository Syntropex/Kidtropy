/**
 * Drawing studio: the bits every mode shares — the crayon palette, the words
 * we say, hand-drawn tool icons, and the art gallery kept on this device.
 */
import { sfx } from "../lib/sfx";
import { speak } from "../lib/speech";
import { h, icon } from "../lib/ui";
import { clayImg } from "./clay-pics";

// ---------------------------------------------------------------------------
// Palette

export interface Crayon {
  id: string;
  /** What we say when it's picked. */
  say: string;
  css: string;
}

export const RAINBOW = "rainbow";

export const PALETTE: Crayon[] = [
  { id: "red", say: "Red!", css: "#e53935" },
  { id: "orange", say: "Orange!", css: "#fb8c00" },
  { id: "yellow", say: "Yellow!", css: "#fdd835" },
  { id: "green", say: "Green!", css: "#43a047" },
  { id: "lightblue", say: "Light blue!", css: "#4fc3f7" },
  { id: "blue", say: "Blue!", css: "#1e63d6" },
  { id: "purple", say: "Purple!", css: "#8e24aa" },
  { id: "pink", say: "Pink!", css: "#f06292" },
  { id: "brown", say: "Brown!", css: "#8d5a2b" },
  { id: "gray", say: "Gray!", css: "#9e9e9e" },
  { id: "black", say: "Black!", css: "#2f2f38" },
  { id: "white", say: "White!", css: "#ffffff" },
  { id: RAINBOW, say: "Rainbow!", css: RAINBOW },
];

/** A fresh bright color for the 🌈 crayon (never too close to the last one). */
let lastHue = Math.random() * 360;
export function brightColor(): string {
  lastHue = (lastHue + 70 + Math.random() * 150) % 360;
  const l = 52 + Math.random() * 10;
  return hslHex(lastHue, 88, l);
}

export function hslHex(hh: number, s: number, l: number): string {
  s /= 100;
  l /= 100;
  const k = (n: number) => (n + hh / 30) % 12;
  const a = s * Math.min(l, 1 - l);
  const f = (n: number) => l - a * Math.max(-1, Math.min(k(n) - 3, Math.min(9 - k(n), 1)));
  const x = (v: number) => Math.round(v * 255).toString(16).padStart(2, "0");
  return `#${x(f(0))}${x(f(8))}${x(f(4))}`;
}

/** Darker shade of a #rrggbb color (for crayon wrappers). */
export function shade(hex: string, k: number): string {
  const n = parseInt(hex.slice(1), 16);
  const c = (v: number) => Math.max(0, Math.min(255, Math.round(v * k)));
  const r = c((n >> 16) & 255);
  const g = c((n >> 8) & 255);
  const b = c(n & 255);
  return `#${((r << 16) | (g << 8) | b).toString(16).padStart(6, "0")}`;
}

// ---------------------------------------------------------------------------
// Words (every sentence must be listed in SAY so it can be pre-recorded)

export const SAY = {
  hello: "Let's draw!",
  pickPage: "Pick a picture to color!",
  tapToColor: "Tap a part to color it!",
  free: "Draw anything you like!",
  gallery: "Here is all your art!",
  galleryEmpty: "No pictures yet. Let's make one!",
  saved: "I put it in your art gallery.",
  newPage: "A fresh new page!",
  askNew: "Start a new page?",
  askDelete: "Throw this picture away?",
  more: "Color some more first!",
  drawMore: "Draw some more first!",
  stamps: "Stamps! Tap the page to stamp.",
  crayon: "Crayon!",
  marker: "Marker!",
  rainbowBrush: "Rainbow brush!",
  sparkle: "Sparkles!",
  eraser: "Eraser!",
  neon: "Glow brush!",
  trail: "Stamp trail! Drag to make a line of pictures.",
  mirror: "Mirror magic!",
  pickScene: "Pick a picture to draw on!",
  thin: "Thin!",
  fat: "Fat!",
};

export const PRAISE = [
  "Beautiful!",
  "What a great picture!",
  "I love your colors!",
  "You're a real artist!",
  "Wow, so colorful!",
  "That looks amazing!",
];

// ---------------------------------------------------------------------------
// Little UI helpers

/** addEventListener that goes away when the game is left. */
export function on(target: EventTarget, type: string, fn: (e: any) => void, signal: AbortSignal, opts: AddEventListenerOptions = {}) {
  target.addEventListener(type, fn, { ...opts, signal });
}

/** Inline SVG icon element from markup. */
export function svgIcon(markup: string, cls = ""): HTMLElement {
  return h("span", { class: `d-svg ${cls}`, html: markup, "aria-hidden": "true" });
}

/** A big round studio button (≥ 64px) with a picture on it. */
export function dBtn(face: Node, label: string, onclick: (e: MouseEvent) => void, cls = ""): HTMLButtonElement {
  const b = h("button", { class: `d-btn clay-ball clay-press ${cls}`, "aria-label": label, title: label }, face);
  b.addEventListener("click", (e) => {
    sfx.tap();
    onclick(e);
  });
  return b;
}

export const fluent = (glyph: string) => icon(glyph);

/**
 * "Are you sure?" for little hands: a big picture of what will happen, a
 * green ✅ and a red ❌. Tapping outside is the same as ❌.
 */
export function confirmBox(o: { say: string; face: Node; yes: () => void; signal: AbortSignal; danger?: boolean }) {
  const close = () => {
    overlay.classList.add("leaving");
    setTimeout(() => overlay.remove(), 250);
  };
  const yes = dBtn(fluent("✅"), "Yes", () => {
    close();
    o.yes();
  }, "d-yes");
  const no = dBtn(svgIcon(ICONS.no), "No", close, "d-no");
  const card = h("div", { class: `d-confirm clay ${o.danger ? "danger" : ""}`, role: "dialog", "aria-label": o.say }, h("div", { class: "d-confirm-face" }, o.face), h("div", { class: "d-confirm-row" }, no, yes));
  const overlay = h("div", { class: "overlay d-overlay" }, card);
  overlay.addEventListener("click", (e) => {
    if (e.target === overlay) close();
  });
  o.signal.addEventListener("abort", () => overlay.remove());
  document.body.append(overlay);
  void speak(o.say);
}

/** The clay crayon used in the palette (and as the crayon brush icon). */
export function crayonSvg(css: string): string {
  return clayImg(`wax_${PALETTE.find((c) => c.css === css)?.id ?? "red"}`);
}

export const ICONS = {
  crayons: clayImg("waxbox"),
  undo: clayImg("undo"),
  trash: clayImg("trash"),
  frame: clayImg("frame"),
  share: clayImg("share"),
  newPage: clayImg("newpage"),
  no: clayImg("cross"),
  /** The marker, in the color it draws with (--c). */
  marker: `<span class="d-marker">${clayImg("marker")}<i></i></span>`,
  rainbowBrush: clayImg("rainbow"),
  sparkle: clayImg("sparkle"),
  eraser: clayImg("eraser"),
  stamp: clayImg("stamp"),
  neon: clayImg("neon"),
  trail: clayImg("trail"),
  mirror: clayImg("butterfly"),
  scene: clayImg("scene"),
  /** Balls of clay in the color it draws with. */
  dotSmall: `<i class="d-dot small"></i>`,
  dotBig: `<i class="d-dot"></i>`,
  squiggle: clayImg("squiggle"),
};

// ---------------------------------------------------------------------------
// Storage (this device only; everything wrapped in try/catch)

export type Fills = Record<number, string>;

export interface ColorEntry {
  id: string;
  t: number;
  kind: "color";
  page: string;
  /** Number of regions the page had (so changed art doesn't mis-paint). */
  n: number;
  fills: Fills;
}

export interface FreeEntry {
  id: string;
  t: number;
  kind: "free";
  img: string;
  w: number;
  h: number;
  /** The background it was drawn on. */
  bg?: string;
}

export type Entry = ColorEntry | FreeEntry;

const K_GALLERY = "kidtropy.draw.gallery";
const K_PAGES = "kidtropy.draw.pages";
const K_FREE = "kidtropy.draw.free";

export const MAX_FREE = 12;
const MAX_COLOR = 40;

function read<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch {
    return fallback;
  }
}

function write(key: string, value: unknown): boolean {
  try {
    localStorage.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}

function remove(key: string) {
  try {
    localStorage.removeItem(key);
  } catch {
    /* ignore */
  }
}

export const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);

export function gallery(): Entry[] {
  const list = read<Entry[]>(K_GALLERY, []);
  return Array.isArray(list) ? list.filter((e) => e && (e.kind === "color" || e.kind === "free")).sort((a, b) => b.t - a.t) : [];
}

/** Save (or update) a picture. Keeps the newest ones and frees space if the device is full. */
export function putEntry(entry: Entry): boolean {
  let list = gallery().filter((e) => e.id !== entry.id);
  list.unshift(entry);
  let free = 0;
  let col = 0;
  list = list.filter((e) => (e.kind === "free" ? ++free <= MAX_FREE : ++col <= MAX_COLOR));
  // Out of room? Drop the oldest drawings until it fits.
  while (!write(K_GALLERY, list)) {
    const i = list.map((e) => e.kind).lastIndexOf("free");
    if (i <= 0) return false;
    list.splice(i, 1);
  }
  return true;
}

export function deleteEntry(id: string) {
  write(
    K_GALLERY,
    gallery().filter((e) => e.id !== id),
  );
}

/** Coloring pages in progress, by page id. */
export interface PageDraft {
  fills: Fills;
  n: number;
  /** The gallery picture this continues, if any. */
  entry?: string;
  /** Fills changed since it was last saved to the gallery. */
  dirty: number;
}

export function pageDrafts(): Record<string, PageDraft> {
  const d = read<Record<string, PageDraft>>(K_PAGES, {});
  return d && typeof d === "object" ? d : {};
}

export function putPageDraft(page: string, draft: PageDraft | null) {
  const all = pageDrafts();
  if (draft) all[page] = draft;
  else delete all[page];
  write(K_PAGES, all);
}

/** The free drawing in progress. */
export interface FreeDraft {
  /** The ink layer (PNG with see-through paper), or the whole picture when `flat`. */
  img: string;
  w: number;
  h: number;
  entry?: string;
  dirty: number;
  /** false: img is only the ink; anything else (older drafts too): the whole picture. */
  flat?: boolean;
  bg?: string;
}

export function freeDraft(): FreeDraft | null {
  const d = read<FreeDraft | null>(K_FREE, null);
  return d && typeof d.img === "string" && d.w > 0 && d.h > 0 ? d : null;
}

export function putFreeDraft(d: FreeDraft | null): boolean {
  if (!d) {
    remove(K_FREE);
    return true;
  }
  return write(K_FREE, d);
}

// ---------------------------------------------------------------------------
// Pictures out (share / download)

export function blobFromCanvas(c: HTMLCanvasElement, type = "image/png", q?: number): Promise<Blob | null> {
  return new Promise((res) => {
    try {
      c.toBlob((b) => res(b), type, q);
    } catch {
      res(null);
    }
  });
}

export function loadImage(src: string): Promise<HTMLImageElement | null> {
  return new Promise((res) => {
    const img = new Image();
    img.decoding = "async";
    img.onload = () => res(img);
    img.onerror = () => res(null);
    img.src = src;
  });
}

/** Share a picture (iPad/iPhone share sheet) or download it as a PNG. */
export async function shareOrDownload(blob: Blob, name = "kidtropy-art.png") {
  const file = typeof File !== "undefined" ? new File([blob], name, { type: blob.type }) : null;
  const nav = navigator as Navigator & { canShare?: (d: unknown) => boolean };
  if (file && nav.share && nav.canShare?.({ files: [file] })) {
    try {
      await nav.share({ files: [file], title: "My Kidtropy art" });
      return;
    } catch (e) {
      if ((e as Error)?.name === "AbortError") return;
    }
  }
  const url = URL.createObjectURL(blob);
  const a = h("a", { href: url, download: name, style: "display:none" });
  document.body.append(a);
  a.click();
  setTimeout(() => {
    a.remove();
    URL.revokeObjectURL(url);
  }, 2000);
}

/** Speech lines for this module. */
export function sharedLines(): string[] {
  return [...PALETTE.map((c) => c.say), ...Object.values(SAY), ...PRAISE];
}
