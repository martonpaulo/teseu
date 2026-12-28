// Each [data-planks] group: a plank or part is a toggle that replaces it and, pressed again,
// puts the old one back; "Start again" puts every old one back. Without this script the buttons stay disabled and show the first state.
const words = {
  ship: (n, total) =>
    n === 0 ? "Eight old planks." :
    n === total ? "Every plank is new. Is it still the ship of Theseus?" :
    `${n} of ${total} planks are new. Is it the same ship?`,
  project: (n, total) =>
    n === 0 ? "Four first parts." :
    n === total ? "Every part is new. Is it still the same project?" :
    `${n} of ${total} parts are new. Is it the same project?`,
};

document.querySelectorAll("[data-planks]").forEach((group) => {
  const planks = [...group.querySelectorAll("[data-plank]")];
  const say = group.querySelector("[data-say]");
  const hint = group.querySelector("[data-hint]");
  const again = group.querySelector("[data-again]");
  const text = words[group.dataset.planks];
  planks.forEach((plank) => { plank.dataset.old = plank.textContent; });

  const show = () => {
    const n = planks.filter((plank) => plank.getAttribute("aria-pressed") === "true").length;
    say.textContent = text(n, planks.length) + " ";
    if (n === 0) say.append(hint);
    hint.hidden = n !== 0;
    again.hidden = n === 0;
  };

  planks.forEach((plank) => {
    plank.disabled = false;
    plank.addEventListener("click", () => {
      const isNew = plank.getAttribute("aria-pressed") !== "true";
      plank.setAttribute("aria-pressed", String(isNew));
      if (plank.dataset.new) plank.textContent = isNew ? plank.dataset.new : plank.dataset.old;
      show();
    });
  });

  again.addEventListener("click", () => {
    planks.forEach((plank) => {
      plank.setAttribute("aria-pressed", "false");
      if (plank.dataset.new) plank.textContent = plank.dataset.old;
    });
    show();
    planks[0].focus();
  });

  show();
});
