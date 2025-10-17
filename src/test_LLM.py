from LLM_analyzer import LLMAnalyzer


products = [
    {"title": "iPhone 13", "price": 3000, "site": "tunisianet", "url": "https://tunisianet.tn", "specifications": {"ram": "4GB", "storage": "128GB"}},
    {"title": "Samsung Galaxy S23", "price": 3200, "site": "mytek", "url": "https://mytek.tn", "specifications": {"ram": "8GB", "storage": "256GB"}},
]


analyzer = LLMAnalyzer()
result = analyzer.analyze_product("Smartphones", products)
print(result)
print("\nComparison Table:\n")
print(analyzer.generate_comparison_table(products))