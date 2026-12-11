# ASTRALAUNCHER

A lightweight Windows desktop launcher with a separate always-on-top taskbar, floating Smart Dock, game library and focus workspace. Built with Python, pywebview, psutil, HTML, CSS and vanilla JavaScript.

## Features
- Fullscreen desktop-style launcher with a minimal glass/neon interface.
- Separate bottom taskbar with Start menu, app search, pinned shortcuts and basic running-app indicators.
- Floating top-centre Smart Dock with quick app controls and CPU/RAM/battery status.
- Game library configured through games.json.
- Study mode and a 25-minute focus timer.
- ASTRA desktop remains running when external apps open; apps appear in front of it.
- One-click **Return to Windows** control hides ASTRA windows and reveals the normal Windows desktop.
- Windows Explorer is never disabled, terminated or replaced; if ASTRA closes unexpectedly, the normal Windows desktop remains the recovery fallback.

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
ASTRALAUNCHER provides a full-screen desktop-style experience while leaving the Windows Explorer shell intact underneath. It does not modify the Winlogon Shell setting, disable Explorer, or replace Windows system components. Use **Return to Windows** on the ASTRA taskbar to hide ASTRA and reveal the regular desktop. If ASTRA crashes, Windows remains available; launch AstraLauncher.exe again to re-enter ASTRA mode. This is a reversible desktop overlay, not a permanent Windows logon-shell replacement. Restart and shutdown are scheduled 30 seconds ahead so they can be cancelled with shutdown /a.

## Build
The GitHub Actions workflow builds a Windows folder package. Extract the ZIP and double-click AstraLauncher.exe. Keep the complete folder together and edit games.json beside the executable to configure games.
