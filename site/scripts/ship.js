// The choices of the sheet are radio buttons, and the stylesheet shows the answer of the checked one,
// so the page works with no script. This only says the new answer to a screen reader.
const say = document.querySelector("[data-result-say]");
if (say) {
  document.querySelectorAll('input[name="change"]').forEach((choice) => {
    choice.addEventListener("change", () => {
      const result = document.querySelector(`.result-${choice.value}`);
      say.textContent = [...result.querySelectorAll("h3, dt, dd")].map((part) => part.textContent.trim()).join(". ");
    });
  });
}

// On the sheet, a part of the drawing or its number chooses the change that replaces it, as its pill does.
document.querySelectorAll(".sheet-art [data-choose]").forEach((part) => {
  part.addEventListener("click", () => {
    const choice = document.getElementById(`change-${part.dataset.choose}`);
    choice.checked = true;
    choice.dispatchEvent(new Event("change", { bubbles: true }));
  });
});

// The scene of the first screen. Every part of the ship can be replaced: the reader presses it, or waits,
// and every few seconds one part is replaced by itself. The stylesheet shows the design that data-design
// names and plays the arrival of a part marked is-fresh. This motion has no end, so a control stops it,
// and it stops by itself when the scene leaves the window or the reader asked for less motion.
const scene = document.querySelector(".scene");
if (scene) {
  const root = document.documentElement;
  const parts = [...scene.querySelectorAll(".sc-swap")];
  const first = new Map(parts.map((part) => [part, part.dataset.design]));
  const replaced = new Set(parts.filter((part) => part.dataset.design !== "0"));
  const count = document.querySelector("[data-scene-count]");
  const ask = document.querySelector("[data-scene-ask]");
  const lessMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const say = () => {
    // The count is of parts, the reader's and the scene's own: a part replaced twice is one part. When
    // every part is new, the old question.
    const all = replaced.size >= parts.length;
    if (count) count.textContent = all ? `All ${parts.length} parts replaced.` : `${replaced.size} of ${parts.length} parts replaced.`;
    if (ask) ask.hidden = !all;
    root.classList.toggle("scene-done", all);
  };
  const replace = (part) => {
    part.dataset.design = String((Number(part.dataset.design) + 1) % 4);
    part.classList.remove("is-fresh");
    part.getBoundingClientRect(); // The browser forgets the last arrival, so this one plays.
    part.classList.add("is-fresh");
    replaced.add(part);
    say();
  };

  // A press with the pointer replaces a part and does not move the keyboard focus to it.
  scene.addEventListener("mousedown", (event) => event.preventDefault());
  scene.addEventListener("click", (event) => {
    const part = event.target.closest(".sc-swap");
    if (part) replace(part);
  });

  // Six stops for the keyboard: the sail, the mast, the stern post, the bow, the planks and the oars.
  scene.querySelectorAll(".sc-ctl").forEach((control) => {
    const own = control.matches(".sc-swap") ? [control] : [...control.querySelectorAll(".sc-swap")];
    let next = 0;
    control.setAttribute("role", "button");
    control.setAttribute("tabindex", "0");
    control.setAttribute("aria-label", control.dataset.label);
    control.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" && event.key !== " ") return;
      event.preventDefault();
      replace(own[next++ % own.length]);
    });
  });

  // «Start again» puts every part back as the page first drew it.
  const again = document.querySelector("[data-scene-again]");
  if (again) {
    again.addEventListener("click", () => {
      replaced.clear();
      parts.forEach((part) => {
        part.dataset.design = first.get(part);
        part.classList.remove("is-fresh");
        if (first.get(part) !== "0") replaced.add(part);
      });
      say();
    });
  }

  const words = document.querySelector("[data-scene-say]");
  if (words) words.hidden = false;
  say();

  const motion = document.querySelector("[data-motion-toggle]");
  if (motion) {
    motion.hidden = false;
    motion.addEventListener("click", () => {
      const paused = motion.getAttribute("aria-pressed") !== "true";
      motion.setAttribute("aria-pressed", String(paused));
      root.classList.toggle("motion-paused", paused);
    });
  }

  let inWindow = true;
  new IntersectionObserver(([entry]) => {
    inWindow = entry.isIntersecting;
    root.classList.toggle("scene-away", !inWindow);
  }).observe(scene);
  setInterval(() => {
    if (inWindow && !document.hidden && !lessMotion.matches && !root.classList.contains("motion-paused") && replaced.size < parts.length) {
      // The scene replaces a part that is still the first one, while there is one, so its count goes up.
      const old = parts.filter((part) => !replaced.has(part));
      const from = old.length ? old : parts;
      replace(from[Math.floor(Math.random() * from.length)]);
    }
  }, 2400);
}
