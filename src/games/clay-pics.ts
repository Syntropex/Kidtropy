/**
 * Clay pictures for the games, from public/clay/ (modelled by scripts/clay/shapes.py).
 * icon() and pic() in src/lib/ui.ts already use them for emoji and catalog items;
 * this is for the places that take markup, and for the little loose pieces.
 */

/** Markup for one clay picture. It fills the box it is put in. */
export const clayImg = (name: string, cls = "") => `<img class="cl ${cls}" src="/clay/${name}.webp" alt="" draggable="false" decoding="async">`;

/** Fetch pictures before they are needed, so nothing pops in late. */
export function warmClay(names: string[]) {
  for (const n of names) new Image().src = `/clay/${n}.webp`;
}
