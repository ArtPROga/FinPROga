# Цвета:
BLACK = "\033[30m" # Чёрный
RED = "\033[31m" # Красный
GREEN = "\033[32m" # Зелёный
YELLOW = "\033[33m" # Жёлтый
BLUE = "\033[34m" # Синий
PURPLE = "\033[35m" # Фиолетовый
CYAN = "\033[36m" # Голубой
WHITE = "\033[37m" # Белый
GREY = "\033[90m" # Серый

# Эффекты:
RESET = "\033[0m" # СБРОС (на обычный деф текст)
BOLD = "\033[1m" # ЖИРНЫЙ ТЕКСТ
DIM = "\033[2m" # ТУСКЛЫЙ
ITALIC = "\033[3m" # КУРСИВ
UNDERLINE = "\033[4m" # ПОДЧЁРКНУТЫЙ
BLINK = "\033[5m" # МИГАЮЩИЙ
INVERSION = "\033[7m" # ИНВЕРСИЯ (Меняет цвет текста и фона местами)

from datetime import datetime
from core_tools import CurrencyConverter, CreditCalculator, CurrencyRates
from typing import Any

def result(data: dict) -> str: # Результаты:
    result_data = [
        f"{BOLD}\n" + "="*40,
        f"РЕЗУЛЬТАТ:",
        f"Взятая сумма кредита/ипотеки: {data['debt_start']:,} руб",
        f"Срок погашения кредита: {data['year']} лет(год/-а) и {data['months']} месяц(-ев)",
        f"{data['month']} месяц(-ев)",
        f"Переплата: {data['overpayment']:,.0f} руб",
        f"Всего отдано: {data['total_paid']:,.0f} руб",
        "="*40,
        f"Дата расчёта кредита/ипотеки: {data['date']}",
        f"Время: {data['time']}{RESET}"
    ]

    for result in result_data:
        print(result)

    now = datetime.now()
    years = now.strftime("%Y")

    table_data = [
                "\n| Год  | Остаток долга | Проценты за год |",
                "|------|---------------|-----------------|"
            ]
    
    debt_tab = data['debt_start']
    monthly_rate = data['annual_rate'] / 100 / 12
    year = data['year']
    monthly_payment = data['monthly_payment']

    for year in range(1, 100):
        percent_year = 0
        for months in range(12):
            percent = debt_tab * monthly_rate
            percent_year += percent
            debt_tab = debt_tab + percent - monthly_payment
            if debt_tab < 0:
                debt_tab = 0

        text = f"| {year:4} | {round(debt_tab, 2):>13} | {round(percent_year, 2):>14}  |"
        table_data.append(text)
        if debt_tab <= 0:
            print()
            break

    print(f"{BOLD}{PURPLE}Показать таблицу погашения по годам? (да/нет){WHITE}")

    user_input = input("Ввод: > ")
    print(f"{RESET}")

    if user_input.lower().strip() in ["да", "lf"]:
    
        for table_datas in table_data:
            print(table_datas)

    print(f"{BOLD}{PURPLE}\nСохранить отчёт в файл? (да/нет){WHITE}")
    user_input = input("> ")
    print(f"{RESET}")

    if user_input.lower().strip() in ["да", "lf"]:

        filename = f"Калькулятор_Кредита_Ипотеки_{now.strftime('%m.%d.%Y_%H-%M-%S')}.txt"
        with open(filename, "w", encoding="utf-8") as f:

            """Результат и таблица погашения."""
            f.write("\n".join(result_data) + "\n")
            f.write("\n\n" + "Таблица погашения по годам:")
            f.write("\n".join(table_data) + "\n\n")

            f.write("Software: FinPROga\n")
            f.write("Author: ArtPROga (Artem)\n")
            f.write(f"© {years} All rigths reserved.")

        print(f"Отчёт сохранён в файл: {filename}\n")

def credit_user_data() -> Any:
    print(f"\n"*2 + f"{BOLD}=== {PURPLE}FinPROga{WHITE} - модуль 1 (Калькулятор расчёта кредита/ипотеки) === ")
    
    try:   
        while True:
            print("Введите сумму вашего кредита/ипотеки")
            debt = input(f"Ввод: > ")

            if not debt.isdigit():
                print(f"{RED}Ошибка: Пожалуйста, вводите только цифры! И положительные{WHITE}\n")
                continue             
            debt = int(debt)
            break        
        
        while True:
            try:
                print("\nВведите ставку по вашему кредиту/ипотеке (в %.)")
                annual_rate = input("Ввод: > ")

                annual_rate = annual_rate.replace(",", ".")
                annual_rate = float(annual_rate)

            except ValueError:
                print(f"{RED}Ошибка: Пожалуйста, вводите только цифры!{WHITE}\n")
                continue
            break

        while True:
            print("\nВведите ваш ежемесячный платёж")
            monthly_payment = input("Ввод: > ")

            print(f"{RESET}", end="")
            if not monthly_payment.isdigit():
                print(f"{BOLD}{RED}Ошибка: Пожалуйста, вводите только цифры! И положительные{WHITE}\n")
                continue     

            monthly_payment = int(monthly_payment)
            break
    
    except KeyboardInterrupt:
        print()
        return

    user = CreditCalculator(debt, annual_rate, monthly_payment)
    
    try:
        user_data = user.calculate()
        result(data=user_data)
    except ValueError as ve:
        print(f"\n{BOLD}{RED}Ошибка: {ve}{WHITE}")

def currency_rates() -> None:
    def currency_data(data: dict[str, dict]) -> None:
        if not data:
            print("Не удалось загрузить данные. Пожалуйста, проверте ваше интернет-соединение и попробуйте снова.")

        else:
            print(f"\n{BOLD}=== Курсы валют: === ")
            for name, amount in data.items():
                if amount['rate'] >= 1:
                    print(f"{amount['name']} ({name}) = {round(amount['rate'], 2)} рубля(-ей).")
                else:
                    print(f"{amount['name']} ({name}) = {round(amount['rate'], 4)} рубля(-ей).")


            print("\nНужно ли вам перевести валюту? (Да/Нет)")
            while True:
                answer = input("> ")
                if answer.strip().lower() in ["да", "lf"]:

                    print("\n=== Валюты для перевода: === ")
                    conv_rates = {"RUB": {"name": "Российский рубль", "rate": 1.0}}
                    conv_rates.update(data)

                    for num, (currency, info) in enumerate(conv_rates.items(), start=1):
                        print(f"{num}. {currency} ({info['name']})")
                    
                    while True:
                        try:
                            print("\nВведите цифру валюты, которую нужно перевести: ")
                            first = int(input("> "))
                            if 1 <= first <= len(conv_rates):
                                from_curr = list(conv_rates)[first - 1]
                                print(from_curr)
                                break
                            print(f"Введите число от 1 до {len(conv_rates)}!")
                            continue
                        except ValueError:
                            print("Ошибка! Введите целое число.")
                            continue

                    while True:
                        try:
                            print("\nВведите цифру валюты, в которую нужно перевести: ")
                            second = int(input("> "))
                            if 1 <= second <= len(conv_rates):
                                to_curr = list(conv_rates)[second - 1]
                                print(to_curr)
                                break
                            print(f"Введите число от 1 до {len(conv_rates)}!")
                        except ValueError:
                            print("Ошибка! Введите целое число.")

                    while True:
                        try:
                            print(f"\nВведите сумму {from_curr} для перевода в {to_curr}:")
                            amount = float(input("> "))
                            if amount < 0:
                                print("Значение не может быть отрицательным!")
                                continue
                            break
                        except ValueError:
                            print("Вводите только числа!")

                    datas = CurrencyConverter(amount, from_curr, to_curr, conv_rates)
                    result = datas.convert()
                    print(f"\nРезультат: {result['amount']} {result['from_curr']} = {result['result']} {result['to_curr']}")

                    print("\nНужно ли еще раз перевести? (Да/Нет)")
                    user_input = input("> ")
                    if user_input.strip().lower() in ["да", "lf"]:
                        continue

                    else:
                        break

                else:
                    break

    user = CurrencyRates()
    try:
        user_data = user.online()
        currency_data(data=user_data)
    except ValueError as ve:
        print(f"\n{BOLD}{RED}Ошибка: {ve}{WHITE}")

def about_program() -> None:
    now = datetime.now()
    years = now.strftime("%Y")

    while True:
        print("\n"*10 + f"{BOLD}=== О Программе: ===")
        print("Name: FinPROga")
        print("Version: 1.4")
        print("Author: ArtPROga (ArtPRO)")
        print(f"© {years} All rigths reserved.{RESET}")

        print(f"\n{BOLD}Для выхода нажмите пробел{RESET}")
        exit = input("> ")
        if exit == "":
            break

def user_input() -> None:
    while True:
        try:
            print(f"\n{BOLD} === {ITALIC}{PURPLE}FinPROga{RESET}{BOLD} - {YELLOW}главное меню {WHITE}===")
            print("Выберите нужный инструмент: ")
            print("1. Расчёт кредита/ипотеки")
            print("2. Курсы валют и перевод (online)")
            print("3. О Программе")
            print(f"4. Выход из программы{RESET}")
            
            user_input = input(f"\n{BOLD}Введите цифру: >{YELLOW} ")
            print(f"{RESET}", end="")
            if user_input.strip() == "1":
                credit_user_data()

            elif user_input.strip() == "2":
                currency_rates()

            elif user_input.strip() == "3":
                about_program()

            elif user_input.strip() == "4":
                print(f"{PURPLE}{BOLD}До свидания! Спасибо за ваш визит{RESET}")
                break

            else:
                print("\n"*10 + f"{BOLD}{YELLOW}Пожалуйста, вводите {UNDERLINE}ТОЛЬКО ЦИФРЫ{RESET}{YELLOW}{BOLD} из списка!{RESET}")
                continue

        except KeyboardInterrupt:
            print(f"\n{PURPLE}{BOLD}До свидания! Спасибо за ваш визит{RESET}")
            break

if __name__ == "__main__":
    user_input()