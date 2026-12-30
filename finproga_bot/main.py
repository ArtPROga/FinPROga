import os
import asyncio
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from core_tools import CurrencyConverter, CreditCalculator, CurrencyRates
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from datetime import datetime

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("Ошибка! Нет токена")

bot = Bot(token=TOKEN)
dp = Dispatcher()

back = ReplyKeyboardMarkup(
    keyboard = [
        [KeyboardButton(text="Главное меню")]
    ],
    resize_keyboard=True
)

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Расчёт кредита/ипотеки"), KeyboardButton(text="Курсы валют и перевод")],
        [KeyboardButton(text="О Программе"), KeyboardButton(text="Главное меню")],
    ],
    resize_keyboard=True
)


choice = ReplyKeyboardMarkup(
    keyboard = [
        [KeyboardButton(text="Да"), KeyboardButton(text="Нет")]
    ],
    resize_keyboard=True
)


def credit_calculator_data(data: dict) -> str: # Результаты:
    return (
        f"{"\n" + "="*40}\n"
        f"РЕЗУЛЬТАТ:\n"
        f"Взятая сумма кредита/ипотеки: {data['debt_start']:,} руб\n"
        f"Срок погашения кредита: {data['year']} лет(год/-а) и {data['months']} месяц(-ев)\n"
        f"{data['month']} месяц(-ев)\n"
        f"Переплата: {data['overpayment']:,.0f} руб\n"
        f"Всего отдано: {data['total_paid']:,.0f} руб\n"
        f"{"="*40}\n"
        f"Дата расчёта кредита/ипотеки: {data['date']}\n"
        f"Время: {data['time']}"
    )


def new_currency_data(data: dict[str, dict] | None) -> str:
    
    if not data:
        return None

    lines = ["=== Курсы валют: ===\n"]
    for name, amount in data.items():
        if amount['rate'] >= 1:
            lines.append(f"{amount['name']} ({name}) = {round(amount['rate'], 2)} рубля(-ей).")
        else:
            lines.append(f"{amount['name']} ({name}) = {round(amount['rate'], 4)} рубля(-ей).")

    return "\n".join(lines)

   
def get_currencies_keyboard(conv_rates: dict) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()

    for code in conv_rates.keys():
        builder.button(text=code)

    builder.adjust(4, 4, 4)

    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)




class CreditCalculator_data(StatesGroup):
    debt = State()
    annual_rate = State()
    monthly_payment = State()

class CurrencyConverter_data(StatesGroup):
    first = State()
    second = State()
    amount = State()



@dp.message(CommandStart())
async def cmd_start(message: types.Message) -> None:
    user_name = message.from_user.first_name
    await message.answer(
        " === FinPROga - Главное меню === \n"
        "Выберите нужный инструмент ниже:", reply_markup=menu
    )
  
@dp.message(F.text == "Расчёт кредита/ипотеки")
async def debt_input(message: types.Message, state: FSMContext) -> None:
    await state.set_state(CreditCalculator_data.debt)
    await message.answer("Введите сумму вашего кредита/ипотеки")


@dp.message(CreditCalculator_data.debt)
async def annual_rate_input(message: types.Message, state: FSMContext) -> None:

    try:
        debt = float(message.text.replace(",", "."))
        if debt < 0:
            await message.answer("Пожалуйста, вводите только положительные числа!")
            return
            
    except ValueError:
        await message.reply("Пожалуйста, вводите только числа!")
        return
    
    await state.update_data(debt=float(message.text.replace(",", ".")))
    await state.set_state(CreditCalculator_data.annual_rate)
    await message.answer("Введите ставку по вашему кредиту/ипотеке (в %.)")

@dp.message(CreditCalculator_data.annual_rate)
async def monthly_payment_input(message: types.Message, state: FSMContext) -> None:

    try:
        annual_rate = float(message.text.replace(",", "."))
        if annual_rate < 0:
            await message.answer("Пожалуйста, вводите только положительные числа!")
            return
                
    except ValueError:
        await message.reply("Пожалуйста, вводите только числа!")
        return
    
    await state.update_data(annual_rate=float(message.text.replace(",", ".")))
    await state.set_state(CreditCalculator_data.monthly_payment)
    await message.answer("Введите ваш ежемесячный платёж")

@dp.message(CreditCalculator_data.monthly_payment)
async def collect_data(message: types.Message, state: FSMContext) -> None:

    try:
        monthly_payment = float(message.text.replace(",", "."))
        if monthly_payment < 0:
            await message.answer("Пожалуйста, вводите только положительные числа!")
            return
                    
    except ValueError:
        await message.reply("Пожалуйста, вводите только числа!")
        return

    data = await state.get_data()
    debt = data['debt']
    annual_rate = data['annual_rate']
    monthly_payment = float(message.text.replace(",", "."))

    user = CreditCalculator(debt, annual_rate, monthly_payment)

    await state.clear()
    user_data = user.calculate()
    result = credit_calculator_data(user_data)
    await message.answer(result, reply_markup=menu)



@dp.message(F.text == "Курсы валют и перевод")
async def currency_statistics(message: types.Message, state: FSMContext) -> None:
    
    data = CurrencyRates()

    currency_data = data.online()
    result = new_currency_data(currency_data)
    await state.update_data(currency_data=currency_data)

    if not result:
        await message.answer("Не удалось загрузить данные. Пожалуйста, проверте ваше интернет-соединение и попробуйте снова.", reply_markup=menu)
    
    await message.answer(result, reply_markup=menu)
    await message.answer("Нужно ли вам перевести валюту?", reply_markup=choice)


@dp.message(F.text == "Нет")
async def exit(message: types.Message) -> None:
    await cmd_start(message)

@dp.message(F.text == "Да")
async def first_input(message: types.Message, state: FSMContext) -> None:
    user_data = await state.get_data()
    currency_data = user_data.get("currency_data")
    
    if not currency_data:
        await message.answer("Сначала запросите актуальные курсы валют!", reply_markup=menu)
        return

    convert_rates = {"RUB": {"name": "Российский рубль", "rate": 1.0}}
    convert_rates.update(currency_data)
    await state.update_data(convert_rates=convert_rates)

    currencies_menu = get_currencies_keyboard(convert_rates)
    await state.set_state(CurrencyConverter_data.first)
    await message.answer("Выберите валюту, которую нужно перевести", reply_markup=currencies_menu)

@dp.message(CurrencyConverter_data.first)
async def second_input(message: types.Message, state: FSMContext) -> None:
    user_data = await state.get_data()
    convert_rates = user_data["convert_rates"]
    currencies_menu = get_currencies_keyboard(convert_rates)

    await state.update_data(first=str(message.text))
    await state.set_state(CurrencyConverter_data.second)
    await message.answer("Выберите валюту, в которую нужно перевести", reply_markup=currencies_menu)

@dp.message(CurrencyConverter_data.second)
async def amount_input(message: types.Message, state: FSMContext) -> None:

    await state.update_data(second=str(message.text))
    await state.set_state(CurrencyConverter_data.amount)

    data = await state.get_data()
    from_curr = data['first']
    to_curr = data['second']
    
    await message.answer(f"Введите сумму {from_curr} для перевода в {to_curr}")
    
@dp.message(CurrencyConverter_data.amount)
async def collect_data(message: types.Message, state: FSMContext) -> None:
    data = await state.get_data()
    first = data['first']
    second = data['second']
    convert_rates = data['convert_rates']
    amount = float(message.text)

    user = CurrencyConverter(amount, first, second, convert_rates)
    await state.set_state(None)
    data = user.convert()
    await message.answer(f"Результат: {data['amount']} {data['from_curr']} = {data['result']} {data['to_curr']}")
    await message.answer("Нужно ли еще раз перевести?", reply_markup=choice)

@dp.message(F.text == "Да")
async def restart(message: types.Message):
    await first_input(message)

dp.message(F.text == "Нет")
async def exit(message: types.Message, state: FSMContext):
    await state.clear()
    await cmd_start(message)

@dp.message(F.text == "О Программе")
async def about_program(message: types.Message) -> None:

    now = datetime.now()
    years = now.strftime("%Y")
    
    await message.answer(
        "\n === О Программе ===\n"
        "Name: FinPROga\n"
        "Version: 1.4\n"
        "Author: ArtPROga (ArtPRO)\n"
        f"© {years} All rigths reserved.", reply_markup=back
    )

@dp.message(F.text == "Главное меню")
async def user_exit(message: types.Message) -> None:
    await cmd_start(message)

async def main() -> None:
    print("FinPROga-Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())