const $=id=>document.getElementById(id);let gameItems=[];let running=[];
function notify(msg){const t=$("toast");t.textContent=msg;t.classList.add("show");setTimeout(()=>t.classList.remove("show"),2200)}
function tick(){const d=new Date();$("clock").innerHTML="<b>"+d.toLocaleTimeString([],{hour:"2-digit",minute:"2-digit",hour12:false})+"</b><small>"+d.toLocaleDateString([],{weekday:"short",day:"2-digit",month:"short"})+"</small>"}
async function callApp(app){try{let r;if(app==="browser")r=await window.pywebview.api.open_browser();else r=await window.pywebview.api.open_utility(app);if(r&&!r.ok)notify(r.error||"Could not open app.");}catch(e){notify("Launcher is starting…")}}
function addAppButton(container,label,app){const b=document.createElement("button");b.textContent=label;b.dataset.app=app;b.addEventListener("click",()=>{ $("start-menu").classList.add("hidden");if(app.startsWith("game:"))window.pywebview.api.launch_game(app.slice(5)).then(r=>{if(!r.ok)notify(r.error)});else callApp(app)});container.appendChild(b)}
function renderApps(){const list=$("app-list");list.replaceChildren();[["File Explorer","explorer"],["Browser","browser"],["Settings","settings"],["Task Manager","taskmgr"],["Network","network"],["Sound","sound"],...gameItems.map(g=>[g.title,"game:"+g.id])].forEach(([n,a])=>addAppButton(list,n,a));}
function filterApps(){const q=$("search").value.toLowerCase();$("app-list").querySelectorAll("button").forEach(b=>b.hidden=!b.textContent.toLowerCase().includes(q))}
async function refresh(){try{const s=await window.pywebview.api.system_stats();$("battery").textContent=s.battery===null?"AC":s.battery+"%"+(s.plugged?" +":"");running=await window.pywebview.api.running_apps();document.querySelectorAll(".pins [data-app]").forEach(b=>{const a=b.dataset.app;const names={explorer:["explorer.exe"],browser:["chrome.exe","msedge.exe","firefox.exe","opera.exe"],settings:["systemsettings.exe"],taskmgr:["taskmgr.exe"]};b.classList.toggle("running",(names[a]||[]).some(n=>running.includes(n)));});}catch(e){}}
$("start").addEventListener("click",()=>{$("start-menu").classList.toggle("hidden");if(!$("start-menu").classList.contains("hidden"))$("search").focus()});
$("home").addEventListener("click",()=>window.pywebview.api.show_launcher());
$("search").addEventListener("input",filterApps);
document.querySelectorAll("[data-app]").forEach(b=>{if(b.closest("#app-list"))return;b.addEventListener("click",()=>callApp(b.dataset.app))});
window.addEventListener("pywebviewready",async()=>{try{gameItems=await window.pywebview.api.games();renderApps();refresh();setInterval(refresh,4000)}catch(e){notify("Starting ASTRALAUNCHER…")}});
tick();setInterval(tick,1000);
document.addEventListener("keydown",e=>{if(e.key==="Escape")$("start-menu").classList.add("hidden")});
