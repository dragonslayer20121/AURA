const $=id=>document.getElementById(id);
let games=[],installed=[];
function launch(path){return window.pywebview.api.launch_app(path)}
function addButton(host,label,run,detail=""){
 const b=document.createElement("button");b.type="button";b.textContent=label;b.title=detail||label;
 b.addEventListener("click",async()=>{try{const r=await run();if(r&&!r.ok)alert(r.error||"Could not launch app.");await window.pywebview.api.set_startmenu_expanded(false)}catch(e){alert("Could not launch that app.")}});
 host.appendChild(b);return b;
}
function render(){
 const pinned=$("app-list"),all=$("installed-list");pinned.replaceChildren();all.replaceChildren();
 [["File Explorer","explorer"],["Browser","browser"],["Settings","settings"],["Task Manager","taskmgr"]].forEach(([n,a])=>addButton(pinned,n,()=>window.pywebview.api.open_utility(a)));
 games.forEach(g=>addButton(pinned,g.title,()=>window.pywebview.api.launch_game(g.id),g.subtitle||g.title));
 if(!installed.length){const p=document.createElement("p");p.className="loading";p.textContent="No Start Menu shortcuts found yet.";all.appendChild(p)}
 installed.forEach(app=>addButton(all,app.name,()=>launch(app.path),app.path));
 filter();
}
function filter(){
 const q=$("search").value.trim().toLocaleLowerCase();
 document.querySelectorAll("#app-list button,#installed-list button").forEach(b=>b.hidden=!b.textContent.toLocaleLowerCase().includes(q));
}
$("search").addEventListener("input",filter);
$("close").addEventListener("click",()=>window.pywebview.api.set_startmenu_expanded(false));
$("home").addEventListener("click",async()=>{await window.pywebview.api.set_startmenu_expanded(false);await window.pywebview.api.show_launcher()});
document.querySelectorAll(".foot [data-app]").forEach(b=>b.addEventListener("click",async()=>{const r=await window.pywebview.api.open_utility(b.dataset.app);if(!r.ok)alert(r.error);window.pywebview.api.set_startmenu_expanded(false)}));
window.addEventListener("pywebviewready",async()=>{try{[games,installed]=await Promise.all([window.pywebview.api.games(),window.pywebview.api.installed_apps()]);render()}catch(e){$("installed-list").textContent="App discovery is unavailable on this device."}});
document.addEventListener("keydown",e=>{if(e.key==="Escape")window.pywebview.api.set_startmenu_expanded(false)});
