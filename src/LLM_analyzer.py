# src/LLM_analyzer.py
import ollama
import json
import re
from typing import List, Dict
import time


class LLMAnalyzer:
    def __init__(self, model_name: str = "llama2"):
        self.model_name = model_name
        self.client = ollama.Client()
        self.max_products_for_analysis = 8  # Limit products to analyze

    def analyze_product(self, query: str, products: List[Dict]) -> Dict:
        """Fast analysis with optimized prompt"""
        if not products:
            return {"error": "No products to analyze."}
        
        # Limit products to avoid huge prompts
        products = products[:self.max_products_for_analysis]
        
        try:
            prompt = self._build_optimized_prompt(query, products)
            
            start_time = time.time()
            response = self.client.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    "temperature": 0.3,  # Lower for more consistent results
                    "top_p": 0.8,
                    "num_predict": 800,  # Reduced from 2000
                },
            )
            processing_time = time.time() - start_time
            
            print(f"🤖 LLM analysis took: {processing_time:.2f}s")
            
            return self._parse_optimized_response(response["response"], products)
            
        except Exception as e:
            print(f"LLM Error: {e}")
            return self._fast_fallback_analysis(products)

    def _build_optimized_prompt(self, query: str, products: List[Dict]) -> str:
        """Build optimized prompt with only essential data"""
        
        # Extract only key information
        simplified_products = []
        for p in products:
            # Clean specifications - remove duplicates and limit size
            specs = self._clean_specifications(p.get('specifications', {}))
            
            simplified_products.append({
                'site': p.get('site', 'N/A'),
                'title': p.get('title', 'N/A')[:100],  # Limit title length
                'price': p.get('price', 'N/A'),
                'key_specs': list(specs.keys())[:4]  # Only spec names, not values
            })

        products_json = json.dumps(simplified_products, ensure_ascii=False, indent=2)

        return f"""Analyze these {len(products)} tech products in Tunisia for query: "{query}"

PRODUCTS:
{products_json}

Provide SHORT JSON analysis with:
- best_value: Which product offers best value for money? (product title)
- price_range: {{"min": min_price, "max": max_price, "average": avg_price}}
- recommendation: One sentence buying advice
- market_insight: Brief Tunisian market insight

Keep responses VERY brief. Maximum 2 sentences per field."""

    def _clean_specifications(self, specs: Dict) -> Dict:
        """Clean and optimize specifications"""
        if not specs:
            return {}
        
        # Remove duplicate values and limit size
        cleaned = {}
        seen_values = set()
        
        for key, value in list(specs.items())[:6]:  # Limit to 6 specs
            if value and value not in seen_values and len(str(value)) < 100:
                cleaned[key] = value
                seen_values.add(value)
                
        return cleaned

    def _parse_optimized_response(self, response: str, products: List[Dict]) -> Dict:
        """Fast parsing with fallback"""
        try:
            # Try to find JSON in response
            json_match = re.search(r'\{[^{}]*\{[^{}]*\}[^{}]*\}|\{[^{}]*\}', response, re.DOTALL)
            if json_match:
                analysis = json.loads(json_match.group())
                return self._enhance_with_real_data(analysis, products)
            else:
                return self._fast_fallback_analysis(products)
                
        except Exception as e:
            print(f"Parse error: {e}")
            return self._fast_fallback_analysis(products)

    def _enhance_with_real_data(self, analysis: Dict, products: List[Dict]) -> Dict:
        """Add real calculated data"""
        prices = [p.get('price', 0) for p in products if isinstance(p.get('price'), (int, float)) and p.get('price', 0) > 0]
        
        if prices:
            analysis['calculated_stats'] = {
                'min_price': min(prices),
                'max_price': max(prices),
                'avg_price': sum(prices) / len(prices),
                'total_products': len(products)
            }
        
        # Find best value product (lowest price per key feature)
        if prices:
            best_value = min(products, key=lambda x: x.get('price', float('inf')))
            analysis['best_value_product'] = {
                'title': best_value.get('title', ''),
                'price': best_value.get('price', 0),
                'site': best_value.get('site', '')
            }
        
        return analysis

    def _fast_fallback_analysis(self, products: List[Dict]) -> Dict:
        """Ultra-fast fallback without LLM"""
        prices = [p.get('price', 0) for p in products if isinstance(p.get('price'), (int, float)) and p.get('price', 0) > 0]
        
        if not prices:
            return {"error": "No valid prices found"}
            
        min_price = min(prices)
        max_price = max(prices)
        avg_price = sum(prices) / len(prices)
        
        # Simple best value logic
        best_product = min(products, key=lambda x: x.get('price', float('inf')))
        
        return {
            "summary": f"Found {len(products)} products. Prices range from {min_price} to {max_price} TND.",
            "best_value": best_product.get('title', ''),
            "price_range": {
                "min": min_price,
                "max": max_price, 
                "average": round(avg_price, 2)
            },
            "recommendation": f"Consider {best_product.get('site', 'this store')} for best value at {min_price} TND",
            "market_insight": "Compare specifications and warranty terms for best decision.",
            "fast_analysis": True  # Flag to indicate this was a fast fallback
        }

    def generate_comparison_table(self, products: List[Dict]) -> str:
        """Fast markdown table"""
        if not products:
            return "No products to compare"

        # Sort by price and take top 6
        products = sorted(products, key=lambda x: x.get('price', float('inf')))[:6]
        
        table = "| Site | Product | Price |\n|------|---------|-------|\n"
        for p in products:
            site = p.get('site', 'N/A')
            title = p.get('title', 'N/A')[:30] + ("..." if len(p.get('title', '')) > 30 else "")
            price = p.get('price', 'N/A')
            table += f"| {site} | {title} | {price} TND |\n"
            
        return table