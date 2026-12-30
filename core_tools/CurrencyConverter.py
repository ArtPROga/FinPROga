class CurrencyConverter:
    """Конвертация валют"""
    def __init__(self, amount: float, from_curr: str, to_curr: str, conv_rates: dict) -> None:
        self.amount = amount
        self.from_curr = from_curr
        self.to_curr = to_curr
        self.conv_rates = conv_rates

    def convert(self) -> float:
        from_rate = self.conv_rates[self.from_curr]["rate"]
        to_rate = self.conv_rates[self.to_curr]["rate"]
        result = round((self.amount * from_rate) / to_rate, 2)
        return {
            "result": result,
            "from_curr": self.from_curr,
            "to_curr": self.to_curr,
            "amount": self.amount
        }
