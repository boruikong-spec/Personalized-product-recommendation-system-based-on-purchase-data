"""
Seed script: Korean supermarket products (50 total)

1. Rename existing 20 products (id 1~20) to Korean names.
2. Add 30 new products (id 21~50) spread across the
   existing categories: drink / snack / instant / fruit / daily / other.

Tags stay in English because the recommendation
algorithm matches on English tag values.

Run:  venv/Scripts/python.exe seed_products.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from products.models import Product  # noqa: E402

# ---------------------------------------------------------
# 1. Existing products -> Korean names
#    (id: (name, brand))
# ---------------------------------------------------------

RENAME_MAP = {
    1: ("코카콜라", "코카콜라"),
    2: ("펩시콜라", "펩시"),
    3: ("아이스 아메리카노", "스타벅스"),
    4: ("삼각김밥", "CJ"),
    5: ("치킨 샌드위치", "서브웨이"),
    6: ("초코파이", "오리온"),
    7: ("포테이토칩", "레이"),
    8: ("로투스 쿠키", "로투스"),
    9: ("신라면", "농심"),
    10: ("도시락", "CU"),
    11: ("사과", "굿농장"),
    12: ("바나나", "굿농장"),
    13: ("오렌지주스", "델몬트"),
    14: ("바나나맛우유", "빙그레"),
    15: ("닭가슴살", "하림"),
    16: ("프로틴바", "켈로그"),
    17: ("핫커피", "맥심"),
    18: ("프레시 샐러드", "프레시팜"),
    19: ("화장지", "크리넥스"),
    20: ("칫솔", "오랄비"),
}

# ---------------------------------------------------------
# 2. New products (id, name, category, brand, price, stock,
#    taste, time, health, price_tag, category_tag)
# ---------------------------------------------------------

NEW_PRODUCTS = [
    # --- 음료 (drink) ---
    (21, "칠성 사이다", "drink", "롯데칠성", 1500, 110, "sweet", "day", "low", "cheap", "cold_drink"),
    (22, "포카리스웨트", "drink", "동아제약", 1800, 100, "fresh", "day", "normal", "cheap", "ion_drink"),
    (23, "딸기우유", "drink", "서울우유", 1700, 85, "sweet", "morning", "normal", "cheap", "milk"),
    (24, "초코우유", "drink", "매일유업", 1700, 85, "sweet", "morning", "normal", "cheap", "milk"),
    # --- 간식 (snack) ---
    (25, "새우깡", "snack", "농심", 1700, 130, "salty", "afternoon", "low", "cheap", "snack"),
    (26, "오감자", "snack", "오리온", 1700, 120, "salty", "evening", "low", "cheap", "snack"),
    (27, "초코칩 쿠키", "snack", "크라운", 2500, 90, "sweet", "afternoon", "low", "cheap", "cookie"),
    (28, "가나 초콜릿", "snack", "롯데", 2500, 100, "sweet", "afternoon", "low", "cheap", "chocolate_snack"),
    (29, "과일 젤리", "snack", "해태", 1500, 110, "sweet", "day", "low", "cheap", "snack"),
    # --- 즉석식품 (instant) ---
    (30, "불닭볶음면", "instant", "삼양", 1300, 150, "salty", "night", "low", "cheap", "noodle"),
    (31, "즉석밥", "instant", "햇반", 1500, 100, "none", "lunch", "normal", "cheap", "meal"),
    (32, "컵떡볶이", "instant", "농심", 1700, 90, "spicy", "night", "low", "cheap", "fast_food"),
    (33, "고기만두", "instant", "CJ", 4000, 70, "salty", "evening", "normal", "medium", "fast_food"),
    (34, "스팸", "instant", "CJ", 5500, 60, "salty", "day", "low", "medium", "side_dish"),
    # --- 과일 (fruit) ---
    (35, "딸기", "fruit", "굿농장", 5000, 40, "sweet", "day", "high", "medium", "fruit"),
    (36, "포도", "fruit", "굿농장", 6000, 35, "sweet", "day", "high", "expensive", "fruit"),
    (37, "복숭아", "fruit", "굿농장", 4000, 50, "sweet", "day", "high", "medium", "fruit"),
    (38, "배", "fruit", "굿농장", 5000, 45, "sweet", "day", "high", "medium", "fruit"),
    (39, "키위", "fruit", "굿농장", 3000, 55, "fresh", "day", "high", "medium", "fruit"),
    (40, "귤", "fruit", "굿농장", 4000, 60, "sweet", "day", "high", "medium", "fruit"),
    # --- 생활용품 (daily) ---
    (41, "샴푸", "daily", "미쟝센", 8000, 50, "none", "day", "normal", "expensive", "daily_goods"),
    (42, "물티슈", "daily", "순수", 3000, 80, "none", "day", "normal", "medium", "daily_goods"),
    (43, "치약", "daily", "2080", 3500, 70, "none", "day", "normal", "medium", "daily_goods"),
    (44, "주방세제", "daily", "트리오", 3000, 75, "none", "day", "normal", "cheap", "daily_goods"),
    (45, "손세정제", "daily", "깨끗한나라", 4000, 65, "none", "day", "normal", "medium", "daily_goods"),
    # --- 기타 (other) ---
    (46, "배추김치", "other", "종가집", 7000, 50, "spicy", "day", "high", "medium", "side_dish"),
    (47, "볼펜", "other", "모나미", 1000, 200, "none", "day", "normal", "cheap", "stationery"),
    (48, "배터리", "other", "듀라셀", 5000, 60, "none", "day", "normal", "medium", "daily_goods"),
    (49, "3단 우산", "other", "제우스", 5000, 40, "none", "day", "normal", "medium", "daily_goods"),
    (50, "KF94 마스크", "other", "크린토피아", 5000, 100, "none", "day", "high", "medium", "daily_goods"),
]


def main():
    # 1. Rename existing products
    renamed = 0

    for product in Product.objects.filter(id__in=RENAME_MAP):
        new_name, new_brand = RENAME_MAP[product.id]
        product.name = new_name
        product.brand = new_brand
        product.save(update_fields=["name", "brand"])
        renamed += 1

    print(f"Renamed products: {renamed}/20")

    # 2. Create new products (idempotent: upsert by id)
    created = 0
    updated = 0

    for row in NEW_PRODUCTS:
        pid = row[0]

        obj, was_created = Product.objects.update_or_create(
            id=pid,
            defaults={
                "name": row[1],
                "category": row[2],
                "brand": row[3],
                "price": row[4],
                "stock": row[5],
                "taste_tag": row[6],
                "time_tag": row[7],
                "health_tag": row[8],
                "price_tag": row[9],
                "category_tag": row[10],
            },
        )

        if was_created:
            created += 1
        else:
            updated += 1

    print(f"Created products: {created}")
    print(f"Updated products: {updated}")

    # 3. Summary by category
    total = Product.objects.count()

    print(f"Total products: {total}")

    for product in Product.objects.all().order_by("id"):
        print(f"{product.id:3d} | {product.name} | {product.category} | {product.brand} | {product.price}")


if __name__ == "__main__":
    main()
