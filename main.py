import json
import os
import subprocess
import sys
import webbrowser
from pathlib import Path

import psutil
import webview

# In a PyInstaller build, bundled assets may live under _MEIPASS while
# user-editable files should live beside the executable.
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent


def resource_path(name):
    external = APP_DIR / name
    if external.exists():
        return external
    return BASE_DIR / name


def load_games():
    try:
        data = json.loads(resource_path("games.json").read_text(encoding="utf-8"))
        if not isinstance(data, list):
            return []
        valid = []
        seen = set()
        for game in data:
            if not isinstance(game, dict):
                continue
            game_id = str(game.get("id") or "").strip()
            title = str(game.get("title") or "").strip()
            path = str(game.get("path") or "").strip()
            if not game_id or not title or not path or game_id in seen:
                continue
            seen.add(game_id)
            valid.append({
                "id": game_id,
                "title": title,
                "subtitle": str(game.get("subtitle") or "Application"),
                "path": path,
                "cover": str(game.get("cover") or ""),
                "accent": str(game.get("accent") or "#a99bff"),
            })
        return valid
    except (OSError, json.JSONDecodeError):
        return []


class ShellAPI:
    def __init__(self):
        self.window = None

    def system_stats(self):
        memory = psutil.virtual_memory()
        try:
            battery = psutil.sensors_battery()
        except (AttributeError, NotImplementedError, OSError):
            battery = None
        return {
            "cpu": psutil.cpu_percent(interval=None),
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
            if target.lower().startswith(("ms-settings:", "shell:")):
                os.startfile(target)
            elif os.path.isfile(target):
                # Windows shortcuts need ShellExecute rather than CreateProcess.
                if target.lower().endswith(".lnk"):
                    os.startfile(target)
                else:
                    subprocess.Popen([target], cwd=str(Path(target).parent), close_fds=True)
            else:
                return {"ok": False, "error": "Executable or shortcut not found: " + target}
            return {"ok": True}
        except (OSError, ValueError) as exc:
            return {"ok": False, "error": str(exc)}

    def launch_game(self, game_id):
        for game in load_games():
            if game["id"] == str(game_id):
                return self.launch_path(game["path"])
        return {"ok": False, "error": "That game is not in games.json."}

    def open_utility(self, utility):
        commands = {
            "explorer": ["explorer.exe"],
            "taskmgr": ["taskmgr.exe"],
            "network": ["cmd.exe", "/c", "start", "", "ms-settings:network"],
            "sound": ["cmd.exe", "/c", "start", "", "ms-settings:sound"],
        }
        if utility not in commands:
            return {"ok": False, "error": "Unknown utility."}
        try:
            subprocess.Popen(commands[utility], shell=False, close_fds=True)
            return {"ok": True}
        except OSError as exc:
            return {"ok": False, "error": str(exc)}

    def open_browser(self, url="https://www.google.com"):
        if not isinstance(url, str) or not url.startswith(("https://", "http://")):
            url = "https://www.google.com"
        try:
            candidates = [
                os.path.expandvars(r"%ProgramFiles%\\Google\\Chrome\\Application\\chrome.exe"),
                os.path.expandvars(r"%ProgramFiles(x86)%\\Google\\Chrome\\Application\\chrome.exe"),
                os.path.expandvars(r"%LocalAppData%\\Google\\Chrome\\Application\\chrome.exe"),
            ]
            chrome = next((p for p in candidates if os.path.isfile(p)), None)
            if chrome:
                subprocess.Popen([chrome, "--new-window", url], close_fds=True)
            else:
                webbrowser.open_new(url)
            return {"ok": True}
        except OSError as exc:
            return {"ok": False, "error": str(exc)}

    def switch_to_windows(self):
        try:
            subprocess.Popen(["explorer.exe"], close_fds=True)
            if self.window:
                self.window.minimize()
            return {"ok": True, "message": "Windows desktop opened. Use Alt+Tab to return to ASTRAVOID."}
        except OSError as exc:
            return {"ok": False, "error": str(exc)}

    def power_action(self, action):
        if action not in ("restart", "shutdown"):
            return {"ok": False, "error": "Unsupported power action."}
        try:
            command = ["shutdown.exe", "/r" if action == "restart" else "/s", "/t", "30"]
            subprocess.Popen(command, close_fds=True)
            return {"ok": True, "message": "Scheduled in 30 seconds. Cancel with the Cancel power action button or run shutdown /a."}
        except OSError as exc:
            return {"ok": False, "error": str(exc)}

    def cancel_power_action(self):
        try:
            subprocess.Popen(["shutdown.exe", "/a"], close_fds=True)
            return {"ok": True, "message": "Scheduled power action cancelled."}
        except OSError as exc:
            return {"ok": False, "error": str(exc)}


def main():
    if sys.platform != "win32":
        raise SystemExit("ASTRAVOID SHELL currently supports Windows 10/11 only.")
    psutil.cpu_percent(interval=None)
    api = ShellAPI()
    window = webview.create_window(
        "ASTRAVOID SHELL",
        str(resource_path("index.html")),
        js_api=api,
        frameless=True,
        fullscreen=True,
        easy_drag=False,
        background_color="#080a12",
        text_select=False,
    )
    api.window = window
    webview.start(debug=False, http_server=False)


if __name__ == "__main__":
    main()
