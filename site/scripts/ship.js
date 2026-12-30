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

// The sea and the planks move without end, so the scene has a control that stops them. It shows only here,
// where it can work: with no script the scene stays still.
const motion = document.querySelector("[data-motion-toggle]");
if (motion) {
  motion.hidden = false;
  motion.addEventListener("click", () => {
    const paused = motion.getAttribute("aria-pressed") !== "true";
    motion.setAttribute("aria-pressed", String(paused));
    document.documentElement.classList.toggle("motion-paused", paused);
  });
}
