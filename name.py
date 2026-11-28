import os
import random
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox


class FileRenamerApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Рандомізатор та перейменувальник файлів")
        self.root.geometry("520x340")
        self.root.resizable(False, False)

        # Шлях за замовчуванням
        self.default_input_dir = r"I:\fleshka\music\heavy"
        self.input_dir = ""
        self.output_dir = ""
        self.found_files = []

        # Елементи інтерфейсу
        self.create_widgets()

        # Автоматичне завантаження шляху за замовчуванням при старті
        self.set_default_input()

    def create_widgets(self):
        # 1. Вхідна директорія
        tk.Label(
            self.root, text="Папка з файлами:", font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=20, pady=(15, 2))
        frame_input = tk.Frame(self.root)
        frame_input.pack(fill="x", padx=20)

        self.lbl_input = tk.Label(
            frame_input,
            text="Папку не обрано",
            fg="gray",
            anchor="w",
            relief="sunken",
            bg="white",
        )
        self.lbl_input.pack(side="left", fill="x", expand=True, ipady=3, ipadx=5)

        btn_input = tk.Button(
            frame_input, text="Обрати...", command=self.select_input_dir
        )
        btn_input.pack(side="right", padx=(5, 0))

        # Інформація про кількість файлів
        self.lbl_count = tk.Label(
            self.root,
            text="Знайдено файлів: 0",
            font=("Arial", 9, "italic"),
            fg="#333",
        )
        self.lbl_count.pack(anchor="w", padx=20, pady=(2, 10))

        # 2. Вихідна директорія
        tk.Label(
            self.root, text="Куди зберегти результат:", font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=20, pady=(5, 2))
        frame_output = tk.Frame(self.root)
        frame_output.pack(fill="x", padx=20)

        self.lbl_output = tk.Label(
            frame_output,
            text="Папку не обрано",
            fg="gray",
            anchor="w",
            relief="sunken",
            bg="white",
        )
        self.lbl_output.pack(side="left", fill="x", expand=True, ipady=3, ipadx=5)

        btn_output = tk.Button(
            frame_output, text="Обрати...", command=self.select_output_dir
        )
        btn_output.pack(side="right", padx=(5, 0))

        # 3. Кнопка запуску обробки
        self.btn_process = tk.Button(
            self.root,
            text="Перейменувати та скопіювати",
            font=("Arial", 11, "bold"),
            bg="#28a745",
            fg="white",
            state="disabled",
            command=self.process_files,
        )
        self.btn_process.pack(pady=25, ipadx=10, ipady=5)

        # Статус
        self.lbl_status = tk.Label(
            self.root, text="", font=("Arial", 9), fg="blue"
        )
        self.lbl_status.pack()

    def set_default_input(self):
        """Встановлює початкову директорію, якщо вона існує на диску."""
        if os.path.isdir(self.default_input_dir):
            self.input_dir = self.default_input_dir
            self.lbl_input.config(text=self.input_dir, fg="black")
            self.scan_files()
            self.check_ready()
        else:
            self.lbl_input.config(
                text=f"{self.default_input_dir} (не знайдено)", fg="red"
            )

    def select_input_dir(self):
        directory = filedialog.askdirectory(title="Оберіть папку з файлами")
        if directory:
            self.input_dir = directory
            self.lbl_input.config(text=directory, fg="black")
            self.scan_files()
            self.check_ready()

    def select_output_dir(self):
        directory = filedialog.askdirectory(
            title="Оберіть папку для збереження"
        )
        if directory:
            self.output_dir = directory
            self.lbl_output.config(text=directory, fg="black")
            self.check_ready()

    def scan_files(self):
        """Сканує вхідну папку та знаходить всі файли рекурсивно."""
        self.found_files = []
        for root, _, files in os.walk(self.input_dir):
            for file in files:
                full_path = os.path.join(root, file)
                self.found_files.append(full_path)

        self.lbl_count.config(
            text=f"Знайдено файлів: {len(self.found_files)}"
        )

    def check_ready(self):
        """Вмикає кнопку обробки, якщо обрано обидві директорії та є файли."""
        if self.input_dir and self.output_dir and self.found_files:
            self.btn_process.config(state="normal")
        else:
            self.btn_process.config(state="disabled")

    def process_files(self):
        if not self.found_files:
            messagebox.showwarning("Увага", "Не знайдено жодного файлу!")
            return

        # Перемішуємо файли у випадковому порядку
        shuffled_files = self.found_files.copy()
        random.shuffle(shuffled_files)

        total = len(shuffled_files)
        copied_count = 0
        prefix_to_remove = "00 - "

        for index, src_path in enumerate(shuffled_files, start=1):
            original_filename = os.path.basename(src_path)

            # Перевіряємо та видаляємо префікс "00 - "
            clean_filename = original_filename
            if clean_filename.startswith(prefix_to_remove):
                clean_filename = clean_filename[len(prefix_to_remove) :]

            # Формуємо нову назву з порядковим номером
            new_filename = f"{index}. {clean_filename}"
            dst_path = os.path.join(self.output_dir, new_filename)

            try:
                shutil.copy2(src_path, dst_path)
                copied_count += 1
                self.lbl_status.config(
                    text=f"Скопійовано {copied_count} з {total}..."
                )
                self.root.update_idletasks()
            except Exception as e:
                print(f"Помилка при копіюванні {src_path}: {e}")

        self.lbl_status.config(text="")
        messagebox.showinfo(
            "Успіх",
            f"Оброблено та скопійовано файлів: {copied_count} з {total}!",
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = FileRenamerApp(root)
    root.mainloop()