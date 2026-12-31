/**
 * The pictures of the Music game: clay (scripts/clay/shapes.py), as markup.
 */
import { clayImg } from "./clay-pics";

const O = "#33190d";

export const BAR_COLORS = ["#ef5350", "#ff9800", "#ffd600", "#66bb6a", "#26c6da", "#42a5f5", "#7e57c2", "#ec407a"];

export const MUSIC_ART = {
  xylophone: clayImg("xylophone"),
  drum: clayImg("drum"),
  kick: clayImg("kick"),
  hat: clayImg("hat"),
  tom: clayImg("tom"),
  clap: clayImg("clap"),
  crash: clayImg("crash"),
  songs: clayImg("songs"),
  piano: clayImg("piano"),
  musicbox: clayImg("musicbox"),
  steeldrum: clayImg("steeldrum"),
  /** The lower beak is a piece of its own, over the bird, so it can open. */
  parrot: `<span class="mx-bird">${clayImg("beak", "beak-bottom")}${clayImg("parrot")}</span>`,
  grid: clayImg("grid"),
  disco: clayImg("disco"),
  bridge: clayImg("bridge"),
  spider: clayImg("spider"),
  clear: clayImg("eraser"),
  play: clayImg("go"),
  pause: clayImg("pause"),
  stop: clayImg("stop"),
};

/** Little floating notes, filled with a bar's color. */
export const noteArt = (color: string, beamed: boolean) =>
  beamed
    ? `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80" stroke="${O}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round">` +
      `<path d="M26 60 V14 L68 6 V52" fill="none" stroke-width="7"/><path d="M26 14 L68 6 V18 L26 26 z" fill="${O}"/>` +
      `<ellipse cx="17" cy="62" rx="12" ry="9" transform="rotate(-22 17 62)" fill="${color}"/>` +
      `<ellipse cx="59" cy="54" rx="12" ry="9" transform="rotate(-22 59 54)" fill="${color}"/></svg>`
    : `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80" stroke="${O}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round">` +
      `<path d="M40 62 V8 C46 20 64 22 60 42" fill="none" stroke-width="7"/>` +
      `<ellipse cx="30" cy="63" rx="13" ry="10" transform="rotate(-22 30 63)" fill="${color}"/></svg>`;

export type MusicArt = keyof typeof MUSIC_ART;
