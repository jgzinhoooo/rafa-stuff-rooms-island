import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

from config import load_config, save_config

REPO = "jgzinhoooo/rafa-stuff-rooms-island"
RELEASE_API = f"https://api.github.com/repos/{REPO}/releases?per_page=20"


def _version_key(value):
    numbers = re.findall(r"\d+", str(value or ""))
    return tuple(int(number) for number in numbers[:4]) or (0,)


def _current_version(resource_root):
    try:
        data = json.loads((resource_root / "version.json").read_text(encoding="utf-8"))
        return str(data.get("version", "0.0.0"))
    except (OSError, ValueError, TypeError):
        return "0.0.0"


def _latest_release():
    request = urllib.request.Request(
        RELEASE_API,
        headers={"User-Agent": "Island-Updater", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        releases = json.load(response)

    for release in releases:
        if release.get("draft") or not release.get("tag_name"):
            continue
        asset = next(
            (item for item in release.get("assets", [])
             if item.get("name") == "Island-Windows.zip"),
            None,
        )
        if asset:
            return release, asset
    return None, None


def _schedule_replace(install_dir, stage_dir, temp_dir):
    script = Path(temp_dir) / "apply-island-update.cmd"
    stage = str(stage_dir)
    target = str(install_dir)
    script.write_text(
        "@echo off\n"
        "setlocal\n"
        "timeout /t 2 /nobreak >nul\n"
        f'robocopy "{stage}" "{target}" /E /IS /IT /R:10 /W:1 >nul\n'
        f'start "" "{target}\\Island.exe"\n'
        f'rmdir /s /q "{stage}" >nul 2>nul\n'
        'del "%~f0" >nul 2>nul\n',
        encoding="utf-8",
    )
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    subprocess.Popen(
        ["cmd.exe", "/d", "/c", "call", str(script)],
        cwd=str(install_dir),
        creationflags=flags,
    )


def check_for_update(resource_root, install_dir):
    """Download a newer public release and schedule a safe replacement."""
    if os.name != "nt":
        return False

    settings = load_config()
    updates = settings.get("updates", {})
    if not updates.get("auto_update", True):
        return False
    force_update = bool(updates.get("force_update", False))

    try:
        release, asset = _latest_release()
        if not release or not asset:
            return False

        current = _current_version(resource_root)
        remote = str(release.get("tag_name", "")).lstrip("vV")
        if _version_key(remote) < _version_key(current):
            return False
        if _version_key(remote) == _version_key(current) and not force_update:
            return False

        if force_update:
            settings["updates"]["force_update"] = False
            save_config(settings)

        temp_dir = Path(tempfile.mkdtemp(prefix="island-update-"))
        archive = temp_dir / "Island-Windows.zip"
        stage_dir = temp_dir / "stage"
        request = urllib.request.Request(
            asset["browser_download_url"],
            headers={"User-Agent": "Island-Updater"},
        )
        with urllib.request.urlopen(request, timeout=180) as response:
            archive.write_bytes(response.read())

        with zipfile.ZipFile(archive) as package:
            package.extractall(stage_dir)

        if not (stage_dir / "Island.exe").is_file():
            shutil.rmtree(temp_dir, ignore_errors=True)
            return False

        _schedule_replace(install_dir, stage_dir, temp_dir)
        return True
    except (OSError, ValueError, TypeError, urllib.error.URLError, zipfile.BadZipFile):
        return False
