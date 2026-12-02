/**
 * Saving Kidtropy's recorded voice for offline play (Grown-ups page).
 *
 * The service worker (public/sw.js) saves the app, pictures and sounds by
 * itself. The voice clips are about 50 MB, so they are saved only when a grown-up
 * asks, into their own cache, which the service worker reads and keeps across
 * updates. A clip that isn't saved still plays online, and offline the device's
 * own voice says it instead.
 */
import MANIFEST from "../voice/manifest.json";

const VOICE_CACHE = "kidtropy-voice"; // same name as in public/sw.js
const urls = () => (MANIFEST as { clips: string[] }).clips.map((id) => `/voice/${id}.mp3`);

export function canSaveOffline(): boolean {
  return typeof caches !== "undefined" && "serviceWorker" in navigator;
}

/** How many clips are already saved, out of how many. */
export async function voiceSaved(): Promise<{ saved: number; total: number }> {
  const total = urls().length;
  if (!canSaveOffline()) return { saved: 0, total };
  const keys = await (await caches.open(VOICE_CACHE)).keys();
  return { saved: Math.min(keys.length, total), total };
}

/** Save every clip not saved yet, a few at a time. Stops quietly when `signal` aborts. */
export async function saveVoice(onProgress: (saved: number, total: number) => void, signal: AbortSignal): Promise<boolean> {
  const cache = await caches.open(VOICE_CACHE);
  const have = new Set((await cache.keys()).map((r) => new URL(r.url).pathname));
  const all = urls();
  const todo = all.filter((u) => !have.has(u));
  let saved = all.length - todo.length;
  let failed = 0;
  onProgress(saved, all.length);
  const worker = async () => {
    while (todo.length && !signal.aborted) {
      const u = todo.shift()!;
      try {
        const res = await fetch(u, { signal });
        if (!res.ok) throw new Error(String(res.status));
        await cache.put(u, res);
        saved++;
      } catch {
        if (signal.aborted) return;
        failed++;
      }
      onProgress(saved, all.length);
    }
  };
  await Promise.all(Array.from({ length: 6 }, worker));
  return !signal.aborted && failed === 0;
}
