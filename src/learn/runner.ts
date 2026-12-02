/**
 * Runs skills (as endless practice or a 10-question quiz) and lessons.
 */
import type { Scene } from "../games/types";
import { sfx } from "../lib/sfx";
import { speak } from "../lib/speech";
import { bounce, choiceGrid, confetti, h, icon, pickOne, reward, wait, wiggle } from "../lib/ui";
import { noteQuiz, notePractice, QUIZ_LENGTH, starsFor } from "./progress";
import { LEARN_SAY, PRAISE, quizScore } from "./say";
import type { Lesson, Question, Skill } from "./types";

type Mode = "practice" | "quiz";

/** The right answer's label, to tell two questions apart when the prompt is the same ("How many cars?"). */
const answerOf = (q: Question) => q.choices.find((c) => c.correct)?.label;

/** Avoid asking the same question (same prompt and same answer) twice in a row. */
function fresh(make: () => Question, last?: Question): Question {
  let q = make();
  for (let i = 0; i < 8 && last && q.prompt === last.prompt && answerOf(q) === answerOf(last); i++) q = make();
  return q;
}

/**
 * Ask one question inside `host`. Resolves true if answered right the first time.
 * In practice mode, wrong answers wiggle and the child tries again.
 * In quiz mode, a wrong answer shows the right one and moves on.
 */
export function ask(scene: Scene, host: HTMLElement, q: Question, mode: Mode, skillId?: string, preface = ""): Promise<boolean> {
  return new Promise((resolve) => {
    const n = q.choices.length;
    // Once answered, the 🔊 button stays quiet so it can't cut the praise short.
    const prompt = h("button", { class: "prompt-btn", "aria-label": "Hear it again", onclick: () => !done && speak(q.prompt) }, icon("🔊"));
    const grid = h("div", { class: `choice-grid q-${q.style ?? "pics"}` });
    choiceGrid(grid, n);
    let firstTry = true;
    let done = false;

    const buttons = q.choices.map((c) => {
      const content = c.view();
      const b = h("button", { class: "choice pop-in", "aria-label": c.label }, content);
      b.onclick = async () => {
        if (done || !scene.alive()) return;
        if (c.correct) {
          done = true;
          bounce(b);
          b.classList.add("right");
          grid.querySelectorAll(".choice").forEach((x) => x !== b && x.classList.add("fade"));
          let celebrated: Promise<void> = Promise.resolve();
          if (mode === "practice") {
            celebrated = reward(b); // a sticker, if due, pops up after the praise
            if (skillId) notePractice(skillId);
          } else {
            sfx.correct();
            confetti(18, center(b));
          }
          await speak(`${pickOne(PRAISE)} ${q.praise ?? ""}`);
          await celebrated;
          if (scene.alive()) resolve(firstTry);
        } else if (mode === "practice") {
          firstTry = false;
          wiggle(b);
          b.classList.add("tried");
          await speak(`${c.say ?? ""} ${q.hint ?? q.prompt}`);
        } else {
          done = true;
          firstTry = false;
          sfx.tap();
          b.classList.add("tried");
          const right = buttons[q.choices.findIndex((x) => x.correct)];
          right?.classList.add("right");
          grid.querySelectorAll(".choice").forEach((x) => x !== right && x !== b && x.classList.add("fade"));
          await speak(`${LEARN_SAY.itWasThis} ${q.praise ?? ""}`);
          if (scene.alive()) resolve(false);
        }
      };
      return b;
    });
    grid.append(...buttons);
    const area = h("div", { class: "q-choices" }, grid);
    host.replaceChildren(h("div", { class: "q-wrap" }, prompt, q.show ? h("div", { class: "q-show" }, q.show()) : "", area));
    fitChoices(area, grid);
    void speak(`${preface} ${q.prompt}`);
  });
}

/**
 * Size the answer buttons to the room left in `area`: as big as fits, up to 300px.
 * Re-fits when the room changes (rotating the device) and stops once the question is gone.
 */
function fitChoices(area: HTMLElement, grid: HTMLElement) {
  const fit = () => {
    if (!area.isConnected) return ro?.disconnect();
    const cs = getComputedStyle(grid);
    const cols = Number(cs.getPropertyValue("--cols")) || 2;
    const rows = Number(cs.getPropertyValue("--rows")) || 1;
    const gap = parseFloat(cs.columnGap) || 12;
    const box = area.getBoundingClientRect();
    const w = box.width - 2; // a little slack so rounding never wraps a row
    const hgt = box.height - 10; // room for the buttons' shadow
    if (w <= 0 || hgt <= 0) return;
    const cell = Math.max(64, Math.min((w - (cols - 1) * gap) / cols, (hgt - (rows - 1) * gap) / rows, 300));
    grid.style.setProperty("--cell", `${Math.floor(cell)}px`);
  };
  const ro = typeof ResizeObserver === "function" ? new ResizeObserver(fit) : null;
  ro?.observe(area);
  fit();
}

function center(el: Element) {
  const r = el.getBoundingClientRect();
  return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
}

export async function runPractice(scene: Scene, skill: Skill) {
  const host = h("div", { class: "q-host" });
  scene.root.replaceChildren(host);
  let last: Question | undefined;
  let preface = skill.intro;
  while (scene.alive()) {
    const q = fresh(() => skill.make(), last);
    last = q;
    await ask(scene, host, q, "practice", skill.id, preface);
    preface = "";
    await wait(500);
  }
}

export async function runQuiz(scene: Scene, skill: Skill, again: () => void) {
  const dots = h("div", { class: "quiz-dots", "aria-hidden": "true" }, ...Array.from({ length: QUIZ_LENGTH }, () => h("i")));
  const host = h("div", { class: "q-host" });
  scene.root.replaceChildren(h("div", { class: "quiz-wrap" }, dots, host));
  let score = 0;
  let last: Question | undefined;
  for (let i = 0; i < QUIZ_LENGTH && scene.alive(); i++) {
    dots.children[i]?.classList.add("now");
    const q = fresh(() => skill.make(), last);
    last = q;
    const ok = await ask(scene, host, q, "quiz", skill.id, i === 0 ? LEARN_SAY.quizStart : "");
    if (!scene.alive()) return;
    if (ok) score++;
    dots.children[i]?.classList.replace("now", ok ? "ok" : "miss");
    await wait(400);
  }
  if (!scene.alive()) return;
  noteQuiz(skill.id, score);
  const stars = starsFor(score);
  const card = h(
    "div",
    { class: "quiz-result pop-in" },
    h("div", { class: "quiz-stars" }, ...[0, 1, 2].map((i) => h("span", { class: i < stars ? "on" : "" }, icon("⭐")))),
    h("div", { class: "quiz-score" }, `${score} / ${QUIZ_LENGTH}`),
    h(
      "div",
      { class: "again-row" },
      h("button", { class: "go-btn", onclick: again, "aria-label": "Try the quiz again" }, icon("🔄"), " Again"),
      h("a", { class: "round-btn", href: "#/", "aria-label": "Home" }, icon("🏠")),
    ),
  );
  scene.root.replaceChildren(card);
  if (stars > 0) {
    sfx.fanfare();
    confetti(60 + stars * 30);
    for (let i = 0; i < stars; i++) await reward(card.querySelector(".quiz-stars"));
  }
  await speak(`${quizScore(score)} ${stars >= 2 ? LEARN_SAY.greatWork : LEARN_SAY.keepPracticing}`);
}

export async function runLesson(scene: Scene, lesson: Lesson, skills: Map<string, Skill>) {
  const host = h("div", { class: "lesson-host" });
  const replay = h("button", { class: "round-btn lesson-replay", "aria-label": "Say it again" }, icon("🔊"));
  const bar = h("div", { class: "lesson-bar", "aria-hidden": "true" });
  scene.root.replaceChildren(h("div", { class: "lesson-wrap" }, bar, host, replay));
  const steps = lesson.steps();
  bar.append(...steps.map(() => h("i")));
  await speak(LEARN_SAY.lessonStart);

  for (let i = 0; i < steps.length && scene.alive(); i++) {
    bar.children[i]?.classList.add("now");
    const step = steps[i];
    if ("say" in step) {
      replay.classList.remove("hidden");
      host.replaceChildren(h("div", { class: "lesson-card pop-in" }, step.show ? step.show() : ""));
      // 🔊 says the slide again from the start; the lesson moves on only after the
      // last telling has finished (a replay used to cut the slide short).
      let telling = speak(step.say);
      replay.onclick = () => (telling = speak(step.say));
      let heard: Promise<void>;
      do {
        heard = telling;
        await heard;
      } while (heard !== telling && scene.alive());
      replay.onclick = null;
      await wait(700);
    } else {
      replay.classList.add("hidden");
      const skill = skills.get(step.practice);
      const make = step.make ?? (() => skill!.make());
      await speak(LEARN_SAY.yourTurn);
      let last: Question | undefined;
      for (let k = 0; k < step.count && scene.alive(); k++) {
        const q = fresh(make, last);
        last = q;
        await ask(scene, host, q, "practice", step.practice);
        await wait(400);
      }
    }
    bar.children[i]?.classList.replace("now", "ok");
  }
  if (!scene.alive()) return;
  host.replaceChildren(h("div", { class: "lesson-card pop-in" }, h("div", { class: "lesson-done" }, icon("🎉"))));
  sfx.fanfare();
  confetti(120);
  await reward(host);
  await speak(LEARN_SAY.lessonDone);
}
