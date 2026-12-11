import ctypes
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


def resource_path(name):
    external = APP_DIR / name
    return external if external.exists() else BASE_DIR / name


def load_games():
    try:
        data = json.loads(resource_path("games.json").read_text(encoding="utf-8"))
        if not isinstance(data, list):
            return []
        valid, seen = [], set()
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
                "id": game_id, "title": title,
                "subtitle": str(game.get("subtitle") or "Application"),
                "path": path, "cover": str(game.get("cover") or ""),
                "accent": str(game.get("accent") or "#a99bff"),
            })
        return valid
    except (OSError, json.JSONDecodeError):
        return []


def screen_size():
    try:
        user32 = ctypes.windll.user32
        return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    except Exception:
        return 1366, 768


class ShellAPI:
    def __init__(self):
        self.main_window = None
        self.taskbar_window = None
        self.smartdock_window = None
        self.startmenu_window = None
        self.screen_width, self.screen_height = screen_size()

    def exit_desktop_mode(self):
        # Start Explorer first, then close every ASTRA window. Windows Explorer
        # remains the real Windows shell and is never terminated or modified.
        try:
            subprocess.Popen(["explorer.exe"], close_fds=True)
        except OSError as exc:
            return {"ok": False, "error": str(exc)}

        # Close overlays before the main window so the pywebview event loop can
        # exit after the final window is destroyed. A failed close falls back
        # to hiding that window, preserving access to the Windows desktop.
        for window in (self.startmenu_window, self.smartdock_window, self.taskbar_window, self.main_window):
            try:
                if window:
                    window.destroy()
            except Exception:
                try:
                    if window:
                        window.hide()
                except Exception:
                    pass

        return {"ok": True, "message": "Returned to the normal Windows desktop. Launch AstraLauncher.exe again to re-enter ASTRA mode."}

    def switch_to_windows(self):
        return self.exit_desktop_mode()

    def set_taskbar_expanded(self, expanded):
        try:
            if self.taskbar_window:
                height = 450 if expanded else 76
                self.taskbar_window.resize(self.screen_width, height)
                self.taskbar_window.move(0, self.screen_height - height)
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def set_startmenu_expanded(self, expanded):
        try:
            if self.startmenu_window:
                if expanded:
                    self.startmenu_window.show()
                else:
                    self.startmenu_window.hide()
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def set_smartdock_expanded(self, expanded):
        try:
            if self.smartdock_window:
                height = 286 if expanded else 66
                self.smartdock_window.resize(390, height)
                self.smartdock_window.move(max(0, (self.screen_width - 390) // 2), 10)
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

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

    def running_apps(self):
        names = set()
        try:
            for proc in psutil.process_iter(["name"]):
                name = proc.info.get("name")
                if name:
                    names.add(name.lower())
        except (psutil.Error, OSError):
            pass
        return sorted(names)

    def show_launcher(self):
        try:
            if self.main_window:
                self.main_window.restore()
                self.main_window.show()
            return {"ok": True}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def launch_path(self, path):
        if not isinstance(path, str) or not path.strip():
            return {"ok": False, "error": "No application path was provided."}
        target = os.path.expandvars(os.path.expanduser(path.strip().strip('"')))
        try:
            if target.lower().startswith(("ms-settings:", "shell:")):
                os.startfile(target)
            elif os.path.isfile(target):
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
        return {"ok": False, "error": "That app is not in games.json."}

    def open_utility(self, utility):
        commands = {
            "explorer": ["explorer.exe"],
            "taskmgr": ["taskmgr.exe"],
            "network": ["cmd.exe", "/c", "start", "", "ms-settings:network"],
            "sound": ["cmd.exe", "/c", "start", "", "ms-settings:sound"],
            "display": ["cmd.exe", "/c", "start", "", "ms-settings:display"],
            "settings": ["cmd.exe", "/c", "start", "", "ms-settings:"],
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
        except OSError as exc:
            return {"ok": False, "error": str(exc)}

    def switch_to_windows(self):
        try:
            subprocess.Popen(["explorer.exe"], close_fds=True)
            return {"ok": True, "message": "Windows desktop opened. Use Alt+Tab to return."}
        except OSError as exc:
            return {"ok": False, "error": str(exc)}

    def power_action(self, action):
        if action not in ("restart", "shutdown"):
            return {"ok": False, "error": "Unsupported power action."}
        try:
            subprocess.Popen(["shutdown.exe", "/r" if action == "restart" else "/s", "/t", "30"], close_fds=True)
            return {"ok": True, "message": "Scheduled in 30 seconds. Cancel with shutdown /a."}
        except OSError as exc:
            return {"ok": False, "error": str(exc)}


def main():
    if sys.platform != "win32":
        raise SystemExit("ASTRALAUNCHER supports Windows 10/11 only.")
    psutil.cpu_percent(interval=None)
    api = ShellAPI()
    width, height = screen_size()

    main_window = webview.create_window(
        "ASTRALAUNCHER", str(resource_path("index.html")), js_api=api,
        frameless=True, fullscreen=True, easy_drag=False,
        background_color="#080a12", text_select=False,
    )
    taskbar_window = webview.create_window(
        "ASTRALAUNCHER Taskbar", str(resource_path("taskbar.html")), js_api=api,
        width=width, height=76, x=0, y=height - 76,
        frameless=True, on_top=True, easy_drag=False, transparent=True,
        background_color="#00000000", text_select=False,
    )
    startmenu_window = webview.create_window(
        "ASTRALAUNCHER Start", str(resource_path("startmenu.html")), js_api=api,
        width=370, height=420, x=14, y=max(0, height - 496),
        frameless=True, on_top=True, easy_drag=False, transparent=True, hidden=True,
        background_color="#00000000", text_select=False,
    )
    smartdock_window = webview.create_window(
        "ASTRALAUNCHER Smart Dock", str(resource_path("smartdock.html")), js_api=api,
        width=390, height=66, x=max(0, (width - 390) // 2), y=10,
        frameless=True, on_top=True, easy_drag=False, transparent=True,
        background_color="#00000000", text_select=False,
    )
    api.main_window = main_window
    api.taskbar_window = taskbar_window
    api.smartdock_window = smartdock_window
    api.startmenu_window = startmenu_window
    webview.start(debug=False, http_server=False)


if __name__ == "__main__":
    main()
