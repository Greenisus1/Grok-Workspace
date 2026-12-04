const navToggle = document.querySelector(".nav-toggle");
const navLinks = document.querySelector(".nav-links");
const dialog = document.querySelector(".sheet");
const sheetBody = document.querySelector(".sheet-body");
const sheetTitle = document.querySelector("#sheet-title");
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

navToggle.addEventListener("click", () => {
  const open = navLinks.classList.toggle("is-open");
  navToggle.setAttribute("aria-expanded", String(open));
  navToggle.textContent = open ? "Close" : "Menu";
});

navLinks.addEventListener("click", (event) => {
  if (!event.target.closest("a")) return;
  navLinks.classList.remove("is-open");
  navToggle.setAttribute("aria-expanded", "false");
  navToggle.textContent = "Menu";
});

document.querySelectorAll(".build-open").forEach((button) => {
  button.addEventListener("click", () => {
    const card = button.closest(".build");
    const more = card.querySelector(".build-more");
    const clone = more.cloneNode(true);
    sheetTitle.textContent = card.querySelector(".build-name").textContent;
    sheetBody.replaceChildren(clone);
    dialog.showModal();
  });
});

document.querySelector(".sheet-close").addEventListener("click", () => {
  dialog.close();
});

dialog.addEventListener("click", (event) => {
  if (event.target === dialog) dialog.close();
});

sheetBody.addEventListener("click", (event) => {
  const start = event.target.closest("[data-start]");
  if (!start) return;
  dialog.close();
  document.querySelector("#brief").scrollIntoView({
    behavior: reduceMotion ? "auto" : "smooth",
  });
});
