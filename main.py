import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.geometry("800x600")
        
        self.expenses = self.load_expenses()
        self.categories = ["Еда", "Транспорт", "Развлечения", "Одежда", "Другое"]
        
        # Поля ввода
        input_frame = tk.LabelFrame(root, text="Добавить расход", padx=5, pady=5)
        input_frame.pack(pady=10, fill=tk.X, padx=10)
        
        tk.Label(input_frame, text="Сумма:").grid(row=0, column=0, padx=5, pady=5)
        self.amount_entry = tk.Entry(input_frame, width=15)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(input_frame, text="Категория:").grid(row=0, column=2, padx=5, pady=5)
        self.category_combo = ttk.Combobox(input_frame, values=self.categories, width=15)
        self.category_combo.grid(row=0, column=3, padx=5, pady=5)
        self.category_combo.set("Еда")
        
        tk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=4, padx=5, pady=5)
        self.date_entry = tk.Entry(input_frame, width=12)
        self.date_entry.grid(row=0, column=5, padx=5, pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        tk.Button(input_frame, text="Добавить", command=self.add_expense).grid(row=0, column=6, padx=10)
        
        # Фильтры
        filter_frame = tk.LabelFrame(root, text="Фильтрация", padx=5, pady=5)
        filter_frame.pack(pady=5, fill=tk.X, padx=10)
        
        tk.Label(filter_frame, text="Категория:").grid(row=0, column=0, padx=5)
        self.filter_category = ttk.Combobox(filter_frame, values=["Все"] + self.categories, width=15)
        self.filter_category.grid(row=0, column=1, padx=5)
        self.filter_category.set("Все")
        
        tk.Label(filter_frame, text="Дата от:").grid(row=0, column=2, padx=5)
        self.date_from = tk.Entry(filter_frame, width=12)
        self.date_from.grid(row=0, column=3, padx=5)
        
        tk.Label(filter_frame, text="Дата до:").grid(row=0, column=4, padx=5)
        self.date_to = tk.Entry(filter_frame, width=12)
        self.date_to.grid(row=0, column=5, padx=5)
        
        tk.Button(filter_frame, text="Фильтровать", command=self.filter_expenses).grid(row=0, column=6, padx=5)
        tk.Button(filter_frame, text="Сбросить", command=self.reset_filter).grid(row=0, column=7, padx=5)
        
        # Таблица
        self.tree = ttk.Treeview(root, columns=("Сумма", "Категория", "Дата"), show="headings")
        self.tree.heading("Сумма", text="Сумма")
        self.tree.heading("Категория", text="Категория")
        self.tree.heading("Дата", text="Дата")
        self.tree.column("Сумма", width=100)
        self.tree.column("Категория", width=150)
        self.tree.column("Дата", width=120)
        self.tree.pack(pady=10, fill=tk.BOTH, expand=True)
        
        # Статистика и удаление
        bottom_frame = tk.Frame(root)
        bottom_frame.pack(pady=5, fill=tk.X)
        
        tk.Button(bottom_frame, text="Подсчитать сумму за период", command=self.calc_sum).pack(side=tk.LEFT, padx=5)
        tk.Button(bottom_frame, text="Удалить выбранный", command=self.delete_expense).pack(side=tk.LEFT, padx=5)
        
        self.sum_label = tk.Label(bottom_frame, text="", font=("Arial", 10))
        self.sum_label.pack(side=tk.LEFT, padx=20)
        
        self.update_table()
    
    def load_expenses(self):
        try:
            with open("expenses.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []
    
    def save_expenses(self):
        with open("expenses.json", "w", encoding="utf-8") as f:
            json.dump(self.expenses, f, ensure_ascii=False, indent=4)
    
    def add_expense(self):
        amount = self.amount_entry.get().strip()
        category = self.category_combo.get()
        date = self.date_entry.get().strip()
        
        if not amount:
            messagebox.showerror("Ошибка", "Введите сумму")
            return
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
        except:
            messagebox.showerror("Ошибка", "Сумма должна быть положительным числом")
            return
        
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except:
            messagebox.showerror("Ошибка", "Дата должна быть в формате ГГГГ-ММ-ДД")
            return
        
        self.expenses.append({"amount": amount, "category": category, "date": date})
        self.save_expenses()
        self.update_table()
        self.amount_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
    
    def delete_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите расход для удаления")
            return
        for item in selected:
            values = self.tree.item(item, "values")
            for i, exp in enumerate(self.expenses):
                if exp["amount"] == float(values[0]) and exp["category"] == values[1] and exp["date"] == values[2]:
                    self.expenses.pop(i)
                    break
        self.save_expenses()
        self.update_table()
    
    def filter_expenses(self):
        cat_filter = self.filter_category.get()
        date_from = self.date_from.get().strip()
        date_to = self.date_to.get().strip()
        
        self.tree.delete(*self.tree.get_children())
        for exp in self.expenses:
            if cat_filter != "Все" and exp["category"] != cat_filter:
                continue
            if date_from and exp["date"] < date_from:
                continue
            if date_to and exp["date"] > date_to:
                continue
            self.tree.insert("", tk.END, values=(exp["amount"], exp["category"], exp["date"]))
    
    def reset_filter(self):
        self.filter_category.set("Все")
        self.date_from.delete(0, tk.END)
        self.date_to.delete(0, tk.END)
        self.update_table()
    
    def update_table(self):
        self.tree.delete(*self.tree.get_children())
        for exp in self.expenses:
            self.tree.insert("", tk.END, values=(exp["amount"], exp["category"], exp["date"]))
    
    def calc_sum(self):
        cat_filter = self.filter_category.get()
        date_from = self.date_from.get().strip()
        date_to = self.date_to.get().strip()
        total = 0.0
        for exp in self.expenses:
            if cat_filter != "Все" and exp["category"] != cat_filter:
                continue
            if date_from and exp["date"] < date_from:
                continue
            if date_to and exp["date"] > date_to:
                continue
            total += exp["amount"]
        self.sum_label.config(text=f"Сумма за период: {total:.2f} руб.")

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
