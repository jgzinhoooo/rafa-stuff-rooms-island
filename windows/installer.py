import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

REPO = "jgzinhoooo/rafa-stuff-rooms-island"
INSTALL_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Rafa Stuff Rooms" / "Island"
RELEASE_API = f"https://api.github.com/repos/{REPO}/releases/latest"


def download_package():
    request = urllib.request.Request(RELEASE_API, headers={"User-Agent": "Island-Installer"})
    with urllib.request.urlopen(request, timeout=30) as response:
        release = json.load(response)
    asset = next((item for item in release.get("assets", [])
                  if item.get("name") == "Island-Windows.zip"), None)
    if not asset:
        raise RuntimeError("A release ainda não possui o pacote Island-Windows.zip.")
    with tempfile.TemporaryDirectory(prefix="island-installer-") as temp:
        archive = Path(temp) / "Island-Windows.zip"
        urllib.request.urlretrieve(asset["browser_download_url"], archive)
        if INSTALL_DIR.exists():
            shutil.rmtree(INSTALL_DIR)
        INSTALL_DIR.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive) as package:
            package.extractall(INSTALL_DIR)


def create_shortcuts():
    start_menu = Path(os.environ.get("APPDATA", Path.home())) /         "Microsoft/Windows/Start Menu/Programs/Rafa Stuff Rooms"
    start_menu.mkdir(parents=True, exist_ok=True)
    cmd = INSTALL_DIR / "Island-Config.cmd"
    island = INSTALL_DIR / "Iniciar-Windows.cmd"
    (start_menu / "Island Config.cmd").write_text(
        f'@echo off\ncd /d "{INSTALL_DIR}"\ncall "{cmd}"\n', encoding="utf-8")
    (start_menu / "Island.cmd").write_text(
        f'@echo off\ncd /d "{INSTALL_DIR}"\ncall "{island}"\n', encoding="utf-8")


def install():
    try:
        install_button.config(state="disabled", text="Baixando...")
        app.update_idletasks()
        download_package()
        create_shortcuts()
        messagebox.showinfo(
            "Island Installer",
            "Island instalada com sucesso!\n\n"
            "Os atalhos da Island e do Island Config foram criados no menu Iniciar."
        )
    except Exception as exc:
        messagebox.showerror("Island Installer", f"Não foi possível instalar:\n\n{exc}")
    finally:
        install_button.config(state="normal", text="Instalar / atualizar")


app = tk.Tk()
app.title("Island Installer")
app.geometry("520x340")
app.resizable(False, False)
app.configure(bg="#11131a")
tk.Label(app, text="Island Installer", fg="#8ff0bb", bg="#11131a",
         font=("Segoe UI", 25, "bold")).pack(pady=(42, 8))
tk.Label(app, text="Baixa a versão mais recente diretamente do GitHub.",
         fg="#d9dee8", bg="#11131a", font=("Segoe UI", 11)).pack()
tk.Label(app, text="A Island e o Island Config serão instalados automaticamente.",
         fg="#9da4b3", bg="#11131a", font=("Segoe UI", 9)).pack(pady=(6, 30))
install_button = tk.Button(app, text="Instalar / atualizar", command=install,
                           bg="#8ff0bb", fg="#11131a", relief="flat",
                           font=("Segoe UI", 11, "bold"), padx=22, pady=12)
install_button.pack()
tk.Button(app, text="Fechar", command=app.destroy, bg="#20242e", fg="#e9edf2",
          relief="flat", padx=20, pady=9).pack(pady=12)
app.mainloop()
