// 属性配色（官方近似色），用于高亮与光晕
const TYPE_COLORS = {
  Normal: "#A8A878", Fire: "#F08030", Water: "#6890F0", Electric: "#F8D030",
  Grass: "#78C850", Ice: "#98D8D8", Fighting: "#C03028", Poison: "#A040A0",
  Ground: "#E0C068", Flying: "#A890F0", Psychic: "#F85888", Bug: "#A8B820",
  Rock: "#B8A038", Ghost: "#705898", Dragon: "#7038F8", Dark: "#705848",
  Steel: "#B8B8D0", Fairy: "#EE99AC"
};

const typeChart = [
  { type: "Normal", nameZh: "一般", icon: "icons/normal.svg" },
  { type: "Fire", nameZh: "火", icon: "icons/fire.svg" },
  { type: "Water", nameZh: "水", icon: "icons/water.svg" },
  { type: "Electric", nameZh: "电", icon: "icons/electric.svg" },
  { type: "Grass", nameZh: "草", icon: "icons/grass.svg" },
  { type: "Ice", nameZh: "冰", icon: "icons/ice.svg" },
  { type: "Fighting", nameZh: "格斗", icon: "icons/fighting.svg" },
  { type: "Poison", nameZh: "毒", icon: "icons/poison.svg" },
  { type: "Ground", nameZh: "地面", icon: "icons/ground.svg" },
  { type: "Flying", nameZh: "飞行", icon: "icons/flying.svg" },
  { type: "Psychic", nameZh: "超能力", icon: "icons/psychic.svg" },
  { type: "Bug", nameZh: "虫", icon: "icons/bug.svg" },
  { type: "Rock", nameZh: "岩石", icon: "icons/rock.svg" },
  { type: "Ghost", nameZh: "幽灵", icon: "icons/ghost.svg" },
  { type: "Dragon", nameZh: "龙", icon: "icons/dragon.svg" },
  { type: "Dark", nameZh: "恶", icon: "icons/dark.svg" },
  { type: "Steel", nameZh: "钢", icon: "icons/steel.svg" },
  { type: "Fairy", nameZh: "妖精", icon: "icons/fairy.svg" }
];

const effectiveness = {
  Normal:   { Rock:0.5, Steel:0.5, Ghost:0 },
  Fire:     { Grass:2, Ice:2, Bug:2, Steel:2, Fire:0.5, Water:0.5, Rock:0.5, Dragon:0.5 },
  Water:    { Fire:2, Ground:2, Rock:2, Water:0.5, Grass:0.5, Dragon:0.5 },
  Electric: { Water:2, Flying:2, Ground:0, Electric:0.5, Grass:0.5, Dragon:0.5 },
  Grass:    { Water:2, Ground:2, Rock:2, Fire:0.5, Grass:0.5, Poison:0.5, Flying:0.5, Bug:0.5, Dragon:0.5, Steel:0.5 },
  Ice:      { Grass:2, Ground:2, Flying:2, Dragon:2, Fire:0.5, Water:0.5, Ice:0.5, Steel:0.5 },
  Fighting: { Normal:2, Rock:2, Steel:2, Ice:2, Dark:2, Ghost:0, Flying:0.5, Poison:0.5, Psychic:0.5, Bug:0.5, Fairy:0.5 },
  Poison:   { Grass:2, Fairy:2, Poison:0.5, Ground:0.5, Rock:0.5, Ghost:0.5, Steel:0 },
  Ground:   { Fire:2, Electric:2, Poison:2, Rock:2, Steel:2, Grass:0.5, Bug:0.5, Flying:0 },
  Flying:   { Grass:2, Fighting:2, Bug:2, Electric:0.5, Rock:0.5, Steel:0.5 },
  Psychic:  { Fighting:2, Poison:2, Psychic:0.5, Steel:0.5, Dark:0 },
  Bug:      { Grass:2, Psychic:2, Dark:2, Fire:0.5, Fighting:0.5, Flying:0.5, Ghost:0.5, Poison:0.5, Steel:0.5, Fairy:0.5 },
  Rock:     { Fire:2, Ice:2, Flying:2, Bug:2, Fighting:0.5, Ground:0.5, Steel:0.5 },
  Ghost:    { Psychic:2, Ghost:2, Dark:0.5, Normal:0 },
  Dragon:   { Dragon:2, Steel:0.5, Fairy:0 },
  Dark:     { Psychic:2, Ghost:2, Fighting:0.5, Dark:0.5, Fairy:0.5 },
  Steel:    { Rock:2, Ice:2, Fairy:2, Fire:0.5, Water:0.5, Electric:0.5, Steel:0.5 },
  Fairy:    { Fighting:2, Dragon:2, Dark:2, Fire:0.5, Poison:0.5, Steel:0.5 }
};

const MAX = 2;

function getTypeData(type) {
  return typeChart.find(t => t.type === type);
}

// ---------- 渲染属性网格 ----------
const grid = document.getElementById("typeGrid");
typeChart.forEach(t => {
  const btn = document.createElement("button");
  btn.className = "type-btn";
  btn.type = "button";
  btn.dataset.type = t.type;
  btn.style.setProperty("--c", TYPE_COLORS[t.type] || "#888");
  btn.setAttribute("aria-pressed", "false");
  btn.innerHTML =
    `<img src="${t.icon}" alt="${t.nameZh}" loading="lazy" />` +
    `<span class="name">${t.nameZh}</span>`;
  btn.addEventListener("click", () => toggle(t.type));
  grid.appendChild(btn);
});

// ---------- 状态 ----------
const selected = [];

function toggle(type) {
  const i = selected.indexOf(type);
  if (i >= 0) {
    selected.splice(i, 1);
  } else {
    if (selected.length >= MAX) return; // 已满
    selected.push(type);
  }
  syncUI();
}

function removeType(type) {
  const i = selected.indexOf(type);
  if (i >= 0) selected.splice(i, 1);
  syncUI();
}

function syncUI() {
  // 按钮选中态 + 禁用态
  document.querySelectorAll(".type-btn").forEach(btn => {
    const on = selected.includes(btn.dataset.type);
    btn.classList.toggle("selected", on);
    btn.setAttribute("aria-pressed", on ? "true" : "false");
    const full = selected.length >= MAX && !on;
    btn.classList.toggle("disabled", full);
  });

  // 顶部已选 chips
  const chips = document.getElementById("selected-chips");
  chips.innerHTML = "";
  selected.forEach(type => {
    const d = getTypeData(type);
    const chip = document.createElement("span");
    chip.className = "chip";
    chip.style.setProperty("--chip-color", TYPE_COLORS[type]);
    chip.innerHTML =
      `<img src="${d.icon}" alt="" /><span>${d.nameZh}</span>` +
      `<span class="x" role="button" aria-label="移除">✕</span>`;
    chip.querySelector(".x").addEventListener("click", () => removeType(type));
    chips.appendChild(chip);
  });

  document.getElementById("counter").textContent = `${selected.length} / ${MAX}`;

  updateResult();
}

// ---------- 计算 ----------
function calculate(types) {
  const result = {};
  typeChart.forEach(atk => {
    let mult = 1;
    types.forEach(def => {
      mult *= effectiveness[atk.type]?.[def] ?? 1;
    });
    result[atk.type] = mult;
  });
  return result;
}

const GROUPS = [
  { key: 0,    title: "无效果",      color: "#f43f5e", cls: "zero" },
  { key: 0.25, title: "效果不好 ¼",  color: "#fb923c", cls: "weak" },
  { key: 0.5,  title: "效果不好 ½",  color: "#fb923c", cls: "weak" },
  { key: 1,    title: "普通效果",    color: "#94a3b8", cls: "" },
  { key: 2,    title: "效果绝佳 ×2", color: "#34d399", cls: "good" },
  { key: 4,    title: "效果绝佳 ×4", color: "#4ade80", cls: "great" }
];

function updateResult() {
  const instruction = document.getElementById("instruction");
  const result = document.getElementById("result");

  if (selected.length === 0) {
    instruction.style.display = "block";
    instruction.textContent = "请选择一个或两个防御属性 ✨";
    result.innerHTML = "";
    return;
  }
  if (selected.length > MAX) {
    instruction.style.display = "block";
    instruction.textContent = "最多只能选择两个属性！";
    result.innerHTML = "";
    return;
  }

  instruction.style.display = "none";

  const calc = calculate(selected);
  let html = "";
  let delay = 0;

  GROUPS.forEach(g => {
    const items = typeChart
      .filter(t => +(calc[t.type].toFixed(2)) === g.key)
      .map(t => {
        const c = TYPE_COLORS[t.type];
        return `<span class="atk ${g.cls}" style="--c:${c}">` +
               `<img src="${t.icon}" alt="${t.nameZh}" />${t.nameZh}</span>`;
      })
      .join("");

    if (!items) return;
    const count = (items.match(/class="atk/g) || []).length;
    html +=
      `<div class="group" style="animation-delay:${delay}ms">` +
        `<div class="g-head" style="--g:${g.color}">` +
          `<span class="dot"></span><span>${g.title}</span>` +
          `<span class="count">${count} 个</span>` +
        `</div>` +
        `<div class="g-list">${items}</div>` +
      `</div>`;
    delay += 70;
  });

  result.innerHTML = html;
}

// 初始化
syncUI();
