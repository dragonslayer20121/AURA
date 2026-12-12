const $=id=>document.getElementById(id);
let running=[];
let refreshBusy=false;
function tick(){
  const d=new Date();
  $("clock").innerHTML="<b>"+d.toLocaleTimeString([],{hour:"2-digit",minute:"2-digit",hour12:false})+"</b><small>"+d.toLocaleDateString([],{weekday:"short",day:"2-digit",month:"short"})+"</small>";
}
async function callApp(app){
  try{
    let r;
    if(app==="windows") r=await window.pywebview.api.switch_to_windows();
    else if(app==="browser") r=await window.pywebview.api.open_browser();
    else r=await window.pywebview.api.open_utility(app);
    if(r&&!r.ok) notify(r.error||"Could not open app.");
  }catch(e){notify("Launcher is starting…");}
}
function notify(msg){
  const t=$("toast");
  t.textContent=msg;
  t.classList.add("show");
  setTimeout(()=>t.classList.remove("show"),2200);
}
$("start").addEventListener("click",async()=>{
  try{await window.pywebview.api.set_startmenu_expanded(true);}
  catch(e){notify("Start menu is starting…");}
});
document.querySelectorAll(".pins [data-app],.tray [data-app]").forEach(b=>b.addEventListener("click",()=>callApp(b.dataset.app)));
function renderWindows(items){
  const host=$("running");
  const next=Array.isArray(items)?items:[];
  const signature=next.map(w=>w.hwnd+":"+w.title+":"+w.active+":"+w.minimized).join("|");
  if(host.dataset.signature===signature)return;
  host.dataset.signature=signature;
  host.replaceChildren();
  next.forEach(w=>{
    const b=document.createElement("button");
    b.type="button";
    b.textContent=w.title;
    b.title=w.title+" · "+w.process+(w.minimized?" · Minimized":"");
    b.classList.toggle("active",w.active);
    b.addEventListener("click",async()=>{
      try{
        const result=await window.pywebview.api.activate_window(w.hwnd);
        if(!result.ok)notify(result.error||"Could not switch to that window.");
        await refresh();
      }catch(e){notify("That application window is unavailable.");}
    });
    host.appendChild(b);
  });
}
async function refresh(){
  if(refreshBusy)return;
  refreshBusy=true;
  try{
    const s=await window.pywebview.api.system_stats();
    $("battery").textContent=s.battery===null?"AC":s.battery+"%"+(s.plugged?" +":"");
    running=await window.pywebview.api.running_apps();
    document.querySelectorAll(".pins [data-app]").forEach(b=>{
      const a=b.dataset.app;
      const names={explorer:["explorer.exe"],browser:["chrome.exe","msedge.exe","firefox.exe","opera.exe"],settings:["systemsettings.exe"],taskmgr:["taskmgr.exe"]};
      b.classList.toggle("running",(names[a]||[]).some(n=>running.includes(n)));
    });
    renderWindows(await window.pywebview.api.app_windows());
  }catch(e){}finally{refreshBusy=false;}
}
window.addEventListener("pywebviewready",()=>{refresh();setInterval(refresh,1800);});
tick();
setInterval(tick,1000);

["tray-control","tray-notify"].forEach(id=>{const b=document.getElementById(id);if(b)b.addEventListener("click",()=>{notify("Open the ASTRA desktop to use this panel.");window.pywebview.api.show_launcher()})});
document.getElementById("tray-recovery").addEventListener("click",async()=>{if(confirm("Close ASTRA and return to Windows?"))await window.pywebview.api.emergency_recovery()});
