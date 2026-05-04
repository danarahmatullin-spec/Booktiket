import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class TrainingPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner - План тренировок")
        self.root.geometry("850x650")
        self.root.resizable(True, True)
        
        # Файл данных
        self.data_file = "data.json"
        self.trainings = []
        
        # Типы тренировок
        self.training_types = ["Бег", "Плавание", "Велоспорт", "Силовая", "Йога", "Футбол", "Теннис", "Другое"]
        
        # Загрузка данных
        self.load_data()
        
        # Настройка интерфейса
        self.setup_gui()
        
        # Обновление таблицы
        self.refresh_table()
        
    def setup_gui(self):
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка весов для растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # ========== Фрейм для добавления тренировки ==========
        input_frame = ttk.LabelFrame(main_frame, text="Добавление новой тренировки", padding="15")
        input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        input_frame.columnconfigure(0, weight=1)
        
        # Дата
        ttk.Label(input_frame, text="Дата:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=15, font=("Arial", 10))
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Подсказка для формата даты
        ttk.Label(input_frame, text="(ГГГГ-ММ-ДД)", foreground="gray").grid(row=0, column=2, sticky=tk.W, padx=5)
        
        # Тип тренировки
        ttk.Label(input_frame, text="Тип тренировки:", font=("Arial", 10, "bold")).grid(row=0, column=3, sticky=tk.W, padx=5, pady=5)
        self.type_combo = ttk.Combobox(input_frame, values=self.training_types, width=15, font=("Arial", 10))
        self.type_combo.grid(row=0, column=4, padx=5, pady=5)
        self.type_combo.set(self.training_types[0])
        
        # Длительность
        ttk.Label(input_frame, text="Длительность (мин):", font=("Arial", 10, "bold")).grid(row=0, column=5, sticky=tk.W, padx=5, pady=5)
        self.duration_entry = ttk.Entry(input_frame, width=10, font=("Arial", 10))
        self.duration_entry.grid(row=0, column=6, padx=5, pady=5)
        
        # Кнопка добавления
        self.add_button = ttk.Button(input_frame, text="➕ Добавить тренировку", command=self.add_training)
        self.add_button.grid(row=0, column=7, padx=10, pady=5)
        
        # ========== Фрейм для фильтрации ==========
        filter_frame = ttk.LabelFrame(main_frame, text="Фильтрация тренировок", padding="15")
        filter_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=10)
        filter_frame.columnconfigure(0, weight=1)
        
        # Фильтр по типу
        ttk.Label(filter_frame, text="Фильтр по типу:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, padx=5)
        self.filter_type = ttk.Combobox(filter_frame, values=["Все"] + self.training_types, width=15)
        self.filter_type.grid(row=0, column=1, padx=5)
        self.filter_type.set("Все")
        self.filter_type.bind('<<ComboboxSelected>>', lambda e: self.refresh_table())
        
        # Фильтр по дате
        ttk.Label(filter_frame, text="Фильтр по дате:", font=("Arial", 10, "bold")).grid(row=0, column=2, sticky=tk.W, padx=5)
        self.filter_date = ttk.Entry(filter_frame, width=15)
        self.filter_date.grid(row=0, column=3, padx=5)
        self.filter_date.bind('<KeyRelease>', lambda e: self.refresh_table())
        
        ttk.Label(filter_frame, text="(ГГГГ-ММ-ДД)", foreground="gray").grid(row=0, column=4, sticky=tk.W)
        
        # Кнопка сброса фильтров
        self.clear_filters_btn = ttk.Button(filter_frame, text="🗑️ Сбросить фильтры", command=self.clear_filters)
        self.clear_filters_btn.grid(row=0, column=5, padx=10)
        
        # ========== Таблица с тренировками ==========
        table_frame = ttk.Frame(main_frame)
        table_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        
        # Создание таблицы Treeview
        columns = ("id", "date", "type", "duration")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        
        # Заголовки
        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип тренировки")
        self.tree.heading("duration", text="Длительность (мин)")
        
        # Настройка колонок
        self.tree.column("id", width=60, anchor="center")
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("type", width=150, anchor="center")
        self.tree.column("duration", width=120, anchor="center")
        
        # Полоса прокрутки
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Размещение таблицы и скроллбара
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # ========== Кнопки управления ==========
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=3, column=0, pady=10)
        
        self.edit_btn = ttk.Button(buttons_frame, text="✏️ Редактировать", command=self.edit_training)
        self.edit_btn.grid(row=0, column=0, padx=5)
        
        self.delete_btn = ttk.Button(buttons_frame, text="🗑️ Удалить выбранную", command=self.delete_training)
        self.delete_btn.grid(row=0, column=1, padx=5)
        
        self.save_btn = ttk.Button(buttons_frame, text="💾 Сохранить в JSON", command=self.save_data)
        self.save_btn.grid(row=0, column=2, padx=5)
        
        self.load_btn = ttk.Button(buttons_frame, text="📂 Загрузить из JSON", command=self.load_data)
        self.load_btn.grid(row=0, column=3, padx=5)
        
        # ========== Статистика ==========
        stats_frame = ttk.LabelFrame(main_frame, text="Статистика", padding="10")
        stats_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=10)
        
        self.stats_label = ttk.Label(stats_frame, text="", font=("Arial", 10))
        self.stats_label.grid(row=0, column=0, sticky=tk.W)
        
        self.update_statistics()
    
    def validate_date(self, date_string):
        """Проверка формата даты (ГГГГ-ММ-ДД)"""
        try:
            datetime.strptime(date_string, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    def validate_duration(self, duration_string):
        """Проверка длительности (положительное число)"""
        try:
            duration = float(duration_string)
            return duration > 0
        except ValueError:
            return False
    
    def add_training(self):
        """Добавление новой тренировки"""
        date = self.date_entry.get().strip()
        training_type = self.type_combo.get()
        duration = self.duration_entry.get().strip()
        
        # Валидация даты
        if not date:
            messagebox.showerror("Ошибка валидации", "Пожалуйста, введите дату")
            return
        
        if not self.validate_date(date):
            messagebox.showerror("Ошибка валидации", 
                               "Неверный формат даты!\nИспользуйте формат: ГГГГ-ММ-ДД\nПример: 2026-05-04")
            return
        
        # Валидация длительности
        if not duration:
            messagebox.showerror("Ошибка валидации", "Пожалуйста, введите длительность тренировки")
            return
        
        if not self.validate_duration(duration):
            messagebox.showerror("Ошибка валидации", 
                               "Длительность должна быть положительным числом!\nПримеры: 30, 45.5, 60")
            return
        
        # Создание записи
        new_id = max([t['id'] for t in self.trainings]) + 1 if self.trainings else 1
        training = {
            "id": new_id,
            "date": date,
            "type": training_type,
            "duration": float(duration)
        }
        
        self.trainings.append(training)
        self.save_data()
        self.refresh_table()
        
        # Очистка поля длительности
        self.duration_entry.delete(0, tk.END)
        
        messagebox.showinfo("Успех", f"✅ Тренировка успешно добавлена!\n\nДата: {date}\nТип: {training_type}\nДлительность: {duration} мин")
    
    def delete_training(self):
        """Удаление выбранной тренировки"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Пожалуйста, выберите тренировку для удаления")
            return
        
        # Подтверждение удаления
        item = self.tree.item(selected[0])
        training_info = f"Дата: {item['values'][1]}\nТип: {item['values'][2]}\nДлительность: {item['values'][3]} мин"
        
        if messagebox.askyesno("Подтверждение удаления", 
                              f"Вы уверены, что хотите удалить эту тренировку?\n\n{training_info}"):
            training_id = item['values'][0]
            
            # Удаление из списка
            self.trainings = [t for t in self.trainings if t['id'] != training_id]
            
            # Перенумерация ID
            for idx, training in enumerate(self.trainings, 1):
                training['id'] = idx
            
            self.save_data()
            self.refresh_table()
            messagebox.showinfo("Успех", "✅ Тренировка успешно удалена!")
    
    def edit_training(self):
        """Редактирование выбранной тренировки"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Пожалуйста, выберите тренировку для редактирования")
            return
        
        item = self.tree.item(selected[0])
        training_id = item['values'][0]
        training = next((t for t in self.trainings if t['id'] == training_id), None)
        
        if training:
            # Создание окна редактирования
            edit_window = tk.Toplevel(self.root)
            edit_window.title("Редактирование тренировки")
            edit_window.geometry("400x300")
            edit_window.resizable(False, False)
            
            # Центрирование окна
            edit_window.transient(self.root)
            edit_window.grab_set()
            
            # Заголовок
            ttk.Label(edit_window, text="Редактирование тренировки", font=("Arial", 14, "bold")).pack(pady=10)
            
            # Поля ввода
            frame = ttk.Frame(edit_window, padding="20")
            frame.pack(fill=tk.BOTH, expand=True)
            
            # Дата
            ttk.Label(frame, text="Дата (ГГГГ-ММ-ДД):", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
            date_entry = ttk.Entry(frame, width=20, font=("Arial", 10))
            date_entry.insert(0, training['date'])
            date_entry.grid(row=0, column=1, pady=5, padx=10)
            
            # Тип тренировки
            ttk.Label(frame, text="Тип тренировки:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
            type_combo = ttk.Combobox(frame, values=self.training_types, width=17)
            type_combo.set(training['type'])
            type_combo.grid(row=1, column=1, pady=5, padx=10)
            
            # Длительность
            ttk.Label(frame, text="Длительность (мин):", font=("Arial", 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
            duration_entry = ttk.Entry(frame, width=20, font=("Arial", 10))
            duration_entry.insert(0, str(training['duration']))
            duration_entry.grid(row=2, column=1, pady=5, padx=10)
            
            def save_edit():
                new_date = date_entry.get().strip()
                new_type = type_combo.get()
                new_duration = duration_entry.get().strip()
                
                # Валидация
                if not self.validate_date(new_date):
                    messagebox.showerror("Ошибка валидации", "Неверный формат даты!")
                    return
                
                if not self.validate_duration(new_duration):
                    messagebox.showerror("Ошибка валидации", "Длительность должна быть положительным числом!")
                    return
                
                # Обновление данных
                training['date'] = new_date
                training['type'] = new_type
                training['duration'] = float(new_duration)
                
                self.save_data()
                self.refresh_table()
                edit_window.destroy()
                messagebox.showinfo("Успех", "✅ Тренировка успешно обновлена!")
            
            # Кнопки
            button_frame = ttk.Frame(edit_window)
            button_frame.pack(pady=20)
            
            ttk.Button(button_frame, text="💾 Сохранить", command=save_edit).pack(side=tk.LEFT, padx=10)
            ttk.Button(button_frame, text="❌ Отмена", command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
    
    def refresh_table(self):
        """Обновление таблицы с учетом фильтров"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Применение фильтров
        filtered_trainings = self.trainings.copy()
        
        # Фильтр по типу
        selected_type = self.filter_type.get()
        if selected_type != "Все":
            filtered_trainings = [t for t in filtered_trainings if t['type'] == selected_type]
        
        # Фильтр по дате
        filter_date_value = self.filter_date.get().strip()
        if filter_date_value:
            if self.validate_date(filter_date_value):
                filtered_trainings = [t for t in filtered_trainings if t['date'] == filter_date_value]
            elif filter_date_value:
                filtered_trainings = []
        
        # Сортировка по дате
        filtered_trainings.sort(key=lambda x: x['date'])
        
        # Добавление в таблицу
        for training in filtered_trainings:
            self.tree.insert("", tk.END, values=(
                training['id'],
                training['date'],
                training['type'],
                f"{training['duration']:.1f}"
            ))
        
        # Обновление статистики
        self.update_statistics()
    
    def update_statistics(self):
        """Обновление статистики"""
        if not self.trainings:
            self.stats_label.config(text="📊 Всего тренировок: 0 | ⏱️ Общее время: 0 мин | 📈 Средняя длительность: 0 мин")
            return
        
        total_trainings = len(self.trainings)
        total_duration = sum(t['duration'] for t in self.trainings)
        avg_duration = total_duration / total_trainings if total_trainings > 0 else 0
        
        stats_text = f"📊 Всего тренировок: {total_trainings} | "
        stats_text += f"⏱️ Общее время: {total_duration:.1f} мин | "
        stats_text += f"📈 Средняя длительность: {avg_duration:.1f} мин"
        
        # Дополнительная статистика по типам тренировок
        if self.trainings:
            type_counts = {}
            for t in self.trainings:
                type_counts[t['type']] = type_counts.get(t['type'], 0) + 1
            most_common = max(type_counts, key=type_counts.get)
            stats_text += f" | ⭐ Самый частый тип: {most_common} ({type_counts[most_common]})"
        
        self.stats_label.config(text=stats_text)
    
    def clear_filters(self):
        """Сброс всех фильтров"""
        self.filter_type.set("Все")
        self.filter_date.delete(0, tk.END)
        self.refresh_table()
    
    def save_data(self):
        """Сохранение данных в JSON файл"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.trainings, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные:\n{str(e)}")
            return False
    
    def load_data(self):
        """Загрузка данных из JSON файла"""
        if not os.path.exists(self.data_file):
            # Создание пустого файла
            self.trainings = []
            self.save_data()
            return
        
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self.trainings = json.load(f)
            self.refresh_table()
            messagebox.showinfo("Успех", f"✅ Данные успешно загружены!\n\nЗагружено тренировок: {len(self.trainings)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные:\n{str(e)}")
            self.trainings = []

def main():
    root = tk.Tk()
    app = TrainingPlanner(root)
    root.mainloop()

if __name__ == "__main__":
    main()