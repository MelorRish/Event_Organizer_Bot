# ==========================================
# Індивідуальний проєкт: Бот "Організатор подій"
# ==========================================

import json
import os
from datetime import datetime, timedelta

FILE_NAME = "events.json"

# --- Функції для роботи з файлом ---
def load_data():
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r", encoding="utf-8") as file:
                return json.load(file)
        except json.JSONDecodeError:
            return []
    return []

def save_data(events):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(events, file, ensure_ascii=False, indent=4)

# --- Функція допомоги ---
def show_help():
    print("\n--- Доступні команди ---")
    print("допомога         - Показати цей список")
    print("додати подію     - Створити нову подію")
    print("показати події   - Показати всі заплановані події")
    print("події на сьогодні- Показати події на поточний день")
    print("події на завтра  - Показати події на завтрашній день")
    print("події на тиждень - Показати події на найближчі 7 днів")
    print("найближча подія  - Показати першу подію у майбутньому")
    print("фільтри          - Пошук подій за датою, категорією або словом")
    print("редагувати подію - Змінити дані існуючої події")
    print("видалити подію   - Видалити подію зі списку")
    print("вийти            - Завершити роботу програми")
    print("------------------------")

# --- Додавання події з перевіркою конфліктів ---
def add_event(events):
    print("\n--- Додавання нової події ---")
    title = input("Введіть назву події: ").strip()
    
    while True:
        date_str = input("Введіть дату (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            break
        except ValueError:
            print("Помилка! Неправильний формат дати.")

    while True:
        time_str = input("Введіть час початку (HH:MM): ").strip()
        try:
            datetime.strptime(time_str, "%H:%M")
            break
        except ValueError:
            print("Помилка! Неправильний формат часу.")
            
    category = input("Введіть категорію (наприклад, Навчання): ").strip()
    duration_input = input("Введіть тривалість у хвилинах (або Enter, щоб пропустити): ").strip()
    
    duration = int(duration_input) if duration_input.isdigit() else None
        
    new_start_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
    new_dur = duration if duration else 60
    new_end_dt = new_start_dt + timedelta(minutes=new_dur)
    
    conflict_found = False
    for ev in events:
        if ev["date"] == date_str:
            ev_start_dt = datetime.strptime(f"{ev['date']} {ev['time']}", "%Y-%m-%d %H:%M")
            ev_dur = ev.get("duration") or 60
            ev_end_dt = ev_start_dt + timedelta(minutes=ev_dur)
            
            if new_start_dt < ev_end_dt and new_end_dt > ev_start_dt:
                print(f"\n⚠️ УВАГА! Виявлено конфлікт у розкладі з подією:")
                print(f"   [ID: {ev['id']}] {ev['title']} (з {ev_start_dt.strftime('%H:%M')} до {ev_end_dt.strftime('%H:%M')})")
                conflict_found = True

    if conflict_found:
        ans = input("Бажаєте все одно додати цю подію? (т/н): ").strip().lower()
        if ans != 'т':
            print("❌ Додавання події скасовано.")
            return

    new_id = 1 if not events else max(event["id"] for event in events) + 1

    new_event = {
        "id": new_id,
        "title": title,
        "date": date_str,
        "time": time_str,
        "category": category,
        "duration": duration
    }
    
    events.append(new_event)
    save_data(events)
    print(f"\n✅ Подію '{title}' успішно додано!")

# --- Виведення подій та нагадування ---
def show_all_events(events):
    print("\n--- Всі заплановані події ---")
    if not events:
        print("Список подій порожній.")
        return
    for event in events:
        dur_str = f" | Тривалість: {event['duration']} хв" if event.get("duration") else ""
        print(f"[ID: {event['id']}] {event['date']} о {event['time']} - {event['title']} ({event['category']}){dur_str}")

def show_today_events(events):
    today_str = datetime.now().strftime("%Y-%m-%d")
    print(f"\n--- Події на сьогодні ({today_str}) ---")
    found = False
    for event in events:
        if event["date"] == today_str:
            print(f"[ID: {event['id']}] о {event['time']} - {event['title']}")
            found = True
    if not found: print("На сьогодні подій не заплановано.")

def show_tomorrow_events(events):
    tomorrow_str = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    print(f"\n--- Події на завтра ({tomorrow_str}) ---")
    found = False
    for event in events:
        if event["date"] == tomorrow_str:
            print(f"[ID: {event['id']}] о {event['time']} - {event['title']}")
            found = True
    if not found: print("На завтра подій не заплановано.")

def show_nearest_event(events):
    now = datetime.now()
    future_events = []
    for event in events:
        event_dt = datetime.strptime(f"{event['date']} {event['time']}", "%Y-%m-%d %H:%M")
        if event_dt > now: future_events.append((event_dt, event))
            
    if not future_events:
        print("\nНайближчих подій не знайдено.")
        return
    future_events.sort(key=lambda x: x[0])
    nearest = future_events[0][1]
    print(f"\n--- Найближча подія ---\n[ID: {nearest['id']}] {nearest['date']} о {nearest['time']} - {nearest['title']}")

def show_week_events(events):
    today = datetime.now().date()
    end_of_week = today + timedelta(days=7)
    print(f"\n--- Події на найближчі 7 днів ({today} — {end_of_week}) ---")
    found = False
    for event in events:
        event_date = datetime.strptime(event["date"], "%Y-%m-%d").date()
        if today <= event_date <= end_of_week:
            print(f"[ID: {event['id']}] {event['date']} о {event['time']} - {event['title']}")
            found = True
    if not found: print("На найближчий тиждень подій не знайдено.")

def filter_events(events):
    print("\n--- Фільтри подій ---")
    print("1. За конкретною датою")
    print("2. За категорією")
    print("3. Пошук за словом")
    
    choice = input("Оберіть критерій (1-3): ").strip()
    
    if choice == "1":
        target_date = input("Введіть дату (YYYY-MM-DD): ").strip()
        filtered = [e for e in events if e["date"] == target_date]
    elif choice == "2":
        cat = input("Введіть категорію: ").strip().lower()
        filtered = [e for e in events if e["category"].lower() == cat]
    elif choice == "3":
        word = input("Введіть слово для пошуку: ").strip().lower()
        filtered = [e for e in events if word in e["title"].lower() or word in e["category"].lower()]
    else:
        print("Неправильний вибір.")
        return

    if not filtered:
        print("Нічого не знайдено.")
    else:
        for event in filtered:
            print(f"[ID: {event['id']}] {event['date']} {event['time']} - {event['title']} ({event['category']})")

# --- КРОК 11: Видалення події (ВИМОГА 10) ---
def delete_event(events):
    print("\n--- Видалення події ---")
    if not events:
        print("Список подій порожній.")
        return
        
    try:
        # Запитуємо ID та перетворюємо його на число (int)
        event_id = int(input("Введіть ID події для видалення: "))
    except ValueError:
        print("Помилка! ID має бути числом.")
        return

    # Функція enumerate дозволяє нам отримати і порядковий номер (індекс) i, і саму подію
    for i, event in enumerate(events):
        if event["id"] == event_id:
            deleted = events.pop(i) # pop(i) видаляє елемент за індексом і повертає його
            save_data(events)
            print(f"✅ Подію '{deleted['title']}' успішно видалено!")
            return
            
    print(f"Подію з ID {event_id} не знайдено.")

# --- КРОК 12: Редагування події (ВИМОГА 9) ---
def edit_event(events):
    print("\n--- Редагування події ---")
    if not events:
        print("Список подій порожній.")
        return
        
    try:
        event_id = int(input("Введіть ID події для редагування: "))
    except ValueError:
        print("Помилка! ID має бути числом.")
        return

    # Шукаємо подію за ID
    event_to_edit = None
    for event in events:
        if event["id"] == event_id:
            event_to_edit = event
            break # Знайшли - зупиняємо цикл
            
    if not event_to_edit:
        print(f"Подію з ID {event_id} не знайдено.")
        return

    print(f"\nРедагуємо: {event_to_edit['title']} ({event_to_edit['date']} {event_to_edit['time']})")
    print("Що хочете змінити?")
    print("1. Назву")
    print("2. Дату")
    print("3. Час")
    print("4. Категорію")
    print("0. Скасувати")
    
    choice = input("Ваш вибір (0-4): ").strip()
    
    if choice == "1":
        event_to_edit["title"] = input("Введіть нову назву: ").strip()
    elif choice == "2":
        while True:
            new_date = input("Введіть нову дату (YYYY-MM-DD): ").strip()
            try:
                datetime.strptime(new_date, "%Y-%m-%d")
                event_to_edit["date"] = new_date
                break
            except ValueError:
                print("Помилка! Неправильний формат.")
    elif choice == "3":
        while True:
            new_time = input("Введіть новий час (HH:MM): ").strip()
            try:
                datetime.strptime(new_time, "%H:%M")
                event_to_edit["time"] = new_time
                break
            except ValueError:
                print("Помилка! Неправильний формат.")
    elif choice == "4":
        event_to_edit["category"] = input("Введіть нову категорію: ").strip()
    elif choice == "0":
        print("Редагування скасовано.")
        return
    else:
        print("Неправильний вибір.")
        return

    save_data(events)
    print("✅ Подію успішно оновлено!")

# --- Головний цикл програми ---
def main():
    events = load_data()
    print("=======================================")
    print("Вітаю! Я ваш консольний бот 'Організатор подій'.")
    print("Введіть 'допомога', щоб побачити список команд.")
    print("=======================================")
    
    while True:
        command = input("\nВведіть команду: ").strip().lower()
        
        if command == "допомога":
            show_help()
        elif command == "додати подію":
            add_event(events)
        elif command == "показати події":
            show_all_events(events)
        elif command == "події на сьогодні":
            show_today_events(events)
        elif command == "події на завтра":
            show_tomorrow_events(events)
        elif command == "події на тиждень":
            show_week_events(events)
        elif command == "найближча подія":
            show_nearest_event(events)
        elif command == "фільтри":
            filter_events(events)
            
        # --- Нові команди ---
        elif command == "видалити подію":
            delete_event(events)
        elif command == "редагувати подію":
            edit_event(events)
            
        elif command == "вийти":
            print("Збереження даних... До побачення!")
            save_data(events)
            break
        else:
            print("Невідома команда. Введіть 'допомога' для списку доступних команд.")

if __name__ == "__main__":
    main()