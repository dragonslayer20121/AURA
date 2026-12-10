import json, os, subprocess, sys
from pathlib import Path
import psutil, webview

if getattr(sys,"frozen",False):
    RESOURCE_DIR=Path(getattr(sys,"_MEIPASS",Path(sys.executable).resolve().parent))
    APP_DIR=Path(sys.executable).resolve().parent
else:
    RESOURCE_DIR=APP_DIR=Path(__file__).resolve().parent
GAMES_FILE=APP_DIR/"games.json"
if not GAMES_FILE.exists() and (RESOURCE_DIR/"games.json").exists():
    GAMES_FILE.write_text((RESOURCE_DIR/"games.json").read_text(encoding="utf-8"),encoding="utf-8")

def read_games():
    try:
        data=json.loads(GAMES_FILE.read_text(encoding="utf-8"))
        return data.get("games",[]) if isinstance(data.get("games",[]),list) else []
    except (OSError,json.JSONDecodeError):
        return []

class ShellAPI:
    def __init__(self): self.window=None
    def get_initial_data(self): return {"games":read_games()}
    def get_stats(self):
        battery=psutil.sensors_battery()
        return {"cpu":psutil.cpu_percent(interval=None),"ram":psutil.virtual_memory().percent,
                "battery":round(battery.percent) if battery else None,
                "plugged_in":battery.power_plugged if battery else None}
    def launch_game(self,path):
        try:
            target=Path(path).expanduser()
            if not target.is_absolute(): target=(APP_DIR/target).resolve()
            if not target.is_file(): return {"ok":False,"error":f"Executable not found: {target}"}
            subprocess.Popen([str(target)],cwd=str(target.parent))
            return {"ok":True}
        except Exception as exc: return {"ok":False,"error":str(exc)}
    def _open(self,command):
        try: subprocess.Popen(command); return {"ok":True}
        except Exception as exc: return {"ok":False,"error":str(exc)}
    def open_explorer(self): return self._open(["explorer.exe"])
    def open_task_manager(self): return self._open(["taskmgr.exe"])
    def open_settings(self,page):
        try: os.startfile("ms-settings:sound" if page=="sound" else "ms-settings:network"); return {"ok":True}
        except Exception as exc: return {"ok":False,"error":str(exc)}
    def return_to_windows(self):
        result=self.open_explorer()
        if result["ok"] and self.window: self.window.destroy()
        return result
    def power_action(self,action):
        commands={"restart":["shutdown.exe","/r","/t","10"],"shutdown":["shutdown.exe","/s","/t","10"]}
        if action not in commands: return {"ok":False,"error":"Unsupported power action."}
        try:
            subprocess.Popen(commands[action],creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            return {"ok":True,"message":"Scheduled in 10 seconds. Run shutdown /a to cancel."}
        except Exception as exc: return {"ok":False,"error":str(exc)}

if __name__=="__main__":
    if sys.platform!="win32": raise SystemExit("ASTRAVOID SHELL is designed for Windows 10/11.")
    api=ShellAPI()
    window=webview.create_window("ASTRAVOID SHELL",str(RESOURCE_DIR/"index.html"),js_api=api,
        fullscreen=True,frameless=True,easy_drag=False,background_color="#080b12")
    api.window=window
    webview.start(debug=False)
