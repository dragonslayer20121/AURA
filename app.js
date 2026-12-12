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
    const recovery = await window.pywebview.api.create_recovery_tool();
    if (!recovery.ok) return toast(recovery.error || "Could not create recovery shortcut.");
    const result = await window.pywebview.api.switch_to_windows();
    if (!result.ok) toast(result.error || "Could not switch to Windows desktop.");
  } catch (error) { toast("Could not prepare Windows recovery."); }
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

let currentFolder="";
let activity=[];
function addActivity(title,detail){
 activity.unshift({title,detail,time:new Date().toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"})});
 activity=activity.slice(0,20);renderActivity();
}
function renderActivity(){
 const host=$("notification-list");host.replaceChildren();
 if(!activity.length){const p=document.createElement("p");p.className="muted";p.textContent="You're all caught up.";host.appendChild(p);return;}
 activity.forEach(n=>{const a=document.createElement("article"),s=document.createElement("strong"),p=document.createElement("p"),t=document.createElement("small");s.textContent=n.title;p.textContent=n.detail;t.textContent=n.time;a.append(s,p,t);host.appendChild(a)});
}
function openPanel(id){
 ["file-panel","quick-panel","notify-panel"].forEach(x=>$(x).classList.toggle("hidden",x!==id));
}
async function loadFolder(path=""){
 if(!apiReady)return;
 const host=$("file-list");host.textContent="Loading folder…";
 const r=await window.pywebview.api.browse_directory(path);
 if(!r.ok){host.textContent=r.error;return;}
 currentFolder=r.path;$("file-path").textContent=r.path;$("file-back").disabled=!r.parent;
 host.replaceChildren();
 r.items.forEach(item=>{
  const b=document.createElement("button");b.type="button";b.className="file-row";
  const glyph=document.createElement("span");glyph.textContent=item.directory?"▰":"▤";
  const name=document.createElement("span");name.className="file-name";name.textContent=item.name;
  const size=document.createElement("small");size.textContent=item.directory?"FOLDER":(item.size<1024?item.size+" B":(item.size/1024).toFixed(1)+" KB");
  b.append(glyph,name,size);
  b.addEventListener("click",async()=>{
   if(item.directory)loadFolder(item.path);
   else {const result=await window.pywebview.api.launch_app(item.path);addActivity("Opened file",item.name);if(!result.ok)toast(result.error)}
  });
  host.appendChild(b);
 });
 if(!r.items.length)host.textContent="This folder is empty.";
}
$("files-button").addEventListener("click",()=>{openPanel("file-panel");loadFolder(currentFolder||"")});
$("quick-button").addEventListener("click",()=>openPanel("quick-panel"));
$("notify-button").addEventListener("click",()=>openPanel("notify-panel"));
document.querySelectorAll("[data-close-panel]").forEach(b=>b.addEventListener("click",()=>$(b.dataset.closePanel).classList.add("hidden")));
$("file-back").addEventListener("click",async()=>{const r=await window.pywebview.api.browse_directory(currentFolder);if(r.ok&&r.parent)loadFolder(r.parent)});
$("file-home").addEventListener("click",()=>loadFolder(""));
document.querySelectorAll("[data-setting]").forEach(b=>b.addEventListener("click",async()=>{const r=await window.pywebview.api.open_quick_setting(b.dataset.setting);if(!r.ok)toast(r.error);else addActivity("Quick setting opened",b.textContent.trim())}));
$("clear-notifications").addEventListener("click",()=>{activity=[];renderActivity()});
$("recovery-button").addEventListener("click",async()=>{
 if(!confirm("Emergency recovery will close ASTRA and return to the normal Windows desktop. Your other apps and files will not be closed. Continue?"))return;
 const r=await window.pywebview.api.emergency_recovery();if(!r.ok)toast(r.error||"Recovery could not complete.");
});
$("windows-button").addEventListener("click",async()=>{if(!apiReady)return;const r=await window.pywebview.api.create_recovery_tool();if(r.ok)addActivity("Recovery shortcut created",r.path);else toast(r.error);const out=await window.pywebview.api.switch_to_windows();if(!out.ok)toast(out.error)});
document.querySelectorAll("[data-utility]").forEach(b=>b.addEventListener("click",()=>runUtility(b.dataset.utility)));
