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
