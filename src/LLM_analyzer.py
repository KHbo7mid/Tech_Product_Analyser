import ollama
import json
import re
from typing import List, Dict
import time


class LLMAnalyzer:
    def __init__(self, model_name: str = "llama2"):
        self.model_name = model_name
        self.client = ollama.Client()
        self.max_products_for_analysis = 5  
        self.timeout = 60

    def analyze_product(self, query: str, products: List[Dict], category: str = None) -> Dict:
        if not products:
            return {"error": "No products to analyze."}
        
        products = products[:self.max_products_for_analysis]
        
        try:
            prompt = self._build_prompt(products)
            
            start_time = time.time()
            response = self.client.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    "temperature": 0.1,  
                    "top_p": 0.7,
                    "num_predict": 200,
                },
            )
            processing_time = time.time() - start_time
            
            print(f"LLM analysis took: {processing_time:.2f}s")
            
            return self._parse_response(response["response"], products, category)
            
        except Exception as e:
            print(f"LLM Error: {e}")
            return self._enhanced_fallback_analysis(products, category)

    def _build_prompt(self, products: List[Dict]) -> str:
        product_list = []
        for i, p in enumerate(products, 1):
            # Use description if available, otherwise use title and specs
            description = p.get('description', '')
            
            
            product_list.append(f"PRODUCT {i}: {p.get('title', '')} - {p.get('price', 0)} TND\nDESCRIPTION: {description[:500]}")

        products_text = "\n".join(product_list)

        return f"""IMPORTANT: You MUST choose ONLY from these exact products:

{products_text}

Based on the actual product descriptions above, which one offers the best value?
You CANNOT recommend products not in this list.

Answer in this exact JSON format:
{{
"recommendation": "EXACT_PRODUCT_TITLE_FROM_LIST", 
"reason": "Clear explanation comparing price, features, and value. Focus on: Price advantage, Key features, Best use case"
}}"""

    def _parse_response(self, response: str, products: List[Dict], category: str = None) -> Dict:
        try:
            json_match = re.search(r'\{[^{}]*\{[^{}]*\}[^{}]*\}|\{[^{}]*\}', response, re.DOTALL)
            if json_match:
                analysis = json.loads(json_match.group())
                # Validate that the recommendation matches one of our products
                if 'recommendation' in analysis:
                    recommended_title = analysis['recommendation']
                    # Check if the recommendation matches any of our product titles
                    matching_product = None
                    for product in products:
                        product_title = product.get('title', '')
                        # Check for partial matches since titles might be long
                        if (recommended_title in product_title or 
                            product_title in recommended_title or
                            any(word in product_title for word in recommended_title.split()[:2])):
                            matching_product = product
                            break
                    
                    if not matching_product:
                        # If no match found, use fallback
                        print(f"Recommendation '{recommended_title}' doesn't match any product, using fallback")
                        return self._enhanced_fallback_analysis(products, category)
                
                return self._enhance_with_real_data(analysis, products, category)
            else:
                 return self._extract_structured_from_text(response, products, category)
                
        except Exception as e:
            print(f"Parse error: {e}")
            return self._enhanced_fallback_analysis(products, category)

    def _enhance_with_real_data(self, analysis: Dict, products: List[Dict], category: str = None) -> Dict:
        prices = [p.get('price', 0) for p in products if p.get('price', 0) > 0]
        if prices:
            analysis['stats'] = {
                'min_price': min(prices),
                'max_price': max(prices),
                'avg_price': sum(prices) / len(prices),
                'count': len(products)
            }
        
        return analysis

    def _extract_structured_from_text(self, text: str, products: List[Dict], category: str = None) -> Dict:
        prices = [p.get('price', 0) for p in products if p.get('price', 0) > 0]
        
        if not prices:
            return {"error": "No valid prices found"}
            
        best_product = min(products, key=lambda x: x.get('price', float('inf')))
        
        return {
            "recommendation": best_product.get('title', 'Cheapest option'),
            "reason": f"Lowest price at {best_product.get('price', 0)} TND",
            "stats": {
                'min_price': min(prices),
                'max_price': max(prices),
                'avg_price': sum(prices) / len(prices),
                'count': len(products)
            }
        }

    def _enhanced_fallback_analysis(self, products: List[Dict], category: str = None) -> Dict:
        prices = [p.get('price', 0) for p in products if p.get('price', 0) > 0]
        
        if not prices:
            return {"error": "No valid prices found"}
            
        best_product = min(products, key=lambda x: x.get('price', float('inf')))
        
        # Enhanced fallback that considers product features
        reason = f"Best value at {best_product.get('price', 0)} TND"
        specs = best_product.get('specifications', {})
        if specs:
            key_features = list(specs.keys())[:2]
            reason += f" with {', '.join(key_features)}"
        
        return {
            "recommendation": best_product.get('title', 'Cheapest option'),
            "reason": reason,
            "stats": {
                'min_price': min(prices),
                'max_price': max(prices),
                'avg_price': sum(prices) / len(prices),
                'count': len(products)
            }
        }