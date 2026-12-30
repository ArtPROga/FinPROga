from datetime import datetime
from typing import Any

class CreditCalculator: 
    """Калькулятор расчёта кредита/ипотеки"""

    def __init__(self, debt: int, annual_rate: float, monthly_payment: int) -> None: # Метод для получения (инициализации) данных
        self.debt = debt # долг
        self.annual_rate = annual_rate # ставка
        self.monthly_payment = monthly_payment # ежемесячный платёж

        self.debt_start = debt # Начальный долг по кредиту
        self.monthly_rate = self.annual_rate / 100 / 12

        self.month = 0
        self.max_month = 1200
        self.debt_temp = debt

        self.min_monthly_pay = float(self.debt_start * (self.annual_rate / 100 / 12)) + 1

    def calculate(self) -> dict: # Метод для расчёта
        while self.debt_temp > 0:
            self.month += 1

            if self.month > self.max_month:
                raise ValueError(f"При платеже {self.monthly_payment} руб. Кредит будет длится более 100 лет.")

            if self.monthly_payment < self.min_monthly_pay:
                raise ValueError(f"При платеже {self.monthly_payment} руб. Вы никогда не закроете кредит/ипотеку! Минимальный платёж: {round(self.min_monthly_pay, 2)}")

            self.percent = self.debt_temp * self.monthly_rate
            self.debt_temp = self.debt_temp + self.percent - self.monthly_payment

            if self.debt_temp < 0:
                self.debt_temp = 0

        self.year = self.month // 12
        self.months = self.month % 12
        self.total_paid = self.monthly_payment * self.month
        self.overpayment = self.total_paid - self.debt_start

        now = datetime.now()
        date = now.strftime("%m-%d-%Y")
        time = now.strftime("%H:%M:%S\n")
    
        return { # Возвращаем данные для вывода итогов
            "month": self.month,
            "year": self.year,
            "months": self.months,
            "total_paid": self.total_paid,
            "overpayment": self.overpayment,
            "debt_start": self.debt_start,
            "monthly_rate": self.monthly_rate,
            "annual_rate": self.annual_rate,
            "monthly_payment": self.monthly_payment,
            "date": date,
            "time": time
        }