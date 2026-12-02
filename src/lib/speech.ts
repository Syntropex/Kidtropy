/**
 * Talking and listening, built on the browser's Web Speech API.
 *
 * - speak(): plays the pre-recorded natural voice clips (public/voice/, made
 *   with the open-source Kokoro voice, see scripts/voice/) and real sounds
 *   (public/sounds/). Any sentence without a clip falls back to the device's
 *   built-in text-to-speech.
 * - listen(): speech recognition. Works in Safari on iPhone/iPad (iOS 14.5+)
 *   and Chrome on Android/desktop. Not in Firefox. Always have a fallback.
 *
 * Privacy note for grown-ups: the browser (Apple / Google) may send the audio
 * to its own servers to turn it into text. Kidtropy itself never records or
 * uploads anything.
 */
import MANIFEST from "../voice/manifest.json";
import { clipId, splitLine } from "../voice/lines";
import { loadBuffer, playBuffer, stopBuffer } from "./audio";
import { settings } from "./store";

const CLIPS = new Set<string>((MANIFEST as { clips: string[] }).clips);

const synth: SpeechSynthesis | undefined = typeof speechSynthesis !== "undefined" ? speechSynthesis : undefined;

let cachedVoice: SpeechSynthesisVoice | null | undefined;

const PREFERRED = [
  // Downloadable high-quality iOS/macOS voices first.
  "Ava (Premium)",
  "Zoe (Premium)",
  "Ava (Enhanced)",
  "Zoe (Enhanced)",
  "Samantha (Enhanced)",
  "Samantha", // iOS / macOS default US voice
  "Google US English",
  "Microsoft Aria Online (Natural) - English (United States)",
  "Microsoft Jenny Online (Natural) - English (United States)",
  "Karen",
  "Moira",
  "Tessa",
  "Daniel",
];

export function voices(): SpeechSynthesisVoice[] {
  return (synth?.getVoices() ?? []).filter((v) => v.lang.toLowerCase().startsWith("en"));
}

function pickVoice(): SpeechSynthesisVoice | null {
  if (cachedVoice !== undefined) return cachedVoice;
  const all = voices();
  if (!all.length) return null; // not loaded yet; try again next time
  const chosen =
    (settings.voiceName && all.find((v) => v.name === settings.voiceName)) ||
    PREFERRED.map((n) => all.find((v) => v.name === n)).find(Boolean) ||
    all.find((v) => v.lang === "en-US" && v.localService) ||
    all.find((v) => v.lang === "en-US") ||
    all[0];
  cachedVoice = chosen ?? null;
  return cachedVoice;
}

export function resetVoice() {
  cachedVoice = undefined;
}

synth?.addEventListener?.("voiceschanged", () => resetVoice());

/** True when the grown-up picked the Kidtropy (recorded) voice. */
export function usingClips() {
  return !settings.voiceName && CLIPS.size > 0;
}

let speakId = 0;

// ---- Holding and quiet ------------------------------------------------------
// A celebration that takes the screen (the sticker popup) holds speech: anything
// else waits until it closes, so the next question never talks over it.

let hold: Promise<void> | null = null;
/** Bumped by each speak() that waits and by stopSpeaking(), so only the latest waiter speaks. */
let waitGen = 0;
let releaseFn: (() => void) | null = null;

/** Hold every other speak() until release() (or releaseHold()) is called. */
export function holdSpeech(): () => void {
  releaseHold();
  hold = new Promise<void>((r) => (releaseFn = r));
  return releaseHold;
}

/** Let held speech go (also called when the child leaves the screen). */
export function releaseHold() {
  releaseFn?.();
  hold = null;
  releaseFn = null;
}

let talking = 0;
let quietWaiters: (() => void)[] = [];

/** Resolves once nothing is being said. */
export function whenQuiet(): Promise<void> {
  if (talking === 0) return Promise.resolve();
  return new Promise((r) => quietWaiters.push(r));
}

/**
 * Say something. Resolves when finished (or interrupted by the next speak()).
 * `[[snd:id]]` in the text plays a real recorded sound at that point.
 * `held: true` speaks even while speech is held (the thing holding it).
 */
export async function speak(text: string, opts: { rate?: number; pitch?: number; interrupt?: boolean; held?: boolean } = {}): Promise<void> {
  if (hold && !opts.held) {
    const myTurn = ++waitGen;
    await hold;
    if (myTurn !== waitGen) return; // something newer was asked for, or speech was stopped
  }
  talking++;
  try {
    await say(text, opts);
  } finally {
    talking--;
    if (talking === 0) {
      const w = quietWaiters;
      quietWaiters = [];
      w.forEach((r) => r());
    }
  }
}

async function say(text: string, opts: { rate?: number; pitch?: number; interrupt?: boolean }): Promise<void> {
  if (opts.interrupt !== false) stopSpeaking();
  const id = ++speakId;
  const parts = splitLine(text);
  const clips = usingClips();
  // Start every download at once so sentences play back to back.
  const loads = parts.map((p) => {
    if ("snd" in p) return loadBuffer(`/sounds/${p.snd}.mp3`);
    if ("fr" in p) {
      const fid = clipId(`fr:${p.fr}`);
      return CLIPS.has(fid) ? loadBuffer(`/voice/${fid}.mp3`) : Promise.resolve(null);
    }
    const cid = clipId(p.say);
    return clips && CLIPS.has(cid) ? loadBuffer(`/voice/${cid}.mp3`) : Promise.resolve(null);
  });
  for (let i = 0; i < parts.length; i++) {
    const buf = await loads[i];
    if (id !== speakId) return;
    const p = parts[i];
    if (buf) await playBuffer(buf, "snd" in p ? 0.8 : 1);
    else if ("say" in p) await deviceSpeak(p.say, opts);
    else if ("fr" in p) await deviceSpeak(p.fr, opts, "fr");
    if (id !== speakId) return;
  }
}

/** Speak with the device's own text-to-speech voice. */
function deviceSpeak(text: string, opts: { rate?: number; pitch?: number }, lang: "en" | "fr" = "en"): Promise<void> {
  if (!synth) return Promise.resolve();
  return new Promise((resolve) => {
    const u = new SpeechSynthesisUtterance(text);
    const v = lang === "fr" ? (synth.getVoices().find((x) => x.lang.toLowerCase().startsWith("fr")) ?? null) : pickVoice();
    if (v) u.voice = v;
    u.lang = v?.lang ?? (lang === "fr" ? "fr-FR" : "en-US");
    u.rate = (opts.rate ?? 1) * settings.rate;
    u.pitch = opts.pitch ?? 1.1;
    let done = false;
    const finish = () => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      resolve();
    };
    u.onend = finish;
    u.onerror = finish;
    // Safari sometimes forgets to fire `end`; don't let the game get stuck.
    const timer = setTimeout(finish, 1500 + text.length * 110 / u.rate);
    synth.speak(u);
    // Chrome bug: long-idle synth can get "paused".
    if (synth.paused) synth.resume();
  });
}

export function stopSpeaking() {
  speakId++;
  waitGen++;
  stopBuffer();
  synth?.cancel();
}

/** Must be called from a tap so iOS lets us talk later. */
export function unlockSpeech() {
  if (!synth) return;
  const u = new SpeechSynthesisUtterance(" ");
  u.volume = 0;
  synth.speak(u);
}

// ---------------------------------------------------------------------------
// Listening

type Recognition = {
  lang: string;
  interimResults: boolean;
  maxAlternatives: number;
  continuous: boolean;
  start(): void;
  stop(): void;
  abort(): void;
  onresult: ((e: any) => void) | null;
  onerror: ((e: any) => void) | null;
  onend: (() => void) | null;
  onspeechstart?: (() => void) | null;
};

const RecognitionCtor: (new () => Recognition) | undefined =
  typeof window !== "undefined" ? (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition : undefined;

export function canListen(): boolean {
  return !!RecognitionCtor && settings.useMic && micBlocked === false;
}

export function micSupported(): boolean {
  return !!RecognitionCtor;
}

let micBlocked = false;
let active: Recognition | null = null;

export interface ListenResult {
  /** Everything the recognizer thought it might have heard, best first. */
  alternatives: string[];
  /** Why we stopped: "result" | "silence" | "blocked" | "error" | "cancelled" */
  reason: "result" | "silence" | "blocked" | "error" | "cancelled";
}

/**
 * Listen for one short phrase.
 * `onHeard` fires with interim guesses so callers can react early.
 */
export function listen(opts: { timeoutMs?: number; onHeard?: (alts: string[]) => boolean | void } = {}): Promise<ListenResult> {
  if (!RecognitionCtor) return Promise.resolve({ alternatives: [], reason: "error" });
  cancelListening();
  return new Promise((resolve) => {
    const rec = new RecognitionCtor!();
    active = rec;
    rec.lang = "en-US";
    rec.interimResults = true;
    rec.maxAlternatives = 5;
    // Keep listening through little pauses; we stop as soon as we hear a match or time runs out.
    rec.continuous = true;
    const heard: string[] = [];
    let reason: ListenResult["reason"] = "silence";
    let settled = false;

    const finish = () => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      if (active === rec) active = null;
      resolve({ alternatives: [...new Set(heard)], reason: heard.length ? "result" : reason });
    };

    rec.onresult = (e: any) => {
      const alts: string[] = [];
      for (let i = e.resultIndex ?? 0; i < e.results.length; i++) {
        const res = e.results[i];
        for (let j = 0; j < res.length; j++) alts.push(String(res[j].transcript));
      }
      heard.push(...alts);
      if (opts.onHeard?.(alts) === true) {
        // Caller is happy already.
        try {
          rec.stop();
        } catch {
          /* ignore */
        }
        finish();
      }
    };
    rec.onerror = (e: any) => {
      if (e?.error === "not-allowed" || e?.error === "service-not-allowed") {
        micBlocked = true;
        reason = "blocked";
      } else if (e?.error === "aborted") {
        reason = "cancelled";
      } else if (e?.error === "no-speech") {
        reason = "silence";
      } else {
        reason = "error";
      }
    };
    rec.onend = finish;
    const timer = setTimeout(() => {
      try {
        rec.stop();
      } catch {
        /* ignore */
      }
      setTimeout(finish, 600);
    }, opts.timeoutMs ?? 6000);
    try {
      rec.start();
    } catch {
      reason = "error";
      finish();
    }
  });
}

export function cancelListening() {
  if (active) {
    try {
      active.abort();
    } catch {
      /* ignore */
    }
    active = null;
  }
}
