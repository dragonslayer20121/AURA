const $=id=>document.getElementById(id);
$("expand").addEventListener("click",()=>$("panel").classList.toggle("hidden"));
$("close").addEventListener("click",()=>$("panel").classList.add("hidden"));
async function launch(app){try{const r=app==="browser"?await window.pywebview.api.open_browser():await window.pywebview.api.open_utility(app);if(r&&!r.ok)$("now").textContent=r.error||"Unable to open app";}catch(e){$("now").textContent="ASTRALAUNCHER is starting…"}}
document.querySelectorAll("[data-app]").forEach(b=>b.addEventListener("click",()=>launch(b.dataset.app)));
async function stats(){try{const s=await window.pywebview.api.system_stats();$("cpu").textContent="CPU "+Math.round(s.cpu)+"%";$("ram").textContent="RAM "+Math.round(s.ram)+"%";$("battery").textContent=s.battery===null?"BAT AC":"BAT "+s.battery+"%";$("status").textContent="SYSTEM ONLINE";}catch(e){}}
window.addEventListener("pywebviewready",()=>{stats();setInterval(stats,5000)});
