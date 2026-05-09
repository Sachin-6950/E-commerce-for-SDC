import random

categories = ["Literature", "Garments", "Ayurveda", "Yagya Samagri", "DSVV Merchandise"]

literature_titles = [
    "Jeevan Jeene ki Kala", "Sakarत्मक Chintan", "Parivar Nirman", "Nari Sashaktikaran", 
    "Gita Bodh", "Gayatri Mahavigyan", "Yug Nirman Yojana", "Safalta Ke Sutra",
    "Pragya Abhiyan", "Bal Sanskar", "Yuva Jagran", "Pariwarik Samriddhi",
    "Adhyatmik Pragati", "Dhyan aur Sadhana", "Swasthya Raksha", "Paryavaran Sanrakshan",
    "Manushya me Devatva", "Punarjanm", "Karma Phal", "Shantikunj Darshan"
]

garments_titles = [
    "Cotton Dhoti (White)", "Cotton Dhoti (Yellow)", "Silk Dhoti", "Kurta Pyjama Set (White)",
    "Kurta Pyjama Set (Yellow)", "Handloom Gamcha", "Saffron Gamcha", "Khadi Kurta",
    "Ladies Saree (White/Red border)", "Ladies Saree (Yellow)", "DSVV Student Uniform",
    "Yoga Mat Cover", "Sadhana Asan", "Winter Shawl", "Cotton Towel"
]

ayurveda_titles = [
    "Pragya Peya (Herbal Tea)", "Chyawanprash Awaleha", "Amrit Ras", "Brahmi Vati",
    "Ashwagandha Churna", "Triphala Churna", "Neem Vati", "Tulsi Drops",
    "Amla Juice", "Aloe Vera Juice", "Giloy Vati", "Shilajit Capsule",
    "Chandan Vati", "Digestive Churna", "Joint Pain Oil", "Hair Care Oil"
]

yagya_titles = [
    "Copper Havan Kund", "Iron Havan Kund", "Yagya Samagri (1kg)", "Yagya Samagri (5kg)",
    "Pure Cow Ghee (1L)", "Pure Cow Ghee (5L)", "Mango Wood Samidha", "Sandalwood Samidha",
    "Navgrah Samidha", "Camphor (Kapur)", "Cotton Wicks (Bati)", "Incense Sticks (Agarbatti)",
    "Dhoop Batti", "Achamani & Panchpatra", "Yagya Pustika"
]

merch_titles = [
    "DSVV Canvas Bag", "DSVV Diary (2026)", "Premium Pen Set", "Gayatri Mantra Frame",
    "Shantikunj Calendar", "Water Bottle (Copper)", "Keychain", "Wall Clock",
    "Mug with DSVV Logo", "Desk Organizer"
]

images_map = {
    "Literature": [
        "https://images.unsplash.com/photo-1544947950-fa07a98d237f?auto=format&fit=crop&w=400&q=80",
        "https://images.unsplash.com/photo-1512820790803-83ca734da794?auto=format&fit=crop&w=400&q=80",
        "https://images.unsplash.com/photo-1495640388908-05fa85288e61?auto=format&fit=crop&w=400&q=80"
    ],
    "Garments": [
        "https://images.unsplash.com/photo-1583391733959-b003b5722dc4?auto=format&fit=crop&w=400&q=80",
        "https://images.unsplash.com/photo-1620054366606-d24e164101e4?auto=format&fit=crop&w=400&q=80",
        "https://images.unsplash.com/photo-1582230076757-b121e496a793?auto=format&fit=crop&w=400&q=80"
    ],
    "Ayurveda": [
        "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?auto=format&fit=crop&w=400&q=80",
        "https://images.unsplash.com/photo-1608686207856-001b95cf60ca?auto=format&fit=crop&w=400&q=80",
        "https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&w=400&q=80"
    ],
    "Yagya Samagri": [
        "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=400&q=80",
        "https://images.unsplash.com/photo-1523206489230-c012c64b2b48?auto=format&fit=crop&w=400&q=80",
        "https://images.unsplash.com/photo-1554188248-986adbb7ecbe?auto=format&fit=crop&w=400&q=80"
    ],
    "DSVV Merchandise": [
        "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?auto=format&fit=crop&w=400&q=80",
        "https://images.unsplash.com/photo-1580227318721-a3f2d0139bc6?auto=format&fit=crop&w=400&q=80",
        "https://images.unsplash.com/photo-1616628188544-3d9db7c37617?auto=format&fit=crop&w=400&q=80"
    ]
}

def generate_products():
    products = []
    images_data = {}
    reviews_data = {}
    
    def add_product(name, desc, price, cat):
        primary_img = random.choice(images_map[cat])
        products.append({
            "name": name,
            "description": desc,
            "price": float(price),
            "image": primary_img,
            "category": cat,
            "rating": round(random.uniform(4.0, 5.0), 1),
            "reviews_count": 2
        })
        # Add 3 images
        images_data[name] = random.sample(images_map[cat], 3)
        # Add 2 mock reviews
        reviews_data[name] = [
            {"rating": random.randint(4, 5), "text": "Very authentic and high quality. Highly recommended!"},
            {"rating": random.randint(3, 5), "text": "Good product, received on time and well packaged."}
        ]

    # Literature (40 items)
    for i in range(40):
        title = random.choice(literature_titles) + f" (Vol {i%5 + 1})"
        add_product(title, "Inspirational literature by Pt. Shriram Sharma Acharya focusing on self-refinement.", random.randint(50, 300), "Literature")
        
    # Garments (20 items)
    for i in range(20):
        add_product(random.choice(garments_titles) + f" - Model {i}", "High-quality, comfortable handloom garments suitable for Sadhana.", random.randint(300, 1500), "Garments")
        
    # Ayurveda (25 items)
    for i in range(25):
        add_product(random.choice(ayurveda_titles) + (" (Premium)" if i%3==0 else ""), "Authentic Ayurvedic preparation made in Shantikunj pharmacy.", random.randint(100, 800), "Ayurveda")
        
    # Yagya Samagri (15 items)
    for i in range(15):
        add_product(random.choice(yagya_titles) + (" (Combo)" if i%4==0 else ""), "Pure and authentic materials for performing Yagya at home.", random.randint(200, 2500), "Yagya Samagri")
        
    # Merch (10 items)
    for i in range(10):
        add_product(random.choice(merch_titles) + f" V{i}", "Official Dev Sanskriti Vishwavidyalaya merchandise and souvenirs.", random.randint(100, 900), "DSVV Merchandise")
        
    return products, images_data, reviews_data
