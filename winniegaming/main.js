const navToggle = document.querySelector(".nav-toggle");
const navLinks = document.querySelector(".nav-links");
const filters = document.querySelectorAll(".filter");
const cards = document.querySelectorAll(".build");
const grid = document.querySelector(".build-grid");
const filterLive = document.querySelector(".filter-live");
const dialog = document.querySelector(".sheet");
const sheetBody = document.querySelector(".sheet-body");
const sheetTitle = document.querySelector("#sheet-title");
const form = document.querySelector(".order");
const success = document.querySelector(".order-done");
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const filterNames = {
  all: "all builds",
  play: "play builds",
  create: "create builds",
  compact: "compact builds",
};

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

filters.forEach((button) => {
  button.addEventListener("click", () => {
    const kind = button.dataset.filter;
    filters.forEach((item) => {
      const on = item === button;
      item.classList.toggle("is-on", on);
      item.setAttribute("aria-pressed", String(on));
    });
    let shown = 0;
    cards.forEach((card) => {
      const show = kind === "all" || card.dataset.kind === kind;
      card.hidden = !show;
      if (show) shown += 1;
    });
    grid.classList.toggle("is-filtered", kind !== "all");
    const noun = shown === 1 ? "build" : "builds";
    filterLive.textContent = `Showing ${shown} ${noun} for ${filterNames[kind]}.`;
  });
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
  showForm();
  document.querySelector("#intent").value = `Quote for ${start.dataset.buildName}.`;
  document.querySelector("#desk").value = start.dataset.desk;
  dialog.close();
  document.querySelector("#brief").scrollIntoView({
    behavior: reduceMotion ? "auto" : "smooth",
  });
  document.querySelector("#intent").focus({ preventScroll: true });
});

form.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const data = new FormData(form);
  const name = String(data.get("name")).trim();
  const intent = String(data.get("intent")).trim();
  const payLabel = form.querySelector("#pay").selectedOptions[0].textContent;
  const deskLabel = form.querySelector("#desk").selectedOptions[0].textContent;

  success.querySelector("[data-out='name']").textContent = name;
  success.querySelector("[data-out='intent']").textContent = intent;
  success.querySelector("[data-out='pay']").textContent = payLabel;
  success.querySelector("[data-out='desk']").textContent = deskLabel;

  const note = [`Quote for ${name}`, intent, `Pay: ${payLabel}`, `Sits: ${deskLabel}`].join("\n");
  const body = encodeURIComponent(note);
  document.querySelector("#send-email").href =
    `mailto:help@winniegaming.com?subject=${encodeURIComponent(`PC quote for ${name}`)}&body=${body}`;
  document.querySelector("#send-imessage").href = `sms:help@winniegaming.com?body=${body}`;

  form.hidden = true;
  success.hidden = false;
  success.focus();
});

document.querySelector(".order-reset").addEventListener("click", () => {
  form.reset();
  showForm();
  document.querySelector("#name").focus();
});

function showForm() {
  form.hidden = false;
  success.hidden = true;
}
