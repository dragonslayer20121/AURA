import ctypes
import json
import os
import subprocess
import sys
import webbrowser
from ctypes import wintypes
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


def visible_app_windows():
    """Return visible, titled top-level windows belonging to other processes."""
    if sys.platform != "win32":
        return []
    user32 = ctypes.windll.user32
    own_pid = os.getpid()
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.restype = ctypes.c_int
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetWindowLongW.restype = wintypes.LONG
    user32.GetWindow.argtypes = [wintypes.HWND, ctypes.c_uint]
    user32.GetWindow.restype = wintypes.HWND
    user32.IsIconic.argtypes = [wintypes.HWND]
    user32.IsIconic.restype = wintypes.BOOL
    user32.EnumWindows.argtypes = [callback_type, wintypes.LPARAM]
    user32.EnumWindows.restype = wintypes.BOOL
    foreground = user32.GetForegroundWindow()
    windows = []

    def collect(hwnd, _):
        try:
            if not user32.IsWindowVisible(hwnd):
                return True
            title_length = user32.GetWindowTextLengthW(hwnd)
            if title_length <= 0:
                return True
            title_buffer = ctypes.create_unicode_buffer(title_length + 1)
            user32.GetWindowTextW(hwnd, title_buffer, title_length + 1)
            title = title_buffer.value.strip()
            if not title:
                return True
            process_id = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(process_id))
            if process_id.value == own_pid:
                return True
            ex_style = user32.GetWindowLongW(hwnd, -20)  # GWL_EXSTYLE
            if ex_style & 0x00000080:  # WS_EX_TOOLWINDOW
                return True
            if user32.GetWindow(hwnd, 4):  # GW_OWNER
                return True
            try:
                process_name = psutil.Process(process_id.value).name()
            except (psutil.Error, OSError):
                process_name = "Application"
            handle = int(hwnd)
            foreground_handle = int(foreground) if foreground else 0
            windows.append({
                "hwnd": handle,
                "title": title[:90],
                "process": process_name,
                "minimized": bool(user32.IsIconic(hwnd)),
                "active": handle == foreground_handle,
            })
        except (OSError, ValueError):
            pass
        return True

    callback = callback_type(collect)
    user32.EnumWindows(callback, 0)
    return windows


class ShellAPI:
    def __init__(self):
        self.main_window = None
        self.taskbar_window = None
        self.smartdock_window = None
        self.startmenu_window = None
        self.screen_width, self.screen_height = screen_size()

    def exit_desktop_mode(self):
        # Explorer remains the real Windows shell underneath ASTRA. Destroying
        # our overlay windows reveals the normal desktop without launching a
        # second Explorer window.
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
        return {
            "ok": True,
            "message": "Returned to the normal Windows desktop. Launch AstraLauncher.exe again to re-enter ASTRA mode."
        }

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

    def installed_apps(self):
        """Discover user-visible Start Menu shortcuts without changing the registry."""
        roots = [
            Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs",
            Path(os.environ.get("PROGRAMDATA", r"C:\\ProgramData")) / "Microsoft/Windows/Start Menu/Programs",
        ]
        found, seen = [], set()
        for root in roots:
            if not root.is_dir():
                continue
            for current, dirs, files in os.walk(root):
                dirs[:] = [d for d in dirs if not d.startswith(".")]
                for filename in files:
                    if not filename.lower().endswith((".lnk", ".url")):
                        continue
                    path = Path(current) / filename
                    try:
                        if not path.is_file():
                            continue
                        key = str(path.resolve()).casefold()
                        if key in seen:
                            continue
                        seen.add(key)
                        title = path.stem.strip()
                        if not title or title.casefold() in {"uninstall", "readme"}:
                            continue
                        found.append({"name": title, "path": str(path), "kind": "shortcut"})
                    except (OSError, PermissionError):
                        continue
                    if len(found) >= 250:
                        break
                if len(found) >= 250:
                    break
            if len(found) >= 250:
                break
        found.sort(key=lambda item: item["name"].casefold())
        return found

    def desktop_items(self):
        """Return shortcuts from the personal and public Windows desktop folders."""
        roots = [
            Path(os.environ.get("USERPROFILE", "")) / "Desktop",
            Path(os.environ.get("PUBLIC", r"C:\\Users\\Public")) / "Desktop",
        ]
        items, seen = [], set()
        for root in roots:
            if not root.is_dir():
                continue
            try:
                entries = sorted(root.iterdir(), key=lambda p: p.name.casefold())
            except OSError:
                continue
            for path in entries:
                if path.suffix.lower() not in (".lnk", ".url") or not path.is_file():
                    continue
                key = str(path).casefold()
                if key in seen:
                    continue
                seen.add(key)
                items.append({"name": path.stem, "path": str(path)})
        return items[:40]

    def launch_app(self, path):
        return self.launch_path(path)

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

    def app_windows(self):
        try:
            return visible_app_windows()
        except Exception:
            return []

    def activate_window(self, hwnd):
        """Toggle a taskbar window between restore/activate and minimize."""
        try:
            handle = int(hwnd)
            user32 = ctypes.windll.user32
            hwnd = wintypes.HWND(handle)
            user32.GetForegroundWindow.restype = wintypes.HWND
            user32.IsWindow.argtypes = [wintypes.HWND]
            user32.IsWindow.restype = wintypes.BOOL
            user32.IsIconic.argtypes = [wintypes.HWND]
            user32.IsIconic.restype = wintypes.BOOL
            user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
            user32.ShowWindow.restype = wintypes.BOOL
            user32.BringWindowToTop.argtypes = [wintypes.HWND]
            user32.BringWindowToTop.restype = wintypes.BOOL
            user32.SetForegroundWindow.argtypes = [wintypes.HWND]
            user32.SetForegroundWindow.restype = wintypes.BOOL
            if not user32.IsWindow(hwnd):
                return {"ok": False, "error": "That application window is no longer available."}
            foreground = user32.GetForegroundWindow()
            if foreground and int(foreground) == handle and not user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, 6)  # SW_MINIMIZE
            else:
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE
                user32.BringWindowToTop(hwnd)
                user32.SetForegroundWindow(hwnd)
            return {"ok": True}
        except (OSError, TypeError, ValueError) as exc:
            return {"ok": False, "error": str(exc)}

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
                if target.lower().endswith((".lnk", ".url")):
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

    def browse_directory(self, path=""):
        """Read-only directory listing for ASTRA's lightweight file browser."""
        try:
            raw = str(path or os.path.expanduser("~")).strip()
            target = Path(os.path.expandvars(raw)).expanduser().resolve()
            if not target.exists() or not target.is_dir():
                return {"ok": False, "error": "Folder not found or access denied."}
            entries = []
            with os.scandir(target) as scan:
                for entry in scan:
                    if entry.name.startswith("$") or entry.name in (".", ".."):
                        continue
                    try:
                        is_dir = entry.is_dir(follow_symlinks=False)
                        stat = entry.stat(follow_symlinks=False)
                        entries.append({
                            "name": entry.name, "path": entry.path, "directory": is_dir,
                            "size": None if is_dir else stat.st_size,
                        })
                    except OSError:
                        continue
            entries.sort(key=lambda item: (not item["directory"], item["name"].casefold()))
            return {"ok": True, "path": str(target), "parent": str(target.parent) if target.parent != target else None, "items": entries[:250]}
        except (OSError, ValueError, PermissionError) as exc:
            return {"ok": False, "error": str(exc)}

    def create_recovery_tool(self):
        """Create a separate desktop BAT that closes ASTRA and restores Explorer."""
        try:
            desktop = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Desktop"
            desktop.mkdir(parents=True, exist_ok=True)
            target = desktop / "ASTRA Emergency Recovery.bat"
            content = (
                "@echo off\r\n"
                "title ASTRA Emergency Recovery\r\n"
                "echo Closing ASTRA and restoring the normal Windows desktop...\r\n"
                "taskkill /IM AstraLauncher.exe /F >nul 2>&1\r\n"
                "start \"\" explorer.exe\r\n"
                "echo Windows Explorer has been started.\r\n"
                "timeout /t 3 >nul\r\n"
            )
            target.write_text(content, encoding="utf-8")
            return {"ok": True, "path": str(target)}
        except OSError as exc:
            return {"ok": False, "error": str(exc)}

    def emergency_recovery(self):
        """Close only ASTRA windows; leave Explorer and user applications alone."""
        try:
            explorer_running = any(
                (proc.info.get("name") or "").casefold() == "explorer.exe"
                for proc in psutil.process_iter(["name"])
            )
            if not explorer_running:
                subprocess.Popen(["explorer.exe"], close_fds=True)
        except (OSError, psutil.Error):
            pass
        return self.exit_desktop_mode()

    def open_quick_setting(self, setting):
        allowed = {"network": "ms-settings:network", "sound": "ms-settings:sound",
                   "display": "ms-settings:display", "bluetooth": "ms-settings:bluetooth",
                   "notifications": "ms-settings:notifications", "personalization": "ms-settings:personalization"}
        if setting not in allowed:
            return {"ok": False, "error": "Unknown quick setting."}
        try:
            os.startfile(allowed[setting])
            return {"ok": True}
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
        background_color="#000000", text_select=False,
    )
    startmenu_window = webview.create_window(
        "ASTRALAUNCHER Start", str(resource_path("startmenu.html")), js_api=api,
        width=430, height=610, x=14, y=max(0, height - 686),
        frameless=True, on_top=True, easy_drag=False, transparent=True, hidden=True,
        background_color="#000000", text_select=False,
    )
    smartdock_window = webview.create_window(
        "ASTRALAUNCHER Smart Dock", str(resource_path("smartdock.html")), js_api=api,
        width=390, height=66, x=max(0, (width - 390) // 2), y=10,
        frameless=True, on_top=True, easy_drag=False, transparent=True,
        background_color="#000000", text_select=False,
    )
    api.main_window = main_window
    api.taskbar_window = taskbar_window
    api.smartdock_window = smartdock_window
    api.startmenu_window = startmenu_window
    webview.start(debug=False, http_server=False)


if __name__ == "__main__":
    main()
