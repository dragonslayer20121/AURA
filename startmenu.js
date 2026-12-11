const $=id=>document.getElementById(id);let games=[];
function add(label,app){const b=document.createElement("button");b.textContent=label;b.addEventListener("click",async()=>{try{if(app.startsWith("game:")){const r=await window.pywebview.api.launch_game(app.slice(5));if(!r.ok)alert(r.error)}else if(app==="browser")await window.pywebview.api.open_browser();else await window.pywebview.api.open_utility(app);window.pywebview.api.set_startmenu_expanded(false)}catch(e){}});$("app-list").appendChild(b)}
function render(){const list=$("app-list");list.replaceChildren();[["File Explorer","explorer"],["Browser","browser"],["Settings","settings"],["Task Manager","taskmgr"],...games.map(g=>[g.title,"game:"+g.id])].forEach(([n,a])=>add(n,a))}
$("search").addEventListener("input",()=>{const q=$("search").value.toLowerCase();$("app-list").querySelectorAll("button").forEach(b=>b.hidden=!b.textContent.toLowerCase().includes(q))});
$("close").addEventListener("click",()=>window.pywebview.api.set_startmenu_expanded(false));
$("home").addEventListener("click",async()=>{await window.pywebview.api.set_startmenu_expanded(false);await window.pywebview.api.show_launcher()});
document.querySelectorAll(".foot [data-app]").forEach(b=>b.addEventListener("click",async()=>{const a=b.dataset.app;if(a==="browser")await window.pywebview.api.open_browser();else await window.pywebview.api.open_utility(a);window.pywebview.api.set_startmenu_expanded(false)}));
window.addEventListener("pywebviewready",async()=>{try{games=await window.pywebview.api.games();render()}catch(e){}});
document.addEventListener("keydown",e=>{if(e.key==="Escape")window.pywebview.api.set_startmenu_expanded(false)});
