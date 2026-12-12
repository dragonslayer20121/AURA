const $ = (id) => document.getElementById(id);
let games = [];
let timerSeconds = 25 * 60;
let timerInterval = null;
let toastTimeout = null;
let statsBusy = false;
let apiReady = false;

function toast(message) {
  const el = $("toast");
  el.textContent = message;
  el.classList.add("show");
  clearTimeout(toastTimeout);
  toastTimeout = setTimeout(() => el.classList.remove("show"), 3000);
}
function clockTick() {
  const now = new Date();
  $("clock").textContent = now.toLocaleTimeString([], {hour:"2-digit", minute:"2-digit", hour12:false});
  $("date").textContent = now.toLocaleDateString([], {weekday:"short", day:"2-digit", month:"short"}).toUpperCase();
}
async function updateStats() {
  if (!apiReady || statsBusy) return;
  statsBusy = true;
  try {
    const s = await window.pywebview.api.system_stats();
    $("cpu-value").textContent = Math.round(s.cpu) + "%";
    $("ram-value").textContent = Math.round(s.ram) + "%";
    $("cpu-bar").style.width = Math.min(100, Math.max(0, s.cpu)) + "%";
    $("ram-bar").style.width = Math.min(100, Math.max(0, s.ram)) + "%";
    $("battery-value").textContent = s.battery === null ? "AC / N.A." : String(s.battery) + "%" + (s.plugged ? " +" : "");
  } catch (error) {
    $("cpu-value").textContent = "--%";
    $("ram-value").textContent = "--%";
    $("battery-value").textContent = "--";
  } finally {
    statsBusy = false;
  }
}
async function renderDesktopItems() {
  if (!apiReady) return;
  const host=$("desktop-grid");
  try {
    const items=await window.pywebview.api.desktop_items();
    host.replaceChildren();
    $("desktop-count").textContent=items.length+" SHORTCUT"+(items.length===1?"":"S");
    if(!items.length){const p=document.createElement("span");p.className="desktop-empty";p.textContent="No desktop shortcuts yet. Add shortcuts to your Windows Desktop to see them here.";host.appendChild(p);return;}
    items.forEach(item=>{
      const b=document.createElement("button");b.type="button";b.className="desktop-icon";b.title=item.path;
      const glyph=document.createElement("span");glyph.className="glyph";glyph.textContent=item.name.toLowerCase().includes("chrome")?"◉":item.name.toLowerCase().includes("folder")?"▰":"✦";
      const name=document.createElement("span");name.className="name";name.textContent=item.name;
      b.append(glyph,name);
      b.addEventListener("click",async()=>{try{const r=await window.pywebview.api.launch_app(item.path);toast(r.ok?"Opening "+item.name+"…":r.error)}catch(e){toast("Could not open "+item.name)}});
      host.appendChild(b);
    });
  } catch(error) { host.textContent="Desktop shortcuts are unavailable."; }
}
function renderGames(items) {
  games = Array.isArray(items) ? items : [];
  $("game-count").textContent = games.length + " ITEMS";
  const grid = $("game-grid");
  grid.replaceChildren();
  if (!games.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "Your library is empty. Add executable or .lnk paths to games.json to get started.";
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
    cover.style.setProperty("--game-accent", game.accent || "#a99bff");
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
      if (!apiReady) return toast("ASTRALAUNCHER is still starting up.");
      try {
        const result = await window.pywebview.api.launch_game(game.id);
        toast(result.ok ? "Launching " + game.title + "…" : result.error);
      } catch (error) { toast("Could not launch " + game.title + "."); }
    });
    grid.appendChild(card);
  });
}
function setStudyMode(open) {
  $("study-panel").classList.toggle("hidden", !open);
  $("study-toggle").classList.toggle("active", open);
  if (open) $("study-close").focus();
  else $("study-toggle").focus();
}
function renderTimer() {
  const mins = Math.floor(timerSeconds / 60).toString().padStart(2, "0");
  const secs = (timerSeconds % 60).toString().padStart(2, "0");
  $("timer-display").textContent = mins + ":" + secs;
}
function startTimer() {
  if (timerSeconds <= 0) return toast("Press Reset to start another focus session.");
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
  if (!apiReady) return toast("ASTRALAUNCHER is still starting up.");
  if (!games.length) return toast("Add a game to games.json first.");
  try {
    const result = await window.pywebview.api.launch_game(games[0].id);
    toast(result.ok ? "Launching " + games[0].title + "…" : result.error);
  } catch (error) { toast("Could not launch the configured game."); }
}
async function launchBrowser() {
  if (!apiReady) return toast("ASTRALAUNCHER is still starting up.");
  try {
    const result = await window.pywebview.api.open_browser();
    if (!result.ok) toast(result.error);
  } catch (error) { toast("Could not open your browser."); }
}
async function runUtility(name) {
  if (!apiReady) return toast("ASTRALAUNCHER is still starting up.");
  try {
    const result = await window.pywebview.api.open_utility(name);
    if (!result.ok) toast(result.error);
  } catch (error) { toast("Could not open that Windows utility."); }
}
async function confirmPower(action) {
  const label = action === "restart" ? "Restart" : "Shut down";
  if (!confirm(label + " Windows in 30 seconds? Save your work first. You can cancel by opening Command Prompt and running shutdown /a.")) return;
  if (!apiReady) return toast("ASTRALAUNCHER is still starting up.");
  try {
    const result = await window.pywebview.api.power_action(action);
    toast(result.message || result.error || "Power action requested.");
  } catch (error) { toast("Power action failed."); }
}
window.addEventListener("pywebviewready", async () => {
  apiReady = true;
  try {
    renderGames(await window.pywebview.api.games());
    renderDesktopItems();
    updateStats();
    setInterval(updateStats, 5000);
  } catch (error) { toast("Could not connect to the desktop backend."); }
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
  if (!apiReady) return toast("ASTRALAUNCHER is still starting up.");
  try {
    const result = await window.pywebview.api.switch_to_windows();
    if (result.message) toast(result.message);
    else if (!result.ok) toast(result.error);
  } catch (error) { toast("Could not switch to Windows desktop."); }
});
$("restart-button").addEventListener("click", () => confirmPower("restart"));
$("shutdown-button").addEventListener("click", () => confirmPower("shutdown"));

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && !$("study-panel").classList.contains("hidden")) {
    setStudyMode(false);
    return;
  }
  if (event.altKey || event.ctrlKey || event.metaKey) return;
  const cards = Array.from(document.querySelectorAll(".game-card"));
  if (!cards.length || !["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(event.key)) return;
  const current = cards.indexOf(document.activeElement);
  if (current < 0) return;
  event.preventDefault();
  const columns = Math.max(1, getComputedStyle($("game-grid")).gridTemplateColumns.split(" ").length);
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
