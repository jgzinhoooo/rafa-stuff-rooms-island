import os
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

# When compiled, the executable lives beside the project package.
ROOT = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
PYTHON = VENV / "Scripts" / "python.exe"


def run(command):
    return subprocess.run(command, cwd=ROOT, check=False)


def install():
    try:
        if not PYTHON.exists():
            result = run([sys.executable, "-m", "venv", str(VENV)])
            if result.returncode:
                raise RuntimeError("Não foi possível criar o ambiente Python.")
        result = run([str(PYTHON), "-m", "pip", "install", "-r", "windows/requirements.txt"])
        if result.returncode:
            raise RuntimeError("Não foi possível instalar as dependências.")
        shortcut = Path(os.environ.get("APPDATA", Path.home())) / "Microsoft/Windows/Start Menu/Programs/Rafa Stuff Rooms"
        shortcut.mkdir(parents=True, exist_ok=True)
        (shortcut / "Island Config.cmd").write_text(
            f'@echo off\ncd /d "{ROOT}"\n"{PYTHON}" windows\\config_app.py\n', encoding="utf-8")
        (shortcut / "Island.cmd").write_text(
            f'@echo off\ncd /d "{ROOT}"\n"{PYTHON}" windows\\main.py\n', encoding="utf-8")
        messagebox.showinfo("Island Installer", "Instalação concluída. Os atalhos foram criados no menu Iniciar.")
    except (OSError, RuntimeError) as exc:
        messagebox.showerror("Island Installer", str(exc))


app = tk.Tk()
app.title("Island Installer")
app.geometry("500x320")
app.resizable(False, False)
app.configure(bg="#11131a")
tk.Label(app, text="Island Installer", fg="#8ff0bb", bg="#11131a",
         font=("Segoe UI", 25, "bold")).pack(pady=(42, 8))
tk.Label(app, text="Configure e instale o Rafa Stuff Rooms Island.",
         fg="#d9dee8", bg="#11131a", font=("Segoe UI", 11)).pack()
tk.Label(app, text="O instalador cria o ambiente, instala as dependências e cria atalhos.",
         fg="#9da4b3", bg="#11131a", font=("Segoe UI", 9)).pack(pady=(6, 30))
tk.Button(app, text="Instalar / atualizar", command=install, bg="#8ff0bb", fg="#11131a",
          relief="flat", font=("Segoe UI", 11, "bold"), padx=22, pady=12).pack()
tk.Button(app, text="Abrir Island Config", command=lambda: subprocess.Popen(
    [str(PYTHON), str(ROOT / "windows/config_app.py")]) if PYTHON.exists() else install(),
    bg="#20242e", fg="#e9edf2", relief="flat", padx=20, pady=9).pack(pady=12)
app.mainloop()
