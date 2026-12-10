# ASTRAVOID SHELL

A lightweight fullscreen Windows gaming launcher built with Python, pywebview, psutil, HTML, CSS and vanilla JavaScript.

## Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer
- Microsoft Edge WebView2 Runtime (normally present on Windows 11)

## Run from source

Open PowerShell in this repository and run:

```powershell
py -m pip install -r requirements.txt
py main.py
```

## Add games and apps

Edit `games.json`:

```json
{
  "games": [
    {
      "title": "Minecraft",
      "path": "C:\\Games\\Minecraft\\MinecraftLauncher.exe",
      "cover": "assets/minecraft.jpg",
      "type": "SANDBOX"
    }
  ]
}
```

Use double backslashes in Windows paths. The cover field is optional and accepts a relative path, absolute path or image URL. Relative executable paths resolve from the application folder.

## Build a standalone Windows app

```powershell
py -m pip install pyinstaller
py -m PyInstaller --noconfirm --clean --onedir --windowed --name AstravoidShell --add-data "index.html;." --add-data "style.css;." --add-data "app.js;." --add-data "games.json;." main.py
```

The output is in `dist/AstravoidShell`. Keep the editable `games.json` beside the executable folder when distributing.

## Controls

- Mouse: click a game card or dock button
- Left / Right arrows: move through game cards
- Enter: launch the selected game

## Safety

ASTRAVOID SHELL is a fullscreen launcher, not a replacement for the Windows logon shell. It does not edit the registry, disable Explorer, or change Windows services. The Windows Desktop button opens Explorer and closes the launcher. Restart and shutdown require confirmation and use a 10-second delay; run `shutdown /a` to cancel a scheduled action.
