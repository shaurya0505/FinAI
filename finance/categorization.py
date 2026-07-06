"""
Rule-based transaction categorization.

This is intentionally NOT a machine learning model. It's a transparent,
explainable keyword-matching engine -- you can describe exactly how it
works in an interview, which matters more than claiming "AI" for
something you can't walk through line by line.

If you have time later, this is also the natural place to swap in a
real classifier (e.g., scikit-learn Naive Bayes trained on your own
labeled transactions) without changing anything else in the app.
"""

CATEGORY_KEYWORDS = {
    "Food & Dining": ["swiggy", "zomato", "restaurant", "cafe", "food", "dominos", "starbucks"],
    "Transport": ["uber", "ola", "rapido", "petrol", "fuel", "metro", "irctc"],
    "Shopping": ["amazon", "flipkart", "myntra", "ajio", "mall"],
    "Bills & Utilities": ["electricity", "recharge", "wifi", "broadband", "gas bill", "water bill"],
    "Entertainment": ["netflix", "spotify", "prime video", "hotstar", "movie", "bookmyshow"],
    "Groceries": ["bigbasket", "grocery", "blinkit", "zepto", "dmart"],
    "Health": ["pharmacy", "hospital", "doctor", "medplus", "apollo"],
    "Rent": ["rent", "landlord"],
    "Salary": ["salary", "stipend", "payroll"],
}


def categorize(description: str) -> str:
    """
    Match a transaction description against known keywords.
    Returns a category name, or 'Uncategorized' if nothing matches.
    Case-insensitive substring match -- simple, fast, fully explainable.
    """
    text = description.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            return category
    return "Uncategorized"
