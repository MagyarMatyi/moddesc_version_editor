import tkinter as tk
from tkinter import filedialog, messagebox
import zipfile
import os
import shutil
import tempfile

def process_zip_files():
    file_paths = filedialog.askopenfilenames(
        title="Válassz .zip fájlokat",
        filetypes=[("ZIP fájlok", "*.zip")]
    )

    if not file_paths:
        return

    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
    output_dir = os.path.join(desktop_path, "kész")
    os.makedirs(output_dir, exist_ok=True)

    for file_path in file_paths:
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                # ZIP kibontása ideiglenes mappába
                with zipfile.ZipFile(file_path, 'r') as zip_ref:
                    zip_ref.extractall(tmpdir)

                moddesc_path = None
                for root, dirs, files in os.walk(tmpdir):
                    if "modDesc.xml" in files:
                        moddesc_path = os.path.join(root, "modDesc.xml")
                        break

                if not moddesc_path:
                    messagebox.showwarning("Hiányzó fájl", f"A(z) {os.path.basename(file_path)} nem tartalmaz modDesc.xml-t.")
                    continue

                # 2. sor módosítása
                with open(moddesc_path, "r", encoding="utf-8") as f:
                    lines = f.readlines()

                if len(lines) >= 2:
                    lines[1] = '<modDesc descVersion="92">\n'
                    with open(moddesc_path, "w", encoding="utf-8") as f:
                        f.writelines(lines)

                # Új ZIP létrehozása a "kész" mappában
                new_zip_path = os.path.join(output_dir, os.path.basename(file_path))
                with zipfile.ZipFile(new_zip_path, 'w', zipfile.ZIP_DEFLATED) as new_zip:
                    for root, dirs, files in os.walk(tmpdir):
                        for file in files:
                            abs_path = os.path.join(root, file)
                            rel_path = os.path.relpath(abs_path, tmpdir)
                            new_zip.write(abs_path, rel_path)

        except Exception as e:
            messagebox.showerror("Hiba", f"Hiba történt a(z) {os.path.basename(file_path)} feldolgozásakor:\n{e}")

    messagebox.showinfo("Kész", f"A módosított ZIP fájlok a következő helyre kerültek:\n{output_dir}")

# Tkinter GUI
root = tk.Tk()
root.title("ZIP módosító")
root.geometry("300x150")

label = tk.Label(root, text="Válaszd ki a módosítandó .zip fájlokat")
label.pack(pady=20)

btn_select = tk.Button(root, text="Fájlok kiválasztása és módosítása", command=process_zip_files)
btn_select.pack(pady=10)

root.mainloop()
