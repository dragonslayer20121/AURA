# ASTRALAUNCHER

A lightweight Windows desktop launcher with a separate always-on-top taskbar, floating Smart Dock, game library and focus workspace. Built with Python, pywebview, psutil, HTML, CSS and vanilla JavaScript.

## Features
- Fullscreen desktop-style launcher with a minimal glass/neon interface.
- Separate bottom taskbar with Start menu, app search, pinned shortcuts and basic running-app indicators.
- Floating top-centre Smart Dock with quick app controls and CPU/RAM/battery status.
- Game library configured through games.json.
- Study mode and a 25-minute focus timer.
- Launcher minimises when an external app is opened; the taskbar and Smart Dock remain above other windows.

## Requirements
- Windows 10/11
- Python 3.10+
- WebView2 Runtime

## Run from source
\`\`\`powershell
py -m pip install -r requirements.txt
py main.py
\`\`\`

## Configure games
Edit games.json. Each item needs a unique id, title and path to an executable or Windows .lnk shortcut. Environment variables such as %AppData% and %ProgramFiles% are supported.

\`\`\`json
[
  {
    "id": "minecraft",
    "title": "Minecraft",
    "subtitle": "Sandbox",
    "path": "C:/Games/Minecraft/Launcher.exe",
    "cover": "assets/covers/minecraft.jpg",
    "accent": "#8fcf9b"
  }
]
\`\`\`

## Study mode shortcuts
- Ctrl + Alt + S: toggle Study mode
- Ctrl + Alt + B: open Chrome or the default browser
- Ctrl + Alt + G: launch the first configured game

## Safety and Windows compatibility
ASTRALAUNCHER is a desktop launcher, not a replacement for the Windows Explorer shell. It does not disable Explorer or change the Windows logon shell. Keep Windows Explorer available. Restart and shutdown require confirmation and are scheduled 30 seconds ahead.

## Build
The GitHub Actions workflow builds a Windows folder package. Extract the ZIP and double-click AstraLauncher.exe. Keep the complete folder together and edit games.json beside the executable to configure games.
