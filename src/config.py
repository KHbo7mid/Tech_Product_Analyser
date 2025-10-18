TUNISIAN_ECOMMERCE_SITE= {
    "tunisianet":{
        "name": "Tunisianet",
        "base_url":"https://www.tunisianet.com.tn",
        "search_url":"https://www.tunisianet.com.tn/recherche?controller=search&s=",
        "selectors":{
            'product': '.item-product',
            'title':'.product-title a',
            "price": "div.product-price-and-shipping span[itemprop='price'].price",
            "link": ".product-title a",
            "image": "div.wb-image-block a.thumbnail.product-thumbnail.first-img img.center-block.img-responsive",
            "description": "div[id^='product-description-short-']"
            
        }
    },
    "myteck":{
        "name": "MyTeck",
        "base_url":"https://www.mytek.tn",
        "search_url":"https://www.mytek.tn/myteksearch/index/productsearch/?q=",
        "selectors":{
            'product': '.product-container',
            'title':'a.product-item-link',
            "price": "div.price-box span.final-price",
            "link": "a.product-item-link",
            "image": "div.product-item-photo a.product.photo.product-item-photo img[id='seImgProduct']",
            "description": "div.search-short-description"
            
        }
    },
    "scoop":{
        "name": "Scoop",
        "base_url":"https://www.scoop.com.tn",
        "search_url":"https://www.scoop.com.tn/search?controller=search&s=",
        "selectors":{
            'product': 'div.tvproduct-wrapper.catelog',
            'title':'div.product-title a h6',
            "price": "div.product-price-and-shipping span.price",
            "link": "div.product-title a",
            "image": "div.tvproduct-image img",
            "description": "div.tv-product-desc"
            
        }
    },
        "spacetn":{
            "name": "SpaceTN",
            "base_url":"https://spacenet.tn",
            "search_url":"https://spacenet.tn/module/ambjolisearch/jolisearch?search_query=",
            "selectors":{
                'product': 'div.field-product-item',
                'title':'h2.product_name a',
                "price": "div.product-price-and-shipping span.price",
                "link": "h2.product_name a",
                "image": "div.left-product a.product-thumbnail span.cover_image img",
                "description": "div[id^='product-description-short-']"
        },
        
    },
       
    
}


PRODUCT_SPECS_MAPPING = {
    "processor": ["processeur", "cpu", "intel", "amd", "ryzen", "core i"],
    "ram": ["ram", "mémoire", "memory", "ddr"],
    "storage": ["stockage", "storage", "ssd", "hdd", "disque dur", "nvme"],
    "display": ["écran", "display", "screen", "pouces", "inch", "hz"],
    "graphics": ["carte graphique", "graphics", "gpu", "nvidia", "radeon", "rtx", "gtx"],
    "battery": ["batterie", "battery", "autonomie"],
    "weight": ["poids", "weight", "kg", "grammes"]
}
TECH_CATEGORIES = {
    "smartphones": {
        "keywords": ["smartphone", "téléphone", "mobile", "iphone", "samsung", "huawei", "xiaomi", "oppo", "realme", "oneplus"],
        "exclude": ["coque", "protection", "étui", "housse", "film", "chargeur", "cable", "casque"]
    },
    "laptops": {
        "keywords": ["laptop", "ordinateur portable", "pc portable", "notebook", "macbook", "ultrabook"],
        "exclude": ["sac", "sacs", "chargeur", "souris", "clavier"]
    },
    "tablets": {
        "keywords": ["tablette", "tab", "ipad", "samsung tab", "huawei mediapad"],
        "exclude": ["coque", "protection", "étui", "support", "stylo"]
    },
    "gaming": {
        "keywords": ["gaming", "jeu", "gamer", "rtx", "gtx", "playstation", "xbox", "nintendo"],
        "exclude": ["sticker", "autocollant", "poster", "poster"]
    },
    "components": {
        "keywords": ["processeur", "cpu", "ram", "carte mère", "ssd", "disque dur", "carte graphique", "alimentation"],
        "exclude": ["cable", "vis", "support", "kit"]
    }
}