import json
import os
import subprocess
import sys
import webbrowser
from pathlib import Path

import psutil
import webview

BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
GAMES_FILE = APP_DIR / "games.json"

def load_games():
    try:
        data = json.loads(GAMES_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []

def resource_path(name):
    candidate = APP_DIR / name
    return candidate if candidate.exists() else BASE_DIR / name

class ShellAPI:
    def __init__(self):
        self.window = None

    def system_stats(self):
        memory = psutil.virtual_memory()
        battery = psutil.sensors_battery()
        return {
            "cpu": psutil.cpu_percent(interval=0.15),
            "ram": memory.percent,
            "ram_used_gb": round(memory.used / (1024 ** 3), 1),
            "ram_total_gb": round(memory.total / (1024 ** 3), 1),
            "battery": round(battery.percent) if battery else None,
            "plugged": battery.power_plugged if battery else None,
        }

    def games(self):
        return load_games()

    def launch_path(self, path):
        if not isinstance(path, str) or not path.strip():
            return {"ok": False, "error": "No application path was provided."}
        target = os.path.expandvars(os.path.expanduser(path.strip().strip('"')))
        try:
            if target.lower().startswith(("ms-settings:", "shell:")) or os.path.exists(target):
                os.startfile(target)
            else:
                return {"ok": False, "error": "Path not found: " + target}
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def launch_game(self, game_id):
        for game in load_games():
            if str(game.get("id")) == str(game_id):
                return self.launch_path(game.get("path", ""))
        return {"ok": False, "error": "That game is not in games.json."}

    def open_utility(self, utility):
        commands = {
            "explorer": ["explorer.exe"],
            "taskmgr": ["taskmgr.exe"],
            "network": ["cmd", "/c", "start", "", "ms-settings:network"],
            "sound": ["cmd", "/c", "start", "", "ms-settings:sound"],
        }
        if utility not in commands:
            return {"ok": False, "error": "Unknown utility."}
        try:
            subprocess.Popen(commands[utility], shell=False)
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def open_browser(self, url="https://www.google.com"):
        if not isinstance(url, str) or not url.startswith(("https://", "http://")):
            url = "https://www.google.com"
        try:
            candidates = [
                os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
                os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
                os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
            ]
            chrome = next((p for p in candidates if os.path.isfile(p)), None)
            if chrome:
                subprocess.Popen([chrome, "--new-window", url], close_fds=True)
            else:
                webbrowser.open_new(url)
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def switch_to_windows(self):
        try:
            subprocess.Popen(["explorer.exe"], close_fds=True)
            if self.window:
                self.window.hide()
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def return_to_shell(self):
        if self.window:
            self.window.show()
            self.window.restore()
        return {"ok": True}

    def power_action(self, action):
        if action not in ("restart", "shutdown"):
            return {"ok": False, "error": "Unsupported power action."}
        try:
            command = ["shutdown", "/r" if action == "restart" else "/s", "/t", "30"]
            subprocess.Popen(command, close_fds=True)
            return {"ok": True, "message": "Scheduled in 30 seconds. Cancel with shutdown /a."}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def cancel_power_action(self):
        try:
            subprocess.Popen(["shutdown", "/a"], close_fds=True)
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

def main():
    api = ShellAPI()
    window = webview.create_window(
        "ASTRAVOID SHELL",
        str(resource_path("index.html")),
        js_api=api,
        frameless=True,
        fullscreen=True,
        easy_drag=False,
        background_color="#080a10",
        text_select=False,
    )
    api.window = window
    webview.start(debug=False, http_server=False)

if __name__ == "__main__":
    main()
