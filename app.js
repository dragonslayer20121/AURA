const $ = (id) => document.getElementById(id);
let games = [];
let timerSeconds = 25 * 60;
let timerInterval = null;
let toastTimeout = null;

function toast(message) {
  const el = $("toast");
  el.textContent = message;
  el.classList.add("show");
  clearTimeout(toastTimeout);
  toastTimeout = setTimeout(() => el.classList.remove("show"), 2600);
}
function clockTick() {
  const now = new Date();
  $("clock").textContent = now.toLocaleTimeString([], {hour:"2-digit", minute:"2-digit", hour12:false});
  $("date").textContent = now.toLocaleDateString([], {weekday:"short", day:"2-digit", month:"short"}).toUpperCase();
}
async function updateStats() {
  try {
    const s = await window.pywebview.api.system_stats();
    $("cpu-value").textContent = Math.round(s.cpu) + "%";
    $("ram-value").textContent = Math.round(s.ram) + "%";
    $("cpu-bar").style.width = Math.min(100, s.cpu) + "%";
    $("ram-bar").style.width = Math.min(100, s.ram) + "%";
    $("battery-value").textContent = s.battery === null ? "AC" : String(s.battery) + "%" + (s.plugged ? " +" : "");
  } catch (e) {
    $("cpu-value").textContent = "--%";
    $("ram-value").textContent = "--%";
  }
}
function renderGames(items) {
  games = Array.isArray(items) ? items : [];
  $("game-count").textContent = String(games.length) + " ITEMS";
  const grid = $("game-grid");
  grid.replaceChildren();
  if (!games.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "Your library is empty. Add games to games.json to get started.";
    grid.appendChild(empty);
    return;
  }
  games.forEach((game) => {
    const card = document.createElement("button");
    card.className = "game-card";
    card.type = "button";
    card.title = "Launch " + (game.title || "application");
    const cover = document.createElement("div");
    cover.className = "game-cover";
    cover.style.setProperty("--game-accent", game.accent || "#9a8cff");
    if (game.cover) {
      const img = document.createElement("img");
      img.src = game.cover;
      img.alt = "";
      img.onerror = () => { img.remove(); cover.textContent = "✦"; };
      cover.appendChild(img);
    } else {
      cover.textContent = "✦";
    }
    const info = document.createElement("div");
    info.className = "game-info";
    const title = document.createElement("strong");
    title.textContent = game.title || "Untitled";
    const subtitle = document.createElement("span");
    subtitle.textContent = game.subtitle || "Application";
    info.append(title, subtitle);
    card.append(cover, info);
    card.addEventListener("click", async () => {
      const result = await window.pywebview.api.launch_game(game.id);
      toast(result.ok ? "Launching " + game.title + "…" : result.error);
    });
    grid.appendChild(card);
  });
}
function setStudyMode(open) {
  $("study-panel").classList.toggle("hidden", !open);
  $("study-toggle").classList.toggle("active", open);
}
function renderTimer() {
  const mins = Math.floor(timerSeconds / 60).toString().padStart(2, "0");
  const secs = (timerSeconds % 60).toString().padStart(2, "0");
  $("timer-display").textContent = mins + ":" + secs;
}
function startTimer() {
  if (timerInterval) {
    clearInterval(timerInterval);
    timerInterval = null;
    $("timer-start").textContent = "Resume focus";
    return;
  }
  $("timer-start").textContent = "Pause";
  timerInterval = setInterval(() => {
    timerSeconds = Math.max(0, timerSeconds - 1);
    renderTimer();
    if (timerSeconds === 0) {
      clearInterval(timerInterval);
      timerInterval = null;
      $("timer-start").textContent = "Start focus";
      toast("Focus session complete. Take a short break.");
    }
  }, 1000);
}
async function launchFirstGame() {
  if (!games.length) return toast("Add a game to games.json first.");
  const result = await window.pywebview.api.launch_game(games[0].id);
  toast(result.ok ? "Launching " + games[0].title + "…" : result.error);
}
async function launchBrowser() {
  const result = await window.pywebview.api.open_browser();
  if (!result.ok) toast(result.error);
}
async function runUtility(name) {
  const result = await window.pywebview.api.open_utility(name);
  if (!result.ok) toast(result.error);
}
function confirmPower(action) {
  const label = action === "restart" ? "Restart" : "Shut down";
  if (!confirm(label + " Windows in 30 seconds? You can cancel the countdown from Windows.")) return;
  window.pywebview.api.power_action(action).then(r => toast(r.message || r.error || "Power action requested."));
}
window.addEventListener("pywebviewready", async () => {
  try {
    renderGames(await window.pywebview.api.games());
    updateStats();
    setInterval(updateStats, 2500);
  } catch (e) {
    toast("Could not connect to the desktop backend.");
  }
});
clockTick();
setInterval(clockTick, 1000);
renderTimer();
$("study-toggle").addEventListener("click", () => setStudyMode($("study-panel").classList.contains("hidden")));
$("study-close").addEventListener("click", () => setStudyMode(false));
$("timer-start").addEventListener("click", startTimer);
$("timer-reset").addEventListener("click", () => {
  clearInterval(timerInterval);
  timerInterval = null;
  timerSeconds = 25 * 60;
  $("timer-start").textContent = "Start focus";
  renderTimer();
});
document.querySelectorAll("[data-utility]").forEach(btn => btn.addEventListener("click", () => runUtility(btn.dataset.utility)));
document.querySelectorAll("[data-shortcut]").forEach(btn => btn.addEventListener("click", () => btn.dataset.shortcut === "browser" ? launchBrowser() : launchFirstGame()));
$("windows-button").addEventListener("click", async () => {
  const result = await window.pywebview.api.switch_to_windows();
  if (!result.ok) toast(result.error);
});
$("restart-button").addEventListener("click", () => confirmPower("restart"));
$("shutdown-button").addEventListener("click", () => confirmPower("shutdown"));
document.addEventListener("keydown", (event) => {
  const cards = Array.from(document.querySelectorAll(".game-card"));
  if (!cards.length || !["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(event.key)) return;
  const current = cards.indexOf(document.activeElement);
  if (current < 0) return;
  event.preventDefault();
  const columns = Math.max(1, Math.floor($("game-grid").clientWidth / 205));
  let next = current;
  if (event.key === "ArrowLeft") next = Math.max(0, current - 1);
  if (event.key === "ArrowRight") next = Math.min(cards.length - 1, current + 1);
  if (event.key === "ArrowUp") next = Math.max(0, current - columns);
  if (event.key === "ArrowDown") next = Math.min(cards.length - 1, current + columns);
  cards[next].focus();
});

document.addEventListener("keydown", (event) => {
  if (!event.ctrlKey || !event.altKey) return;
  const key = event.key.toLowerCase();
  if (key === "s") {
    event.preventDefault();
    setStudyMode($("study-panel").classList.contains("hidden"));
  } else if (key === "b") {
    event.preventDefault();
    launchBrowser();
  } else if (key === "g") {
    event.preventDefault();
    launchFirstGame();
  }
});
