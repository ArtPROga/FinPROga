import requests

class CurrencyRates:
    """Получение курса валют"""
    def online(self):
        try:
            response = requests.get("https://www.cbr-xml-daily.ru/daily_json.js", timeout=10)

            if response.status_code == 200:
                data = response.json()
                rates = {
                    "USD": {
                        "name": "Доллар США",
                        "rate": data['Valute']['USD']['Value'] / data['Valute']['USD']['Nominal']
                    },
                    "EUR": {
                        "name": "Евро",
                        "rate": data['Valute']['EUR']['Value'] / data['Valute']['EUR']['Nominal']
                    },
                    "CNY": {
                        "name": "Китайский юань",
                        "rate": data['Valute']['CNY']['Value'] / data['Valute']['CNY']['Nominal']
                    },
                    "GBP": {
                        "name": "Фунт стерлингов",
                        "rate": data['Valute']['GBP']['Value'] / data['Valute']['GBP']['Nominal']
                    },
                    "JPY": {
                        "name": "Японская иена",
                        "rate": data['Valute']['JPY']['Value'] / data['Valute']['JPY']['Nominal']
                    },
                    "CHF": {
                        "name": "Швейцарский франк",
                        "rate": data['Valute']['CHF']['Value'] / data['Valute']['CHF']['Nominal']                   
                    },
                    "TRY": {
                        "name": "Турецкая лира",
                        "rate": data['Valute']['TRY']['Value'] / data['Valute']['TRY']['Nominal']
                    },
                    "AED": {
                        "name": "Дихрам ОАЭ",
                        "rate": data['Valute']['AED']['Value'] / data['Valute']['AED']['Nominal']
                    },
                    "KZT": {
                        "name": "Казахстанский тенге",
                        "rate": data['Valute']['KZT']['Value'] / data['Valute']['KZT']['Nominal']
                    },
                    "BYN": {
                        "name": "Белорусский рубль",
                        "rate": data['Valute']['BYN']['Value'] / data['Valute']['BYN']['Nominal']
                    }
                }

            return rates

        
        except (requests.exceptions.RequestException, requests.exceptions.ConnectionError):
            return None