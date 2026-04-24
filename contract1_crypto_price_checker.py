# { "Depends": "py-genlayer:test" }
from genlayer import *
import json

# =====================================================
# Contract 1: Crypto Price Checker
# Fetches live crypto prices from the web and stores them
# =====================================================

class CryptoPriceChecker(gl.Contract):
    prices: TreeMap[str, str]
    last_updated: TreeMap[str, str]

    def __init__(self):
        pass

    @gl.public.write
    def fetch_price(self, symbol: str) -> None:
        """Fetch and store the current price of a cryptocurrency."""
        symbol_upper = symbol.upper()
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={symbol.lower()}&vs_currencies=usd"

        def get_price() -> str:
            page_content = gl.get_webpage(url, mode="text")
            task = f"""
            From the following API response, extract the USD price of {symbol_upper}.
            Return ONLY a number like: 45000.23
            If not found, return: 0
            
            Data: {page_content}
            """
            result = gl.exec_prompt(task)
            return str(result).strip()

        price = gl.eq_principle_strict_eq(get_price)
        self.prices[symbol_upper] = price
        self.last_updated[symbol_upper] = "recently fetched"

    @gl.public.view
    def get_price(self, symbol: str) -> str:
        """Get the stored price of a cryptocurrency."""
        symbol_upper = symbol.upper()
        price = self.prices.get(symbol_upper, None)
        if price is None:
            return f"Price for {symbol_upper} not found. Call fetch_price() first."
        return f"{symbol_upper}: ${price} USD"

    @gl.public.view
    def get_all_prices(self) -> str:
        """Get all stored cryptocurrency prices."""
        if len(self.prices) == 0:
            return "No prices stored yet. Call fetch_price() with a coin symbol."
        result = []
        for symbol, price in self.prices.items():
            result.append(f"{symbol}: ${price} USD")
        return "\n".join(result)
