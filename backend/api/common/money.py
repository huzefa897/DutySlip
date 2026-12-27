"""Amounts as symbols and words."""


def currency_symbol(business):
    return "₹" if business and business.currency == "INR" else "$"


def amount_to_words(amount):
    """Convert a numeric amount to Indian-English words (Rupees)."""
    ONES = [
        "",
        "One",
        "Two",
        "Three",
        "Four",
        "Five",
        "Six",
        "Seven",
        "Eight",
        "Nine",
        "Ten",
        "Eleven",
        "Twelve",
        "Thirteen",
        "Fourteen",
        "Fifteen",
        "Sixteen",
        "Seventeen",
        "Eighteen",
        "Nineteen",
    ]
    TENS = [
        "",
        "",
        "Twenty",
        "Thirty",
        "Forty",
        "Fifty",
        "Sixty",
        "Seventy",
        "Eighty",
        "Ninety",
    ]

    def below_1000(n):
        if n == 0:
            return ""
        if n < 20:
            return ONES[n]
        if n < 100:
            rest = ONES[n % 10]
            return TENS[n // 10] + (" " + rest if rest else "")
        rest = below_1000(n % 100)
        return ONES[n // 100] + " Hundred" + (" And " + rest if rest else "")

    def to_words(n):
        if n == 0:
            return "Zero"
        parts = []
        for label, divisor in [
            ("Crore", 10_000_000),
            ("Lakh", 100_000),
            ("Thousand", 1_000),
        ]:
            if n >= divisor:
                parts.append(below_1000(n // divisor) + " " + label)
                n %= divisor
        if n:
            parts.append(below_1000(n))
        return " ".join(parts)

    total = float(amount)
    rupees = int(total)
    paise = round((total - rupees) * 100)
    result = to_words(rupees) + " Rupees"
    if paise:
        result += " And " + to_words(paise) + " Paise"
    return result + " Only"
