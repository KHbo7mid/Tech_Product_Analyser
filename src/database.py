from tinydb import TinyDB, Query
from datetime import datetime


class ProductDB:
    def __init__(self,db_path='products_db.json'):
        self.db= TinyDB(db_path)
        self.products_table= self.db.table('products')
        self.analyses_table= self.db.table('analyses')
        
        
        # add multiple products at once
    def add_products_batch(self,products_data):
        for product in products_data:
            self.add_product(product)
            
    def add_product(self,product_data):
        Product = Query()
        product_id=f"{product_data.get('site', '')}_{product_data.get('title', '')}"
        product_data['product_id']=product_id
        
        existing_product= self.products_table.get(Product.product_id==product_id)
        if existing_product:
            # Update existing product
            product_data['updated_at'] = datetime.now().isoformat()
            self.products_table.update(product_data, Product.product_id==product_id)
            return existing_product.doc_id
        else:
            # Insert new product
            product_data['created_at'] = datetime.now().isoformat()
            return self.products_table.insert(product_data)
            
            
    def get_all_products(self):
        return self.products_table.all()
    
    