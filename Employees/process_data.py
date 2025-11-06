import csv
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, Border, Side, Alignment

# --- Налаштування ---
CSV_FILE_NAME = "employees.csv"
XLSX_FILE_NAME = "employees_by_age.xlsx"

# Структура для аркушів з віковими категоріями
AGE_SHEET_HEADERS = ["№", "Прізвище", "Ім'я", "По батькові", "Дата народження", "Вік"]

# Вікові категорії (границі включно, крім останньої)
AGE_CATEGORIES = {
    "younger_18": (0, 17),
    "18-45": (18, 45),
    "45-70": (46, 70),
    "older_70": (71, 999), # 999 як умовна верхня межа
}

def calculate_age(birth_date_str):
    """Обчислює повний вік на поточну дату."""
    try:
        birth_year, birth_month, birth_day = map(int, birth_date_str.split('-'))
        birth_date = date(birth_year, birth_month, birth_day)
        today = date.today()
        
        # Обчислення віку: різниця років мінус 1, якщо день народження ще не настав
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        return age
    except Exception:
        # Повертає -1, якщо дата народження некоректна
        return -1 

def set_header_style(ws, headers):
    """Встановлює стилі для заголовків таблиці."""
    
    # Створення стилів
    bold_font = Font(bold=True)
    thin_border = Border(left=Side(style='thin'), 
                         right=Side(style='thin'), 
                         top=Side(style='thin'), 
                         bottom=Side(style='thin'))
    center_aligned_text = Alignment(horizontal="center", vertical="center")
    
    # Запис заголовків та застосування стилів
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num, value=header)
        cell.font = bold_font
        cell.border = thin_border
        cell.alignment = center_aligned_text
        
    # Встановлення ширини колонок
    column_widths = [5, 15, 10, 15, 15, 7] # Для структури з 6 колонок
    if len(headers) > 6:
         column_widths = [5, 15, 10, 15, 15, 7, 20, 20, 30, 15, 20] # Для аркушу "all"
         
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[chr(64 + i)].width = width
        
    ws.freeze_panes = 'A2' # Заморозити перший рядок

def process_employees_data():
    """Основна функція обробки даних та створення XLSX файлу."""
    
    # 1. Зчитування даних з CSV
    try:
        with open(CSV_FILE_NAME, 'r', newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            employees = list(reader)
            if not employees:
                 print(f"❌ Повідомлення про неможливість обробки: Файл '{CSV_FILE_NAME}' порожній.")
                 return
    except FileNotFoundError:
        print(f"❌ Повідомлення про відсутність, або проблеми при відкритті файлу CSV: Файл '{CSV_FILE_NAME}' не знайдено.")
        return
    except Exception as e:
        print(f"❌ Повідомлення про відсутність, або проблеми при відкритті файлу CSV: Сталася помилка при читанні: {e}")
        return

    # 2. Ініціалізація структури для розподілу даних
    distributed_data = {key: [] for key in AGE_CATEGORIES.keys()}
    
    # Додаємо "all" для першого аркуша
    distributed_data['all'] = []
    
    # 3. Обробка та розподіл даних
    for i, employee in enumerate(employees, 1):
        
        # Обчислення віку
        age = calculate_age(employee.get("Дата народження", ""))
        employee['Вік'] = age
        
        # Додавання даних на аркуш "all"
        distributed_data['all'].append(employee)
        
        # Розподіл по віковим категоріям
        if age >= 0:
            for category, (min_age, max_age) in AGE_CATEGORIES.items():
                if min_age <= age <= max_age:
                    distributed_data[category].append(employee)
                    break # Знайшли категорію, переходимо до наступного співробітника

    # 4. Створення та запис у XLSX файл
    try:
        wb = Workbook()
        
        # Видалення аркуша за замовчуванням
        default_ws = wb.active
        wb.remove(default_ws)
        
        # Назви аркушів у потрібному порядку
        sheet_names = ['all'] + list(AGE_CATEGORIES.keys())
        
        for sheet_name in sheet_names:
            ws = wb.create_sheet(title=sheet_name)
            data_to_write = distributed_data[sheet_name]
            
            if sheet_name == 'all':
                # Для аркуша "all" використовуємо всі заголовки з CSV
                all_headers = list(employees[0].keys()) + ['Вік']
                set_header_style(ws, all_headers)
                
                # Запис повних даних
                for row_data in data_to_write:
                    # Запис даних у рядок відповідно до порядку заголовків
                    row_list = [row_data.get(header) for header in all_headers]
                    ws.append(row_list)
                    
            else:
                # Для вікових аркушів використовуємо структуру зі скріншота
                set_header_style(ws, AGE_SHEET_HEADERS)
                
                # Запис у форматі: №, Прізвище, Ім'я, По батькові, Дата народження, Вік
                for row_num, employee in enumerate(data_to_write, 1):
                    ws.append([
                        row_num, 
                        employee.get("Прізвище"),
                        employee.get("Ім'я"),
                        employee.get("По батькові"),
                        employee.get("Дата народження"),
                        employee.get("Вік")
                    ])
                    
        # Збереження файлу
        wb.save(XLSX_FILE_NAME)
        print("Ok")
        
    except Exception as e:
        print(f"❌ Повідомлення про неможливість створення XLSX файлу: Сталася помилка при записі: {e}")


if __name__ == "__main__":
    process_employees_data()