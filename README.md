# ASTRAVOID SHELL

A lightweight Windows fullscreen game launcher and focus workspace built with Python, pywebview, psutil, HTML, CSS and vanilla JavaScript.

## Requirements
- Windows 10/11
- Python 3.10+
- WebView2 Runtime

## Install and run
\`\`\`powershell
py -m pip install -r requirements.txt
py main.py
\`\`\`

## Configure games
Edit games.json. Each item needs a unique id, a title, and a path to an executable or Windows .lnk shortcut. Environment variables such as %AppData% and %ProgramFiles% are supported. A folder path is not launchable; set the actual application or shortcut path.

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

Shortcuts launch apps normally. They do not conceal activity from Windows, task management, or other users.

## Safety
The Windows button opens the regular Windows desktop and minimizes ASTRAVOID. Use Alt+Tab to return to the shell. Restart and shutdown ask for confirmation and schedule the action 30 seconds ahead so it can be cancelled with shutdown /a.

This is a fullscreen launcher, not an Explorer shell replacement. It does not replace the Windows logon shell or disable Explorer. Keep Windows Explorer available.

## Package
\`\`\`powershell
py -m pip install pyinstaller
py -m PyInstaller --noconfirm --clean --onedir --windowed --name AstravoidShell --add-data "index.html;." --add-data "style.css;." --add-data "app.js;." --add-data "games.json;." main.py
\`\`\`
Keep games.json beside the packaged executable so the library can be edited.
