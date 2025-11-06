import csv
from datetime import date
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import os

# --- Налаштування ---
CSV_FILE_NAME = "employees.csv"
PLOTS_DIR = "plots" # Директорія для збереження діаграм

# Вікові категорії (границі включно, крім останньої)
AGE_CATEGORIES_DEFINITION = {
    "до 18": (0, 17),
    "18-45": (18, 45),
    "46-70": (46, 70), # Виправлено для відповідності попередньому завданню
    "старше 70": (71, 999),
}
AGE_CATEGORY_LABELS = list(AGE_CATEGORIES_DEFINITION.keys()) # Для послідовності на діаграмах

def calculate_age(birth_date_str):
    """Обчислює повний вік на поточну дату."""
    try:
        birth_year, birth_month, birth_day = map(int, birth_date_str.split('-'))
        birth_date = date(birth_year, birth_month, birth_day)
        today = date.today()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        return age
    except Exception:
        return -1 

def get_age_category(age):
    """Визначає вікову категорію за віком."""
    if age < 0:
        return "Невідомо"
    for category, (min_age, max_age) in AGE_CATEGORIES_DEFINITION.items():
        if min_age <= age <= max_age:
            return category
    return "Невідомо" # На випадок, якщо вік не потрапив в жодну категорію (малоймовірно)

def save_plot(fig, filename):
    """Зберігає діаграму у вказану директорію."""
    os.makedirs(PLOTS_DIR, exist_ok=True)
    filepath = os.path.join(PLOTS_DIR, filename)
    fig.savefig(filepath, bbox_inches='tight')
    plt.close(fig) # Закрити фігуру, щоб уникнути накладання та звільнити пам'ять
    print(f"🖼️ Діаграму збережено: {filepath}")

def analyze_employees_data():
    """Основна функція для аналізу та візуалізації даних."""
    
    # 1. Зчитування даних з CSV
    try:
        df = pd.read_csv(CSV_FILE_NAME)
        if df.empty:
            print(f"❌ Повідомлення про відсутність, або проблеми при відкритті файлу CSV: Файл '{CSV_FILE_NAME}' порожній.")
            return
        print("Ok") # Повідомлення про успішне відкриття
            
    except FileNotFoundError:
        print(f"❌ Повідомлення про відсутність, або проблеми при відкритті файлу CSV: Файл '{CSV_FILE_NAME}' не знайдено.")
        return
    except Exception as e:
        print(f"❌ Повідомлення про відсутність, або проблеми при відкритті файлу CSV: Сталася помилка при читанні: {e}")
        return

    # Додаємо колонку "Вік" та "Вікова категорія"
    df['Вік'] = df['Дата народження'].apply(calculate_age)
    df['Вікова категорія'] = df['Вік'].apply(get_age_category)

    # 2. Кількість співробітників за статтю
    print("\n--- Аналіз за статтю ---")
    gender_counts = df['Стать'].value_counts()
    print("Кількість співробітників за статтю:")
    print(gender_counts)
    
    # Діаграма за статтю
    fig1, ax1 = plt.subplots(figsize=(8, 6))
    sns.barplot(x=gender_counts.index, y=gender_counts.values, palette='viridis', ax=ax1)
    ax1.set_title('Розподіл співробітників за статтю')
    ax1.set_xlabel('Стать')
    ax1.set_ylabel('Кількість')
    save_plot(fig1, 'gender_distribution.png')
    
    # 3. Кількість співробітників за віковою категорією
    print("\n--- Аналіз за віковими категоріями ---")
    # Перетворення на категорійний тип для правильного порядку сортування на діаграмі
    df['Вікова категорія'] = pd.Categorical(df['Вікова категорія'], categories=AGE_CATEGORY_LABELS, ordered=True)
    age_category_counts = df['Вікова категорія'].value_counts().sort_index()
    print("Кількість співробітників за віковою категорією:")
    print(age_category_counts)
    
    # Діаграма за віковою категорією
    fig2, ax2 = plt.subplots(figsize=(10, 7))
    sns.barplot(x=age_category_counts.index, y=age_category_counts.values, palette='plasma', ax=ax2)
    ax2.set_title('Розподіл співробітників за віковими категоріями')
    ax2.set_xlabel('Вікова категорія')
    ax2.set_ylabel('Кількість')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    save_plot(fig2, 'age_category_distribution.png')

    # 4. Кількість співробітників за статтю в кожній віковій категорії
    print("\n--- Аналіз за статтю в кожній віковій категорії ---")
    gender_age_counts = df.groupby(['Вікова категорія', 'Стать']).size().unstack(fill_value=0)
    print("Кількість співробітників за статтю в кожній віковій категорії:")
    print(gender_age_counts)

    # Діаграма: Розподіл за віковими категоріями з розбивкою за статтю (стовпчикова)
    fig3, ax3 = plt.subplots(figsize=(12, 8))
    gender_age_counts.plot(kind='bar', stacked=True, colormap='coolwarm', ax=ax3)
    ax3.set_title('Розподіл співробітників за віком та статтю')
    ax3.set_xlabel('Вікова категорія')
    ax3.set_ylabel('Кількість')
    ax3.legend(title='Стать')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    save_plot(fig3, 'gender_by_age_stacked_bar.png')

    # Діаграма: Кількість чоловіків/жінок по вікових категоріях (окрема для кожної статі)
    # Для чоловіків
    male_data = df[df['Стать'] == 'Чоловіча']
    male_age_counts = male_data['Вікова категорія'].value_counts().reindex(AGE_CATEGORY_LABELS, fill_value=0)
    fig4, ax4 = plt.subplots(figsize=(10, 7))
    sns.barplot(x=male_age_counts.index, y=male_age_counts.values, palette='Blues_d', ax=ax4)
    ax4.set_title('Розподіл ЧОЛОВІКІВ за віковими категоріями')
    ax4.set_xlabel('Вікова категорія')
    ax4.set_ylabel('Кількість')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    save_plot(fig4, 'male_age_distribution.png')

    # Для жінок
    female_data = df[df['Стать'] == 'Жіноча']
    female_age_counts = female_data['Вікова категорія'].value_counts().reindex(AGE_CATEGORY_LABELS, fill_value=0)
    fig5, ax5 = plt.subplots(figsize=(10, 7))
    sns.barplot(x=female_age_counts.index, y=female_age_counts.values, palette='Reds_d', ax=ax5)
    ax5.set_title('Розподіл ЖІНОК за віковими категоріями')
    ax5.set_xlabel('Вікова категорія')
    ax5.set_ylabel('Кількість')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    save_plot(fig5, 'female_age_distribution.png')


if __name__ == "__main__":
    analyze_employees_data()