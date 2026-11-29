import json
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from config import load_config, save_config

REPO = "jgzinhoooo/rafa-stuff-rooms-island"
INSTALL_DIR = Path(__file__).resolve().parents[1]
VERSION_FILE = INSTALL_DIR / "version.json"
RELEASE_API = f"https://api.github.com/repos/{REPO}/releases?per_page=20"
PRESERVE = {".venv", "config.json"}


def latest_release():
    request = urllib.request.Request(RELEASE_API, headers={"User-Agent": "Island-Updater"})
    with urllib.request.urlopen(request, timeout=12) as response:
        releases = json.load(response)
    candidates = [
        release for release in releases
        if not release.get("draft") and release.get("tag_name")
    ]
    return candidates[0] if candidates else None


def installed_version():
    try:
        return json.loads(VERSION_FILE.read_text(encoding="utf-8")).get("version", "0.0.0")
    except (OSError, ValueError, TypeError):
        return "0.0.0"


def version_key(value):
    return tuple(int(part) if part.isdigit() else 0 for part in value.lstrip("v").split("."))


def check_update():
    settings = load_config()
    updates = settings.get("updates", {})
    if not updates.get("auto_update", True):
        return False

    release = latest_release()
    if not release:
        return False

    remote = release.get("tag_name", "")
    force = bool(updates.get("force_update", False))
    if not remote:
        return False
    if not force and version_key(remote) <= version_key(installed_version()):
        return False

    asset = next((item for item in release.get("assets", [])
                  if item.get("name") == "Island-Windows.zip"), None)
    if not asset:
        return False

    with tempfile.TemporaryDirectory(prefix="island-update-") as temp:
        temp = Path(temp)
        archive = temp / "Island-Windows.zip"
        request = urllib.request.Request(
            asset["browser_download_url"],
            headers={"User-Agent": "Island-Updater"},
        )
        with urllib.request.urlopen(request, timeout=120) as response:
            archive.write_bytes(response.read())

        extracted = temp / "package"
        with zipfile.ZipFile(archive) as package:
            package.extractall(extracted)

        sources = [item for item in extracted.iterdir() if item.name not in PRESERVE]
        backup = temp / "backup"
        backup.mkdir()
        changed = []
        try:
            for source in sources:
                target = INSTALL_DIR / source.name
                if target.exists():
                    backup_target = backup / source.name
                    if target.is_dir():
                        shutil.copytree(target, backup_target)
                    else:
                        shutil.copy2(target, backup_target)
                changed.append(target)
                if source.is_dir():
                    if target.exists():
                        shutil.rmtree(target)
                    shutil.copytree(source, target)
                else:
                    shutil.copy2(source, target)
        except Exception:
            for target in changed:
                if target.is_dir():
                    shutil.rmtree(target, ignore_errors=True)
                elif target.exists():
                    target.unlink()
                old = backup / target.name
                if old.is_dir():
                    shutil.copytree(old, target)
                elif old.exists():
                    shutil.copy2(old, target)
            raise

    VERSION_FILE.write_text(
        json.dumps({"version": remote.lstrip("v")}, indent=2),
        encoding="utf-8",
    )
    settings["updates"]["force_update"] = False
    save_config(settings)
    return True


if __name__ == "__main__":
    try:
        check_update()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile):
        pass
