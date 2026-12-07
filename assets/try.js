const ROWS = [
  [["KeyQ", "f"], ["KeyW", "l"], ["KeyE", "h"], ["KeyR", "w"], ["KeyT", "k"], ["KeyY", "q"], ["KeyU", "p"], ["KeyI", "o"], ["KeyO", "u"], ["KeyP", "j"]],
  [["KeyA", "s"], ["KeyS", "r"], ["KeyD", "n"], ["KeyF", "t"], ["KeyG", "b"], ["KeyH", "y"], ["KeyJ", "c"], ["KeyK", "a"], ["KeyL", "e"], ["Semicolon", "i"]],
  [["KeyZ", "z"], ["KeyX", "x"], ["KeyC", "m"], ["KeyV", "d"], ["KeyB", "v"], ["KeyN", "'"], ["KeyM", "g"], ["Comma", ","], ["Period", "."], ["Slash", "/"]],
];
const SHIFTED = { "'": "\"", ",": "<", ".": ">", "/": "?" };
const FINGER = ["pinky", "ring", "middle", "index", "index", "index", "index", "middle", "ring", "pinky"];
const STAGGER = [0.38, 0.12, 0, 0.14, 0.23, 0.23, 0.14, 0, 0.12, 0.38];

function setupTrainer(root) {
  const lines = JSON.parse(root.dataset.lines);
  const target = root.querySelector(".trainer-target");
  const board = root.querySelector(".trainer-board");
  const stats = root.querySelector(".trainer-stats");
  const keyOf = new Map();
  const charOf = new Map();

  ROWS.forEach((row, r) => {
    row.forEach(([code, ch], c) => {
      const key = document.createElement("div");
      key.className = `tkey ${FINGER[c]}${r === 1 ? " home" : ""}`;
      key.style.setProperty("--row", r);
      key.style.setProperty("--col", c);
      key.style.setProperty("--stagger", STAGGER[c]);
      key.style.setProperty("--half", c > 4 ? 1 : 0);
      key.textContent = ch;
      board.append(key);
      keyOf.set(ch, key);
      charOf.set(code, ch);
    });
  });

  let line = 0;
  let pos = 0;
  let typed = 0;
  let errors = 0;
  let startedAt = 0;
  let spans = [];

  function showLine() {
    target.replaceChildren();
    spans = [...lines[line]].map((ch) => {
      const s = document.createElement("span");
      s.textContent = ch;
      target.append(s);
      return s;
    });
    pos = 0;
    markCursor();
  }

  function markCursor() {
    spans.forEach((s, i) => s.classList.toggle("cursor", i === pos));
    keyOf.forEach((k) => k.classList.remove("next"));
    const next = lines[line][pos];
    if (next) {
      const plain = Object.entries(SHIFTED).find(([, v]) => v === next)?.[0] ?? next.toLowerCase();
      keyOf.get(plain)?.classList.add("next");
    }
  }

  function showStats() {
    const minutes = (performance.now() - startedAt) / 60000;
    const wpm = minutes > 0 ? Math.round(typed / 5 / minutes) : 0;
    const accuracy = typed ? Math.round(((typed - errors) / typed) * 100) : 100;
    stats.textContent = `${wpm} wpm · ${accuracy}% accuracy`;
  }

  function flash(ch) {
    const key = keyOf.get(ch);
    if (!key) return;
    key.classList.add("down");
    setTimeout(() => key.classList.remove("down"), 120);
  }

  function enter(ch) {
    if (!startedAt) startedAt = performance.now();
    const expected = lines[line][pos];
    const span = spans[pos];
    span.classList.add(ch === expected ? "ok" : "bad");
    if (ch !== expected) {
      errors += 1;
      span.dataset.typed = ch;
    }
    typed += 1;
    pos += 1;
    if (pos >= spans.length) {
      line = (line + 1) % lines.length;
      showLine();
    } else {
      markCursor();
    }
    showStats();
  }

  root.addEventListener("keydown", (event) => {
    if (event.metaKey || event.ctrlKey || event.altKey) return;
    if (event.code === "Backspace") {
      event.preventDefault();
      if (pos > 0) {
        pos -= 1;
        spans[pos].classList.remove("ok", "bad");
        delete spans[pos].dataset.typed;
        markCursor();
      }
      return;
    }
    if (event.code === "Space") {
      event.preventDefault();
      enter(" ");
      return;
    }
    const base = charOf.get(event.code);
    if (!base) return;
    event.preventDefault();
    const ch = event.shiftKey ? SHIFTED[base] ?? base.toUpperCase() : base;
    flash(base);
    enter(ch);
  });

  root.addEventListener("focus", () => root.classList.add("active"));
  root.addEventListener("blur", () => root.classList.remove("active"));
  showLine();
}

document.querySelectorAll(".trainer").forEach(setupTrainer);
