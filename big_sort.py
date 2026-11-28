import os
import re
import shutil
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


def natural_sort_key(filename: str):
    """Природне сортування, щоб '2.mp3' йшло перед '10.mp3'."""
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r'(\d+)', filename)]


def clean_filename(filename: str) -> str:
    """Видаляє попередню нумерацію на початку назви ('12 - ', '1. ', '05) ', '[03]' тощо)."""
    stem, ext = os.path.splitext(filename)
    cleaned = stem

    pattern = re.compile(
        r'^\s*(?:\[\d+\]|\(\d+\)|(?:[#№]\s*)?\d+(?:\s*(?:[.)_-]|[-–—−]))+)\s*'
    )

    # Цикл прибирає навіть подвійну нумерацію на кшталт "1. 12 - Назва пісні"
    while True:
        updated = pattern.sub('', cleaned)
        if not updated or updated == cleaned:
            break
        cleaned = updated

    return f"{cleaned}{ext}"


def get_sorted_files(folder_path: str) -> list[str]:
    """Повертає відсортований список файлів у папці (без підпапок і системного сміття)."""
    if not folder_path or not os.path.isdir(folder_path):
        return []
    ignored = {'thumbs.db', 'desktop.ini', '.ds_store'}
    files = [
        f for f in os.listdir(folder_path)
        if os.path.isfile(os.path.join(folder_path, f))
        and not f.startswith('.')
        and f.lower() not in ignored
    ]
    files.sort(key=natural_sort_key)
    return files


class FileMergerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Об'єднання та нумерація файлів (1 → N)")
        self.root.geometry("620x360")
        self.root.resizable(False, False)

        self.folder1_var = tk.StringVar()
        self.folder2_var = tk.StringVar()
        self.dest_var = tk.StringVar()

        self._build_ui()

    def _build_ui(self):
        main_frame = ttk.Frame(self.root, padding=15)
        main_frame.pack(fill="both", expand=True)

        # Папка №1
        ttk.Label(main_frame, text="Папка №1 (початкові файли):").grid(row=0, column=0, sticky="w")
        ttk.Entry(main_frame, textvariable=self.folder1_var, width=58, state="readonly").grid(row=1, column=0, padx=(0, 8), pady=(2, 2))
        ttk.Button(main_frame, text="Огляд...", command=lambda: self._select_folder(self.folder1_var)).grid(row=1, column=1)
        self.info1_label = ttk.Label(main_frame, text="Файлів: 0", foreground="#555555")
        self.info1_label.grid(row=2, column=0, sticky="w", pady=(0, 8))

        # Папка №2
        ttk.Label(main_frame, text="Папка №2 (наступні файли):").grid(row=3, column=0, sticky="w")
        ttk.Entry(main_frame, textvariable=self.folder2_var, width=58, state="readonly").grid(row=4, column=0, padx=(0, 8), pady=(2, 2))
        ttk.Button(main_frame, text="Огляд...", command=lambda: self._select_folder(self.folder2_var)).grid(row=4, column=1)
        self.info2_label = ttk.Label(main_frame, text="Файлів: 0", foreground="#555555")
        self.info2_label.grid(row=5, column=0, sticky="w", pady=(0, 8))

        # Цільова папка
        ttk.Label(main_frame, text="Цільова (пуста) папка:").grid(row=6, column=0, sticky="w")
        ttk.Entry(main_frame, textvariable=self.dest_var, width=58, state="readonly").grid(row=7, column=0, padx=(0, 8), pady=(2, 2))
        ttk.Button(main_frame, text="Огляд...", command=lambda: self._select_folder(self.dest_var)).grid(row=7, column=1)
        self.dest_info_label = ttk.Label(main_frame, text="Оберіть папку для збереження", foreground="#555555")
        self.dest_info_label.grid(row=8, column=0, sticky="w", pady=(0, 10))

        # Підсумок та прогрес
        self.summary_label = ttk.Label(main_frame, text="Загалом файлів до копіювання: 0", font=("Segoe UI", 9, "bold"))
        self.summary_label.grid(row=9, column=0, columnspan=2, sticky="w", pady=(2, 6))

        self.progress = ttk.Progressbar(main_frame, orient="horizontal", mode="determinate", length=585)
        self.progress.grid(row=10, column=0, columnspan=2, pady=(0, 12))

        self.start_btn = ttk.Button(main_frame, text="Запустити копіювання", command=self._start_process)
        self.start_btn.grid(row=11, column=0, columnspan=2, ipadx=20, ipady=4)

    def _select_folder(self, target_var: tk.StringVar):
        selected = filedialog.askdirectory()
        if selected:
            target_var.set(selected)
            self._update_stats()

    def _update_stats(self):
        files1 = get_sorted_files(self.folder1_var.get())
        files2 = get_sorted_files(self.folder2_var.get())
        c1, c2 = len(files1), len(files2)
        total = c1 + c2

        self.info1_label.config(text=f"Файлів: {c1}" + (f" (будуть № 1 — {c1})" if c1 > 0 else ""))
        self.info2_label.config(text=f"Файлів: {c2}" + (f" (будуть № {c1 + 1} — {total})" if c2 > 0 else ""))
        self.summary_label.config(text=f"Загалом файлів до копіювання: {total}")

        dest = self.dest_var.get()
        if dest and os.path.isdir(dest):
            existing = os.listdir(dest)
            if existing:
                self.dest_info_label.config(text=f"Увага: папка не пуста (елементів усередині: {len(existing)})", foreground="#b3261e")
            else:
                self.dest_info_label.config(text="Папка пуста та готова до роботи", foreground="#1e7e34")

    def _start_process(self):
        p1 = self.folder1_var.get()
        p2 = self.folder2_var.get()
        dest = self.dest_var.get()

        if not p1 or not p2 or not dest:
            messagebox.showwarning("Не всі шляхи обрано", "Будь ласка, оберіть Папку №1, Папку №2 та цільову папку.")
            return

        abs_paths = {os.path.abspath(p1), os.path.abspath(p2), os.path.abspath(dest)}
        if len(abs_paths) < 3:
            messagebox.showerror("Помилка шляхів", "Усі три обрані папки мають бути різними.")
            return

        if os.listdir(dest):
            confirm = messagebox.askyesno(
                "Папка не пуста",
                "Цільова папка вже містить файли або підпапки.\nВсе одно скопіювати туди пронумеровані файли?"
            )
            if not confirm:
                return

        files1 = get_sorted_files(p1)
        files2 = get_sorted_files(p2)
        total = len(files1) + len(files2)

        if total == 0:
            messagebox.showinfo("Немає файлів", "В обраних папках не знайдено жодного файлу.")
            return

        self.start_btn.config(state="disabled")
        self.progress["value"] = 0
        self.progress["maximum"] = total

        thread = threading.Thread(target=self._copy_worker, args=(p1, files1, p2, files2, dest), daemon=True)
        thread.start()

    def _copy_worker(self, p1: str, files1: list[str], p2: str, files2: list[str], dest: str):
        try:
            index = 1
            for folder, file_list in ((p1, files1), (p2, files2)):
                for filename in file_list:
                    src_file = os.path.join(folder, filename)
                    base_name = clean_filename(filename)
                    new_name = f"{index}. {base_name}"
                    dst_file = os.path.join(dest, new_name)

                    shutil.copy2(src_file, dst_file)
                    self.root.after(0, self._update_progress, index)
                    index += 1

            c1, c2 = len(files1), len(files2)
            msg = (
                f"Успішно скопійовано {c1 + c2} файлів!\n\n"
                f"• З Папки №1: 1 — {c1}\n"
                f"• З Папки №2: {c1 + 1} — {c1 + c2}"
            )
            self.root.after(0, lambda: self._on_finish(True, msg))
        except Exception as e:
            self.root.after(0, lambda: self._on_finish(False, f"Сталася помилка під час копіювання:\n{e}"))

    def _update_progress(self, value: int):
        self.progress["value"] = value

    def _on_finish(self, success: bool, message: str):
        self.start_btn.config(state="normal")
        self._update_stats()
        if success:
            messagebox.showinfo("Готово", message)
        else:
            messagebox.showerror("Помилка", message)


if __name__ == "__main__":
    root = tk.Tk()
    app = FileMergerApp(root)
    root.mainloop()