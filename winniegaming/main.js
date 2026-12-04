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

const parts = {
  cpu: [
    { id: "5600", name: "Ryzen 5 5600", price: 137 },
    { id: "7600", name: "Ryzen 5 7600", price: 180 },
    { id: "7800", name: "Ryzen 7 7800X3D", price: 330 },
    { id: "9800", name: "Ryzen 7 9800X3D", price: 370 },
  ],
  gpu: [
    { id: "6600", name: "RX 6600 8GB", price: 155 },
    { id: "b570", name: "Intel Arc B570 10GB", price: 260 },
    { id: "7600", name: "Radeon RX 7600", price: 390 },
    { id: "9070", name: "Radeon RX 9070 XT", price: 850 },
    { id: "5090", name: "RTX 5090 32GB", price: 6500 },
  ],
  ram: [
    { id: "16d4", name: "16GB DDR4-3200", price: 35 },
    { id: "32", name: "32GB DDR5-6000", price: 95 },
    { id: "48", name: "48GB DDR5-6000", price: 250 },
  ],
  ssd: [
    { id: "500", name: "500GB NVMe", price: 30 },
    { id: "nv3", name: "Kingston NV3 1TB", price: 155 },
    { id: "legend", name: "ADATA Legend 710 1TB", price: 148 },
    { id: "1", name: "1TB NVMe", price: 70 },
    { id: "2", name: "2TB NVMe", price: 150 },
    { id: "4", name: "4TB NVMe", price: 430 },
  ],
  psu: [
    { id: "500", name: "500W", price: 40 },
    { id: "750", name: "750W Gold", price: 55 },
    { id: "650", name: "650W Gold", price: 90 },
    { id: "850", name: "850W Gold", price: 130 },
    { id: "1200", name: "1200W ATX 3.1", price: 220 },
  ],
  board: [
    { id: "b550k", name: "Gigabyte B550M K", price: 75 },
    { id: "b550", name: "B550 mATX", price: 70 },
    { id: "basic", name: "Basic AM5 board", price: 140 },
    { id: "strix", name: "ROG Strix X870E-E WiFi", price: 400 },
  ],
  cooler: [
    { id: "stock", name: "Stock cooler", price: 0 },
    { id: "air", name: "Air cooler", price: 40 },
    { id: "arctic", name: "Arctic Liquid Freezer III Pro 360", price: 90 },
  ],
  case: [
    { id: "matx", name: "mATX case", price: 35 },
    { id: "mesh", name: "Simple mesh case", price: 80 },
    { id: "north", name: "Fractal Design North", price: 140 },
    { id: "northxl", name: "Fractal North XL", price: 140 },
  ],
};

const presets = {
  starter: { cpu: "5600", gpu: "6600", ram: "16d4", ssd: "500", psu: "500", board: "b550", cooler: "stock", case: "matx" },
  job: { cpu: "5600", gpu: "b570", ram: "16d4", ssd: "nv3", psu: "750", board: "b550k", cooler: "stock", case: "matx" },
  scout: { cpu: "5600", gpu: "6600", ram: "16d4", ssd: "legend", psu: "500", board: "b550", cooler: "stock", case: "matx" },
  daily: { cpu: "7600", gpu: "7600", ram: "32", ssd: "1", psu: "650", board: "basic", cooler: "air", case: "mesh" },
  beast: { cpu: "7800", gpu: "9070", ram: "32", ssd: "2", psu: "850", board: "basic", cooler: "air", case: "mesh" },
  works: { cpu: "9800", gpu: "5090", ram: "48", ssd: "4", psu: "1200", board: "strix", cooler: "arctic", case: "northxl" },
};

const money = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

const selects = {};
Object.keys(parts).forEach((key) => {
  const select = document.querySelector(`#pick-${key}`);
  parts[key].forEach((part) => {
    const option = document.createElement("option");
    option.value = part.id;
    option.textContent = `${part.name} · ${money.format(part.price)}`;
    select.append(option);
  });
  select.addEventListener("change", renderEstimate);
  selects[key] = select;
});

const budgetInput = document.querySelector("#budget");
const budgetReadout = document.querySelector("#budget-readout");
const estimateTotal = document.querySelector("#estimate-total strong");
const bar = document.querySelector("#budget-bar");
const barFill = document.querySelector("#bar-fill");
const barNote = document.querySelector("#bar-note");

budgetInput.addEventListener("input", renderEstimate);

document.querySelectorAll("[data-preset]").forEach((button) => {
  button.addEventListener("click", () => {
    const preset = presets[button.dataset.preset];
    Object.entries(preset).forEach(([key, value]) => {
      selects[key].value = value;
    });
    renderEstimate();
  });
});

applyPreset("daily");

function applyPreset(name) {
  const preset = presets[name];
  Object.entries(preset).forEach(([key, value]) => {
    selects[key].value = value;
  });
  renderEstimate();
}

function renderEstimate() {
  const total = Object.keys(parts).reduce((sum, key) => {
    const part = parts[key].find((item) => item.id === selects[key].value);
    return sum + part.price;
  }, 0);
  const budget = Number(budgetInput.value);
  const ratio = budget === 0 ? 1 : total / budget;
  const width = Math.min(ratio, 1) * 100;
  const over = total > budget;

  estimateTotal.textContent = money.format(total);
  budgetReadout.textContent = money.format(budget);
  bar.ariaValueMax = String(budget);
  bar.ariaValueNow = String(Math.min(total, budget));
  barFill.style.width = `${width}%`;
  bar.classList.toggle("is-over", over);

  const gap = Math.abs(total - budget);
  barNote.textContent = over
    ? `${money.format(total)} of ${money.format(budget)}. Over by ${money.format(gap)}.`
    : `${money.format(total)} of ${money.format(budget)}. Under by ${money.format(gap)}.`;
}
