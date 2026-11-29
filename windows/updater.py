import json
import os
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

REPO = "jgzinhoooo/rafa-stuff-rooms-island"
INSTALL_DIR = Path(__file__).resolve().parents[1]
VERSION_FILE = INSTALL_DIR / "version.json"
RELEASE_API = f"https://api.github.com/repos/{REPO}/releases/latest"


def installed_version():
    try:
        return json.loads(VERSION_FILE.read_text(encoding="utf-8")).get("version", "0.0.0")
    except (OSError, ValueError, TypeError):
        return "0.0.0"


def version_key(value):
    return tuple(int(part) if part.isdigit() else 0 for part in value.lstrip("v").split("."))


def check_update():
    request = urllib.request.Request(RELEASE_API, headers={"User-Agent": "Island-Updater"})
    with urllib.request.urlopen(request, timeout=12) as response:
        release = json.load(response)
    if release.get("draft") or not release.get("tag_name"):
        return False
    remote = release["tag_name"]
    if version_key(remote) <= version_key(installed_version()):
        return False
    asset = next((item for item in release.get("assets", [])
                  if item.get("name") == "Island-Windows.zip"), None)
    if not asset:
        return False
    with tempfile.TemporaryDirectory(prefix="island-update-") as temp:
        archive = Path(temp) / "Island-Windows.zip"
        urllib.request.urlretrieve(asset["browser_download_url"], archive)
        extracted = Path(temp) / "package"
        with zipfile.ZipFile(archive) as package:
            package.extractall(extracted)
        for source in extracted.iterdir():
            target = INSTALL_DIR / source.name
            if source.name in {".venv", "config.json"}:
                continue
            if source.is_dir():
                if target.exists():
                    shutil.rmtree(target)
                shutil.copytree(source, target)
            else:
                shutil.copy2(source, target)
    VERSION_FILE.write_text(json.dumps({"version": remote.lstrip("v")}, indent=2), encoding="utf-8")
    return True


if __name__ == "__main__":
    try:
        check_update()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile):
        pass
