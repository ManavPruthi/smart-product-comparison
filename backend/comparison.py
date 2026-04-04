from typing import List, Dict, Optional
from utils import normalize_specs

class ProductComparator:
    def __init__(self):
        self.spec_weights = {
            'ram_gb': 0.3,
            'storage_gb': 0.3,
            'screen_inches': 0.2,
            'rating': 0.2
        }
    
    def calculate_value_score(self, product: Dict) -> float:
        """
        Calculate value score for a product
        Formula: (rating / price) × spec_weight × 1000
        Higher score = better value
        """
        price = product.get('price', 0)
        rating = product.get('rating', 0)
        
        if not price or price <= 0:
            return 0.0
        
        # Base score from rating/price ratio
        base_score = (rating / price) * 1000
        
        # Adjust based on specs
        specs = product.get('specs', {})
        normalized_specs = normalize_specs(specs)
        
        spec_multiplier = 1.0
        
        # Higher RAM = better value
        if 'ram_gb' in normalized_specs:
            ram_gb = normalized_specs['ram_gb']
            spec_multiplier += (ram_gb / 8) * self.spec_weights['ram_gb']
        
        # Higher storage = better value
        if 'storage_gb' in normalized_specs:
            storage_gb = normalized_specs['storage_gb']
            spec_multiplier += (storage_gb / 128) * self.spec_weights['storage_gb']
        
        # Larger screen = better value (for phones/laptops)
        if 'screen_inches' in normalized_specs:
            screen = normalized_specs['screen_inches']
            spec_multiplier += (screen / 6.5) * self.spec_weights['screen_inches']
        
        return base_score * spec_multiplier
    
    def find_best_price(self, products: List[Dict]) -> Optional[Dict]:
        """Find product with lowest price"""
        if not products:
            return None
        
        valid_products = [p for p in products if p.get('price') and p['price'] > 0]
        if not valid_products:
            return None
        
        return min(valid_products, key=lambda x: x['price'])
    
    def find_best_rating(self, products: List[Dict]) -> Optional[Dict]:
        """Find product with highest rating"""
        if not products:
            return None
        
        valid_products = [p for p in products if p.get('rating') and p['rating'] > 0]
        if not valid_products:
            return None
        
        return max(valid_products, key=lambda x: x['rating'])
    
    def find_best_value(self, products: List[Dict]) -> Optional[Dict]:
        """Find product with best value score"""
        if not products:
            return None
        
        # Calculate value scores for all products
        products_with_scores = []
        for product in products:
            score = self.calculate_value_score(product)
            if score > 0:
                product_copy = product.copy()
                product_copy['value_score'] = round(score, 2)
                products_with_scores.append(product_copy)
        
        if not products_with_scores:
            return None
        
        return max(products_with_scores, key=lambda x: x['value_score'])
    
    def compare_specs(self, products: List[Dict]) -> Dict:
        """
        Compare specifications across products
        Returns: dict with spec comparison data
        """
        if not products:
            return {}
        
        comparison = {
            'ram': [],
            'storage': [],
            'screen_size': [],
            'differences': []
        }
        
        for product in products:
            specs = product.get('specs', {})
            normalized = normalize_specs(specs)
            
            comparison['ram'].append({
                'site': product.get('site', 'Unknown'),
                'value': normalized.get('ram_gb', 'N/A')
            })
            
            comparison['storage'].append({
                'site': product.get('site', 'Unknown'),
                'value': normalized.get('storage_gb', 'N/A')
            })
            
            comparison['screen_size'].append({
                'site': product.get('site', 'Unknown'),
                'value': normalized.get('screen_inches', 'N/A')
            })
        
        # Identify differences
        ram_values = [item['value'] for item in comparison['ram'] if item['value'] != 'N/A']
        if len(set(ram_values)) > 1:
            comparison['differences'].append('RAM varies across sites')
        
        storage_values = [item['value'] for item in comparison['storage'] if item['value'] != 'N/A']
        if len(set(storage_values)) > 1:
            comparison['differences'].append('Storage varies across sites')
        
        return comparison
    
    def generate_comparison_report(self, products: List[Dict]) -> Dict:
        """
        Generate comprehensive comparison report
        """
        if not products:
            return {
                'total_products': 0,
                'best_price': None,
                'best_rating': None,
                'best_value': None,
                'spec_comparison': {},
                'price_range': {},
                'products': []
            }
        
        # Add value scores to all products
        products_with_scores = []
        for product in products:
            product_copy = product.copy()
            product_copy['value_score'] = round(self.calculate_value_score(product), 2)
            products_with_scores.append(product_copy)
        
        best_price = self.find_best_price(products_with_scores)
        best_rating = self.find_best_rating(products_with_scores)
        best_value = self.find_best_value(products_with_scores)
        
        # Calculate price range
        prices = [p['price'] for p in products_with_scores if p.get('price') and p['price'] > 0]
        price_range = {}
        if prices:
            price_range = {
                'min': min(prices),
                'max': max(prices),
                'avg': round(sum(prices) / len(prices), 2),
                'savings': round(max(prices) - min(prices), 2) if len(prices) > 1 else 0
            }
        
        # Mark best products
        for product in products_with_scores:
            product['is_best_price'] = (best_price and product.get('url') == best_price.get('url'))
            product['is_best_rating'] = (best_rating and product.get('url') == best_rating.get('url'))
            product['is_best_value'] = (best_value and product.get('url') == best_value.get('url'))
        
        return {
            'total_products': len(products_with_scores),
            'best_price': best_price,
            'best_rating': best_rating,
            'best_value': best_value,
            'spec_comparison': self.compare_specs(products_with_scores),
            'price_range': price_range,
            'products': products_with_scores
        }
