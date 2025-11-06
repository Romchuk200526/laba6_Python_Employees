import csv
import random
from faker import Faker
from datetime import date, timedelta

# Ініціалізація Faker з українською локалізацією
fake = Faker(locale='uk_UA')

# --- Словники для По батькові (не менше 20 чоловічих та 20 жіночих) ---
# Чоловічі По батькові (суфікс -ович)
MALE_PATRONYMICS = [
    "Олександрович", "Сергійович", "Володимирович", "Андрійович", "Іванович",
    "Миколайович", "Васильович", "Петрович", "Романович", "Дмитрович",
    "Юрійович", "Олегович", "Вікторович", "Євгенович", "Максимович",
    "Павлович", "Богданович", "Тарасович", "Григорович", "Степанович",
    "Артемович", "Кирилович", "Денисович", "Ігорович", "Антонович"
]

# Жіночі По батькові (суфікси -івна, -ївна)
FEMALE_PATRONYMICS = [
    "Олександрівна", "Сергіївна", "Володимирівна", "Андріївна", "Іванівна",
    "Миколаївна", "Василівна", "Петрівна", "Романівна", "Дмитрівна",
    "Юріївна", "Олегівна", "Вікторівна", "Євгенівна", "Максимівна",
    "Павлівна", "Богданівна", "Тарасівна", "Григорівна", "Степанівна",
    "Артемівна", "Кирилівна", "Денисівна", "Ігорівна", "Антонівна"
]
# Перевірка: 25 чоловічих та 25 жіночих (що більше 20)

# --- Налаштування генерації ---
TOTAL_RECORDS = 500
MALE_PERCENT = 0.60  # 60% чоловічої статі
FEMALE_PERCENT = 0.40 # 40% жіночої статі
NUM_MALE = round(TOTAL_RECORDS * MALE_PERCENT)
NUM_FEMALE = TOTAL_RECORDS - NUM_MALE

# Роки народження
START_DATE = date(1938, 1, 1)
END_DATE = date(2008, 12, 31)

def generate_date_of_birth(start_date, end_date):
    """Генерує випадкову дату народження в заданому діапазоні."""
    time_between_dates = end_date - start_date
    days_between_dates = time_between_dates.days
    random_number_of_days = random.randrange(days_between_dates)
    return (start_date + timedelta(days=random_number_of_days)).strftime("%Y-%m-%d")

def generate_record(gender, patronymics_list):
    """Генерує один запис відповідно до статі."""
    if gender == 'Чоловіча':
        first_name = fake.first_name_male()
        last_name = fake.last_name_male()
    else: # Жіноча
        first_name = fake.first_name_female()
        last_name = fake.last_name_female()

    patronymic = random.choice(patronymics_list)

    return {
        "Прізвище": last_name,
        "Ім'я": first_name,
        "По батькові": patronymic,
        "Стать": gender,
        "Дата народження": generate_date_of_birth(START_DATE, END_DATE),
        "Посада": fake.job(),
        "Місто проживання": fake.city(),
        "Адреса проживання": fake.address(),
        "Телефон": fake.phone_number(),
        "Email": fake.email(),
    }

# --- Генерація даних ---
employees_data = []

# Генерація чоловічих записів
for _ in range(NUM_MALE):
    employees_data.append(generate_record('Чоловіча', MALE_PATRONYMICS))

# Генерація жіночих записів
for _ in range(NUM_FEMALE):
    employees_data.append(generate_record('Жіноча', FEMALE_PATRONYMICS))

# Перемішування записів для довільного порядку
random.shuffle(employees_data)

# --- Запис у CSV файл ---
FILE_NAME = "employees.csv"
FIELDNAMES = list(employees_data[0].keys()) # Заголовки з першого запису

try:
    with open(FILE_NAME, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=FIELDNAMES)
        
        # Запис заголовків
        writer.writeheader()
        
        # Запис даних
        writer.writerows(employees_data)
        
    print(f"✅ Успішно створено файл '{FILE_NAME}' з {len(employees_data)} записами.")
    print(f"Розподіл: {NUM_MALE} чоловіків ({MALE_PERCENT*100}%), {NUM_FEMALE} жінок ({FEMALE_PERCENT*100}%)")

except Exception as e:
    print(f"❌ Виникла помилка при записі у файл: {e}")