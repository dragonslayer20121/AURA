from pathlib import Path
from PyInstaller.utils.hooks import collect_all, collect_submodules

ROOT = Path.cwd().resolve()  # GitHub Actions runs PyInstaller from the repository root
datas = []
binaries = []
hiddenimports = []

asset_extensions = {
    ".html", ".css", ".js", ".json", ".png", ".jpg", ".jpeg",
    ".webp", ".svg", ".ico", ".gif", ".woff", ".woff2", ".ttf"
}
excluded_dirs = {".git", ".github", "__pycache__", ".venv", "venv", "build", "dist", "Output"}
for path in ROOT.rglob("*"):
    relative = path.relative_to(ROOT)
    if not path.is_file() or any(part in excluded_dirs for part in relative.parts):
        continue
    if path.suffix.lower() in asset_extensions:
        datas.append((str(path), str(relative.parent)))

for package in ("webview", "psutil"):
    package_datas, package_binaries, package_hidden = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hidden

hiddenimports += collect_submodules("webview") + collect_submodules("psutil")

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="AstraLauncher",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)
coll = COLLECT(
    exe, a.binaries, a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="AstraLauncher",
)
