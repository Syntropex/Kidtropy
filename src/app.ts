import { THEMES, type Theme } from "./data/items";
import { GAMES } from "./games/index";
import type { Game, Scene } from "./games/types";
import { grade, record, resetLearning, setGrade, starsFor } from "./learn/progress";
import { lessonById, lessonsFor, skillById, skillsFor, toolById, toolsFor } from "./learn/registry";
import { runLesson, runPractice, runQuiz } from "./learn/runner";
import { LEARN_SAY } from "./learn/say";
import { GRADES, gradeShown, type Grade } from "./learn/types";
import { sfx, unlockAudio } from "./lib/sfx";
import { cancelListening, micSupported, releaseHold, resetVoice, speak, stopSpeaking, unlockSpeech, voices } from "./lib/speech";
import { canSaveOffline, saveVoice, voiceSaved } from "./lib/offline";
import { progress, resetProgress, saveSettings, settings } from "./lib/store";
import { line, SAY } from "./voice/lines";
import { bounce, h, icon, pic, stickerItems, updateStarCount } from "./lib/ui";



const app = document.getElementById("app")!;
let leave: AbortController | null = null;
let unlocked = false;

function header(opts: { back?: boolean; title?: string; icon?: string } = {}) {
  return h(
    "header",
    { class: "top" },
    opts.back
      ? h("a", { class: "home-btn", href: "#/", "aria-label": "Home", onclick: () => sfx.tap() }, icon("🏠"))
      : h("div", { class: "logo" }, h("img", { class: "logo-word", src: "/clay/wordmark.webp", alt: "Kidtropy", width: "900", height: "160", draggable: "false" })),
    opts.title
      ? h("div", { class: `title${opts.title.length > 13 ? " long" : ""}` }, opts.icon ? icon(opts.icon) : "", h("span", { class: "title-text" }, opts.title))
      : h("div", { class: "spacer" }),
    h("a", { class: "star-count", href: "#/stickers", "aria-label": "My stickers" }, icon("⭐"), h("span", { class: "n" }, String(progress.stars))),
  );
}

// ---------------------------------------------------------------------------
// Screens

function startScreen() {
  const go = () => {
    unlocked = true;
    unlockAudio();
    unlockSpeech();
    sfx.fanfare();
    route();
  };
  app.replaceChildren(
    h(
      "div",
      { class: "start" },
      scenery(),
      h("h1", { class: "start-title" }, h("img", { src: "/clay/wordmark.webp", alt: "Kidtropy", width: "900", height: "160", draggable: "false" })),
      h("button", { class: "play-btn", onclick: go, "aria-label": "Play" }, h("img", { src: "/clay/play.webp", alt: "", draggable: "false" })),
      h("p", { class: "start-note" }, "Turn the sound on! ", icon("🔊")),
      h("div", { class: "start-parade", "aria-hidden": "true" }, ...["🏗️", "🐄", "🚚", "🏎️"].map((g) => icon(g))),
    ),
  );
}

/** The clay world behind the start and home screens. Still; the dinosaur squashes when it is poked. */
function scenery() {
  const dino = h("img", { class: "w-dino", src: "/clay/world-dino.webp", alt: "", draggable: "false" });
  dino.addEventListener("pointerdown", () => {
    if (!unlocked) return;
    dino.classList.remove("poked");
    void dino.offsetWidth;
    dino.classList.add("poked");
    sfx.pop();
  });
  return h(
    "div",
    { class: "world", "aria-hidden": "true" },
    h("i", { class: "w-sun" }),
    h("i", { class: "w-cloud" }),
    h("i", { class: "w-cloud two" }),
    h("i", { class: "w-hills" }),
    dino,
  );
}

function home() {
  const themeRow = h(
    "div",
    { class: "theme-row", role: "group", "aria-label": "What do you like?" },
    h("button", { class: `theme-chip clay-ball${settings.themes.length === 0 ? " on" : ""}`, style: "--c:#5c6bc0", "data-theme": "all", "aria-label": "Everything" }, icon("🌈")),
    ...THEMES.map((t) => h("button", { class: `theme-chip clay-ball${settings.themes.includes(t.id) ? " on" : ""}`, style: `--c:${t.color}`, "data-theme": t.id, "aria-label": t.label }, icon(t.icon))),
  );
  themeRow.addEventListener("click", (e) => {
    const btn = (e.target as HTMLElement).closest<HTMLButtonElement>(".theme-chip");
    if (!btn) return;
    const id = btn.dataset.theme as Theme | "all";
    if (id === "all") settings.themes = [];
    else if (settings.themes.includes(id)) settings.themes = settings.themes.filter((t) => t !== id);
    else settings.themes = [...settings.themes, id];
    saveSettings();
    themeRow.querySelectorAll<HTMLElement>(".theme-chip").forEach((c) => {
      const t = c.dataset.theme;
      c.classList.toggle("on", t === "all" ? settings.themes.length === 0 : settings.themes.includes(t as Theme));
    });
    bounce(btn);
    sfx.tap();
    void speak(id === "all" ? SAY.everything : line.theme(id, settings.themes.includes(id)));
  });

  const g = grade();
  const section = currentSection();
  const gradeRow = h(
    "div",
    { class: "grade-row", role: "group", "aria-label": "Grade" },
    ...GRADES.map((x) =>
      h(
        "button",
        {
          class: `grade-chip clay clay-press${x.id === g ? " on" : ""}`,
          style: `--c:${x.color}`,
          "aria-label": x.label,
          onclick: () => {
            setGrade(x.id);
            sfx.tap();
            void speak(x.say);
            home();
          },
        },
        x.short,
      ),
    ),
  );
  const tabs = h(
    "nav",
    { class: "section-tabs", role: "tablist" },
    ...SECTIONS.map((x) =>
      h(
        "button",
        {
          class: `section-tab clay${x.id === section ? " on" : ""}`,
          style: `--c:${x.color}`,
          role: "tab",
          "aria-selected": String(x.id === section),
          "aria-label": x.label,
          onclick: () => {
            setSection(x.id);
            sfx.tap();
            void speak(x.say);
            home();
          },
        },
        h("span", { class: "tab-icon", "aria-hidden": "true" }, icon(x.icon)),
        h("span", { class: "tab-label" }, x.label),
      ),
    ),
  );

  app.replaceChildren(
    header(),
    h(
      "main",
      { class: "home", style: `--ground-c:${SECTIONS.find((x) => x.id === section)!.color}` },
      scenery(),
      gradeRow,
      tabs,
      // The thick layer of clay the section's things stand on, in the color of its tab.
      h(
        "div",
        { class: "ground" },
        section === "play" ? themeRow : "",
        sectionTiles(section, g),
        h(
          "footer",
          { class: "home-foot" },
          h("button", { class: "grownup-btn clay", "aria-label": "Grown-ups: press and hold" }, icon("🔒"), h("span", {}, "Grown-ups (hold)")),
        ),
      ),
    ),
  );
  holdToOpen(app.querySelector(".grownup-btn")!, () => (location.hash = "#/grownups"));
}

// ---------------------------------------------------------------------------
// Home sections

type Section = "play" | "practice" | "learn" | "tools" | "quiz";
const SECTIONS: { id: Section; label: string; icon: string; color: string; say: string }[] = [
  { id: "play", label: "Play", icon: "🎮", color: "#79cf4f", say: LEARN_SAY.play },
  { id: "practice", label: "Practice", icon: "🎯", color: "#ffc93c", say: LEARN_SAY.practiceSection },
  { id: "learn", label: "Learn", icon: "📚", color: "#b795f0", say: LEARN_SAY.learnSection },
  { id: "tools", label: "Tools", icon: "🧰", color: "#52cabd", say: LEARN_SAY.toolsSection },
  { id: "quiz", label: "Quiz", icon: "✅", color: "#f991b9", say: LEARN_SAY.quizSection },
];
const AREA_COLORS: Record<string, string> = { math: "#67c8fa", reading: "#ff9878", world: "#ffd95a", french: "#9db0ff" };

/** Each game's color as bright clay, light enough for dark letters. Sounds is yellow: its green would sink into the grass. */
const TILE_CLAY: Record<string, string> = {
  sounds: "#ffd84f",
  draw: "#ff8db4",
  music: "#93acff",
  talk: "#c09cf7",
  find: "#ff8d7c",
  count: "#5fc8fa",
  colors: "#e795f2",
  dig: "#e0b48c",
  race: "#ff7f72",
  abc: "#ffb74d",
};

function currentSection(): Section {
  try {
    const s = sessionStorage.getItem("kidtropy.section") as Section | null;
    if (s && SECTIONS.some((x) => x.id === s)) return s;
  } catch {
    /* ignore */
  }
  return "play";
}

function setSection(s: Section) {
  try {
    sessionStorage.setItem("kidtropy.section", s);
  } catch {
    /* ignore */
  }
}

function tile(href: string, title: string, glyph: string, color: string, i: number, extra?: HTMLElement) {
  return h(
    "a",
    { class: `game-tile clay clay-press${i % 2 ? " b" : ""}`, href, style: `--c:${color}`, "aria-label": title, onclick: () => sfx.pop() },
    h("span", { class: "tile-icon", "aria-hidden": "true" }, icon(glyph)),
    h("span", { class: "tile-label" }, title),
    extra ?? "",
  );
}

const AREA_HEADS: { id: string; label: string; icon: string }[] = [
  { id: "math", label: "Math", icon: "🔢" },
  { id: "reading", label: "Reading", icon: "📖" },
  { id: "world", label: "World", icon: "🌎" },
  { id: "french", label: "French", icon: "🥐" },
];

/** Tiles grouped under small subject headings (Math, Reading, French). */
function byArea<T extends { area: string }>(things: T[], make: (t: T, i: number) => HTMLElement): HTMLElement {
  const wrap = h("div", { class: "area-groups" });
  let i = 0;
  for (const a of AREA_HEADS) {
    const mine = things.filter((t) => (a.id === "math" ? t.area === "math" || t.area === "world" : t.area === a.id));
    if (a.id === "world" || !mine.length) continue;
    wrap.append(h("h3", { class: "area-head clay", style: `--c:${AREA_COLORS[a.id]}` }, icon(a.icon), a.label), h("div", { class: "game-grid" }, ...mine.map((t) => make(t, i++))));
  }
  return wrap;
}

function sectionTiles(section: Section, g: Grade): HTMLElement {
  const grid = (...tiles: HTMLElement[]) =>
    tiles.length ? h("div", { class: "game-grid" }, ...tiles) : h("p", { class: "empty-section" }, "Coming soon!");
  switch (section) {
    case "play":
      return grid(...GAMES.map((x, i) => tile(`#/${x.id}`, x.title, x.icon, TILE_CLAY[x.id] ?? x.color, i)));
    case "practice":
      return byArea(skillsFor(g), (s, i) => tile(`#/skill/${s.id}`, s.title, s.icon, AREA_COLORS[s.area], i));
    case "learn":
      return byArea(lessonsFor(g), (l, i) => tile(`#/lesson/${l.id}`, l.title, l.icon, AREA_COLORS[l.area], i));
    case "tools":
      return grid(...toolsFor(g).map((t, i) => tile(`#/tool/${t.id}`, t.title, t.icon, "#ffdf6b", i)));
    case "quiz":
      return byArea(skillsFor(g), (s, i) => {
          // A quiz never taken shows no star slots; once taken, its best score's stars (even none).
          const r = record(s.id);
          const stars = starsFor(r.best);
          const badge = r.quizzes
            ? h("span", { class: "tile-stars", "aria-label": `${stars} stars` }, ...[0, 1, 2].map((k) => h("i", { class: `clay-star${k < stars ? "" : " off"}` })))
            : undefined;
          return tile(`#/quiz/${s.id}`, s.title, s.icon, AREA_COLORS[s.area], i, badge);
        });
  }
}

function holdToOpen(el: HTMLElement, open: () => void) {
  let timer = 0;
  const start = (e: Event) => {
    e.preventDefault();
    el.classList.add("holding");
    timer = window.setTimeout(() => {
      el.classList.remove("holding");
      open();
    }, 2000);
  };
  const stop = () => {
    clearTimeout(timer);
    el.classList.remove("holding");
  };
  el.addEventListener("pointerdown", start);
  el.addEventListener("pointerup", stop);
  el.addEventListener("pointerleave", stop);
  el.addEventListener("pointercancel", stop);
  el.addEventListener("contextmenu", (e) => e.preventDefault());
}

function stickers() {
  const items = stickerItems();
  app.replaceChildren(
    header({ back: true, title: "My Stickers" }),
    h(
      "main",
      { class: "sticker-book" },
      items.length
        ? h(
            "div",
            { class: "sticker-grid clay" },
            ...items.map((i) =>
              h("button", { class: "sticker clay-ball clay-press pop-in", "aria-label": i.name, onclick: (e: Event) => (bounce(e.currentTarget as Element), void speak(line.tapItem(i))) }, pic(i)),
            ),
          )
        : h("div", { class: "empty-book" }, h("div", { class: "big-emoji" }, icon("⭐")), h("p", {}, "Play games to win stars and stickers!")),
    ),
  );
  void speak(items.length ? SAY.stickers : SAY.noStickers);
}

function grownups() {
  const vs = voices();
  const row = (label: string, control: HTMLElement, help?: string) =>
    h("label", { class: "set-row" }, h("span", { class: "set-label" }, label, help ? h("small", {}, help) : false), control);

  const voiceSel = h(
    "select",
    {},
    h("option", { value: "" }, "Kidtropy voice (natural)"),
    h("option", { value: "device", selected: settings.voiceName === "device" }, "This device's voice"),
    ...vs.map((v) => h("option", { value: v.name, selected: v.name === settings.voiceName }, `${v.name} (${v.lang})`)));
  voiceSel.onchange = () => {
    settings.voiceName = voiceSel.value;
    saveSettings();
    resetVoice();
    void speak(SAY.voiceTest);
  };

  const rate = h("input", { type: "range", min: "0.6", max: "1.2", step: "0.05", value: String(settings.rate) });
  rate.onchange = () => {
    settings.rate = Number(rate.value);
    saveSettings();
    void speak(SAY.speedTest);
  };

  const mic = h("input", { type: "checkbox", checked: settings.useMic });
  mic.onchange = () => {
    settings.useMic = mic.checked;
    saveSettings();
  };

  const sfxBox = h("input", { type: "checkbox", checked: settings.sfx });
  sfxBox.onchange = () => {
    settings.sfx = sfxBox.checked;
    saveSettings();
  };

  const choices = h("select", {}, ...[2, 3, 4, 6].map((n) => h("option", { value: String(n), selected: n === settings.choices }, `${n} pictures`)));
  choices.onchange = () => {
    settings.choices = Number(choices.value);
    saveSettings();
  };

  const countMax = h("select", {}, ...[3, 5, 10].map((n) => h("option", { value: String(n), selected: n === settings.countMax }, `Up to ${n}`)));
  countMax.onchange = () => {
    settings.countMax = Number(countMax.value);
    saveSettings();
  };

  // Kidtropy's recorded voice for offline play (the rest of the app saves itself).
  const offlineHelp = h("small", {}, "");
  const offlineBtn = h("button", { class: "set-btn" }, "Save");
  const offlineRow = h("div", { class: "set-row" }, h("span", { class: "set-label" }, "Kidtropy's voice offline", offlineHelp), offlineBtn);
  const showSaved = async () => {
    const { saved, total } = await voiceSaved();
    if (saved >= total) {
      offlineHelp.textContent = "Saved on this device: Kidtropy talks even without internet.";
      offlineBtn.textContent = "Saved ✓";
      offlineBtn.disabled = true;
      offlineBtn.classList.add("done");
    } else {
      offlineHelp.textContent = saved
        ? `${Math.floor((saved / total) * 100)}% saved. About 50 MB in all.`
        : "About 50 MB. Without it, the device's own voice talks when there's no internet.";
    }
  };
  if (canSaveOffline()) {
    void showSaved();
    offlineBtn.onclick = async () => {
      const ctl = new AbortController();
      leave = ctl; // leaving the page stops the download; what was saved stays saved
      offlineBtn.disabled = true;
      offlineBtn.textContent = "Saving…";
      const ok = await saveVoice((saved, total) => (offlineHelp.textContent = `Saving… ${Math.floor((saved / total) * 100)}%`), ctl.signal);
      if (ctl.signal.aborted) return;
      offlineBtn.disabled = false;
      offlineBtn.textContent = "Save";
      if (!ok) offlineHelp.textContent = "Some of it didn't save. Check the internet and tap Save again.";
      else void showSaved();
    };
  } else {
    offlineRow.classList.add("hidden");
  }

  const reset = h("button", { class: "danger" }, "Reset stars, stickers & scores");
  reset.onclick = () => {
    if (confirm("Erase all stars, stickers and quiz scores on this device?")) {
      resetProgress();
      resetLearning();
      updateStarCount();
      grownups();
    }
  };

  const report = h(
    "section",
    { class: "report" },
    h("h2", {}, "Progress"),
    h("p", { class: "report-note" }, "Best and latest quiz scores out of 10, and how many practice answers they got right."),
    ...GRADES.map((gr) =>
      h(
        "details",
        { open: gr.id === grade() },
        h("summary", {}, gr.label),
        h(
          "table",
          {},
          h("tr", {}, h("th", {}, "Skill"), h("th", {}, "Best quiz"), h("th", {}, "Latest"), h("th", {}, "Practice")),
          ...skillsFor(gr.id).map((sk) => {
            const r = record(sk.id);
            const pct = r.quizzes ? Math.round((r.best / 10) * 100) : -1;
            return h(
              "tr",
              {},
              h("td", {}, sk.title),
              h("td", {}, r.quizzes ? h("span", { class: `score ${pct >= 80 ? "good" : pct >= 50 ? "ok" : "low"}` }, `${r.best}/10`) : "—"),
              h("td", {}, r.quizzes ? `${r.last}/10` : "—"),
              h("td", {}, String(r.practiced || "—")),
            );
          }),
        ),
      ),
    ),
  );

  app.replaceChildren(
    header({ back: true, title: "Grown-ups" }),
    h(
      "main",
      { class: "grownups" },
      h(
        "section",
        {},
        h("h2", {}, "Settings"),
        row("Voice", voiceSel),
        row("Talking speed", rate, "For the device voice."),
        row("Use microphone in Talk Time", mic, micSupported() ? "Your browser supports listening." : "This browser can't listen — try Safari on iPhone/iPad or Chrome on Android."),
        row("Sound effects", sfxBox),
        row("Choices in Find It & Colors", choices),
        row("Count It numbers", countMax),
        offlineRow,
        reset,
      ),
      report,
      h(
        "section",
        {},
        h("h2", {}, "Tips"),
        h(
          "ul",
          {},
          h("li", {}, "Tap the theme bubbles on the home screen to pick what your kid loves (trucks, diggers, dinosaurs…). Pick none for everything."),
          h(
            "li",
            {},
            "Install it: in Safari tap Share → Add to Home Screen. It then works full-screen, and offline once it has opened online (all but listening). To keep Kidtropy's own voice offline too, tap Save next to “Kidtropy's voice offline” above.",
          ),
          h("li", {}, "For focused play on iPad/iPhone, turn on Guided Access (Settings → Accessibility)."),
          h("li", {}, "In Talk Time, your kid taps the big microphone, then talks. Kids' voices are hard for computers to hear, so if they said it right and it didn't notice, tap 👍."),
          h("li", {}, "Talking needs microphone permission. On iPhone/iPad it also needs Siri & Dictation turned on (Settings → Siri, and Settings → General → Keyboard → Enable Dictation). Without it, Talk Time still works: say it out loud and tap 👍."),
        ),
      ),
      h(
        "section",
        {},
        h("h2", {}, "Privacy"),
        h(
          "p",
          {},
          "Kidtropy has no accounts, ads, tracking or analytics. Stars and settings are stored only on this device. In Talk Time, the browser's own speech service (Apple or Google) turns what your kid says into text. In Music, the parrot records up to three seconds at a time so it can say them back: the recording is kept only in this device's memory while the parrot's screen is open, and is never saved or sent anywhere.",
        ),
        h("p", {}, "Voice: Kokoro (open source). Pictures: clay models and drawings made for Kidtropy, and Microsoft Fluent Emoji (MIT). Animal and vehicle sounds: Freesound.org recordists (CC0)."),
        h("p", {}, "Free and open source: ", h("a", { href: "https://github.com/syntropex/kidtropy", target: "_blank", rel: "noopener" }, "github.com/syntropex/kidtropy")),
      ),
    ),
  );
}

function playGame(game: Game) {
  const ctl = new AbortController();
  leave = ctl;
  const root = h("main", { class: `game game-${game.id}` });
  app.replaceChildren(header({ back: true, title: game.title, icon: game.icon }), root);
  const cleanup = game.start({ root, signal: ctl.signal, alive: () => !ctl.signal.aborted });
  if (cleanup) ctl.signal.addEventListener("abort", cleanup);
}

function playScene(cls: string, title: string, glyph: string, start: (scene: Scene) => void | (() => void)) {
  const ctl = new AbortController();
  leave = ctl;
  const root = h("main", { class: `game ${cls}` });
  app.replaceChildren(header({ back: true, title, icon: glyph }), root);
  const cleanup = start({ root, signal: ctl.signal, alive: () => !ctl.signal.aborted });
  if (cleanup) ctl.signal.addEventListener("abort", cleanup);
}

/** #/skill/x, #/quiz/x, #/lesson/x, #/tool/x */
function learnRoute(kind: string, id: string): boolean {
  if (kind === "skill" || kind === "quiz") {
    const s = skillById.get(id);
    if (!s || !gradeShown(s.grade)) return false; // parked 1st-grade skills don't open, even from an old link
    if (kind === "skill") playScene("learn", s.title, s.icon, (scene) => void runPractice(scene, s));
    else playScene("learn", s.title, "✅", (scene) => void runQuiz(scene, s, () => route()));
    return true;
  }
  if (kind === "lesson") {
    const l = lessonById.get(id);
    if (!l || !gradeShown(l.grade)) return false;
    playScene("learn", l.title, l.icon, (scene) => void runLesson(scene, l, skillById));
    return true;
  }
  if (kind === "tool") {
    const t = toolById.get(id);
    if (!t || !t.grades.some(gradeShown)) return false;
    playScene(`tool tool-${t.id}`, t.title, t.icon, (scene) => t.start(scene));
    return true;
  }
  return false;
}

// ---------------------------------------------------------------------------
// Router (hash based so it works on any static host)

export function route() {
  leave?.abort();
  leave = null;
  stopSpeaking();
  cancelListening();
  document.querySelectorAll("body > .overlay").forEach((o) => o.remove());
  releaseHold();

  if (!unlocked) return startScreen();
  const id = location.hash.replace(/^#\/?/, "");
  const game = GAMES.find((g) => g.id === id);
  const [kind, sub] = id.split("/");
  document.body.dataset.screen = game || sub ? "game" : id || "home";
  if (sub && learnRoute(kind, sub)) {
    /* learning screen */
  } else if (game) {
    playGame(game);
  } else if (id === "stickers") {
    stickers();
  } else if (id === "grownups") {
    grownups();
  } else {
    // Anything else (an unknown or parked page, like an old 1st-grade link) is the home screen.
    if (id) history.replaceState(null, "", "#/");
    document.body.dataset.screen = "home";
    home();
    if (!sessionStorage.getItem("kidtropy.greeted")) {
      sessionStorage.setItem("kidtropy.greeted", "1");
      void speak(SAY.greet);
    }
  }
  window.scrollTo(0, 0);
}

export function boot() {
  window.addEventListener("hashchange", route);
  route();
}
