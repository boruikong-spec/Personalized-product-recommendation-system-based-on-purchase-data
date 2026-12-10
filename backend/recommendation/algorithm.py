from django.db.models import Sum
from django.utils import timezone

from products.models import Product, Promotion
from orders.models import PurchaseHistory


# =========================================
# 权重配置
# =========================================

# 老用户分项上限,理论满分 1.50
WEIGHTS = {
    # 买了饮料立刻推荐饮料:近 14 天买过该品类
    "category": 0.30,
    # 买了可口可乐推荐百事可乐:与买过的其他商品相似
    # (同品类 + 同口味 + 同价位)
    "similar": 0.40,
    # 买过同一商品本身,到期复购(180 天衰减)
    "repurchase": 0.15,
    # 长期口味偏好
    "taste": 0.20,
    # 长期价格偏好
    "price": 0.15,
    # 健康偏好:没有健康标签的商品(如生活用品)自动不参与
    "health": 0.10,
    # 季节
    "season": 0.10,
    # 促销加成
    "promotion": 0.10,
}

# 老用户理论满分(0.30 + 0.40 + 0.15 + 0.20 + 0.15
#              + 0.10 + 0.10 + 0.10)
# 这是"食品"的满分;生活用品/기타 见 get_applicable_max
MAX_SCORE = 1.50

# 冷启动(新用户 / 180 天未购买)上限
COLD_START_MAX = 0.50

# 时间衰减窗口(天)
CATEGORY_WINDOW = 14      # 品类即时分:两周内买过该品类
SIMILAR_WINDOW = 60       # 相似替代分:两个月内买过相似商品
REPURCHASE_WINDOW = 180   # 复购分:半年内买过同一商品
INACTIVE_DAYS = 180       # 超过 180 天无购买视为冷启动

# 近期购买降权(只作用于偶尔购买的商品)
RECENT_PENALTY_3D = 0.50  # 3 天内买过 -> x0.50
RECENT_PENALTY_7D = 0.75  # 7 天内买过 -> x0.75

# 高频复购豁免:同一商品买过 >= 3 次
# 或累计 >= 5 件,视为常用品,不再降权
REPURCHASE_HABIT_TIMES = 3
REPURCHASE_HABIT_QUANTITY = 5


# =========================================
# 品类适用性(公平评分)
# =========================================

# 有口味/健康概念的食品品类
FOOD_CATEGORIES = {"drink", "snack", "instant", "fruit"}

# 占位标签:数据库里表示"没有该属性"的值,视为无标签
PLACEHOLDER_TAGS = {"", "none"}


def clean_tag(value):
    """'none'/空字符串 -> None(视为没有该属性)"""
    if value in PLACEHOLDER_TAGS:
        return None
    return value


def is_food(product):
    """食品才有口味/健康概念,生活用品/기타 没有"""
    return product.category in FOOD_CATEGORIES


def get_applicable_max(product):
    """
    公平评分的关键:每个商品只在"自己品类可用的维度"内计满分。

    食品        = 1.50(全部维度)
    生活用品/기타 = 1.05(无口味/健康;相似分只剩同品类+同价位)

    推荐度和排序都按 raw / applicable_max 的匹配率计算,
    食品和生活用品才能公平比较。
    """
    max_score = (
        WEIGHTS["category"]
        + WEIGHTS["repurchase"]
        + WEIGHTS["price"]
        + WEIGHTS["season"]
        + WEIGHTS["promotion"]
    )

    if is_food(product):
        max_score += (
            WEIGHTS["similar"]
            + WEIGHTS["taste"]
            + WEIGHTS["health"]
        )
    else:
        # 相似分对非食品只剩:同品类 0.15 + 同价位 0.10
        max_score += 0.25

    return max_score


def time_decay(last_dt, window_days):
    """
    线性时间衰减:刚发生 = 1.0,超过 window_days 天 = 0
    """
    days = (timezone.now() - last_dt).days

    if days >= window_days:
        return 0

    return 1 - days / window_days


def get_user_preferences(user_id):
    """
    分析用户购买历史,构建偏好画像。

    - taste / health / price / category:
        标签 -> 累计购买件数(长期偏好,无时间衰减)
    - purchased_products:
        商品 id -> {"product", "last"}
        最后一次购买时间,用于相似替代分 / 复购分 / 近期降权
    - last_category_purchase:
        品类标签 -> 最后一次购买该品类的时间
        用于"买了饮料立刻推荐饮料"的品类即时分
    """

    history = PurchaseHistory.objects.filter(
        user_id=user_id
    ).order_by("purchased_at")

    preferences = {
        "taste": {},
        "health": {},
        "price": {},
        "category": {},
        "purchased_products": {},
        "last_category_purchase": {},
    }

    for record in history:

        product = record.product

        # 记录每个买过的商品:
        # 最后一次购买时间 / 购买次数 / 累计件数
        purchased = preferences["purchased_products"]

        if product.id in purchased:
            # order_by("purchased_at") 保证后遍历的记录更新
            purchased[product.id]["last"] = record.purchased_at
            purchased[product.id]["times"] += 1
            purchased[product.id]["quantity"] += record.quantity
        else:
            purchased[product.id] = {
                "product": product,
                "last": record.purchased_at,
                "times": 1,
                "quantity": record.quantity,
            }

        # 记录每个品类的最后一次购买时间
        category = product.category_tag

        if category:
            preferences["last_category_purchase"][category] = (
                record.purchased_at
            )

        # 标签长期偏好:按购买件数累加
        # 口味/健康只统计食品(生活用品的 'none'/'normal'
        # 是占位值,不构成真实偏好)
        tags = {
            "price": product.price_tag,
            "category": product.category_tag,
        }

        if is_food(product):
            tags["taste"] = clean_tag(product.taste_tag)
            tags["health"] = clean_tag(product.health_tag)

        for key, value in tags.items():

            if value:
                preferences[key][value] = (
                    preferences[key].get(value, 0)
                    + record.quantity
                )

    return preferences


def is_cold_start_user(user_id):
    """
    新用户(无购买记录),
    或最后一次购买已超过 180 天的用户。
    """
    last_purchase = PurchaseHistory.objects.filter(
        user_id=user_id
    ).order_by("-purchased_at").first()

    if not last_purchase:
        return True

    days = (
        timezone.now().date()
        - last_purchase.purchased_at.date()
    ).days

    return days > INACTIVE_DAYS


def calculate_category_score(product, preferences):
    """
    品类即时分(上限 0.30)

    近 14 天内买过该品类,按距上次购买天数线性衰减:
    今天买了饮料 -> 饮料类商品立刻拿满 0.30,两周后归零。
    """
    category = product.category_tag

    last_purchase = preferences[
        "last_category_purchase"
    ].get(category)

    if not last_purchase:
        return 0

    decay = time_decay(
        last_purchase,
        CATEGORY_WINDOW
    )

    return WEIGHTS["category"] * decay


def calculate_similar_score(product, preferences):
    """
    相似替代分(上限 0.40)

    与用户买过的"其他商品"比较相似度:
        同品类 +0.15 / 同口味 +0.15 / 同价位 +0.10
    再乘该商品最后一次购买的时间衰减(60 天窗口)。

    例如买了可口可乐:
    百事可乐(同品类 + 同口味)得分很高,
    薯片 -> 虾条同理。

    取最相似的一个商品,不累加,
    防止买很多同类商品把该项刷满。
    不和商品自己比(自己靠复购分 + 近期降权控制)。
    """
    best = 0

    for product_id, info in preferences[
        "purchased_products"
    ].items():

        # 排除商品本身
        if product_id == product.id:
            continue

        bought = info["product"]

        similarity = 0

        if (
            bought.category_tag
            and bought.category_tag == product.category_tag
        ):
            similarity += 0.15

        # 口味相似只在双方都有真实口味标签时才算,
        # 防止两个 'none'(没口味)互相匹配
        bought_taste = clean_tag(bought.taste_tag)
        product_taste = clean_tag(product.taste_tag)

        if (
            bought_taste
            and bought_taste == product_taste
        ):
            similarity += 0.15

        if (
            bought.price_tag
            and bought.price_tag == product.price_tag
        ):
            similarity += 0.10

        if similarity == 0:
            continue

        decay = time_decay(
            info["last"],
            SIMILAR_WINDOW
        )

        best = max(
            best,
            similarity * decay
        )

    return min(best, WEIGHTS["similar"])


def calculate_repurchase_score(product, preferences):
    """
    复购分(上限 0.15)

    买过该商品本身:按最后一次购买时间 180 天线性衰减。
    配合近期降权(3 天内 x0.50 / 7 天内 x0.75),
    刚买过的商品不会被推,到期后逐渐回到推荐位。
    """
    info = preferences["purchased_products"].get(
        product.id
    )

    if not info:
        return 0

    decay = time_decay(
        info["last"],
        REPURCHASE_WINDOW
    )

    return WEIGHTS["repurchase"] * decay


def calculate_taste_score(product, preferences):
    """
    口味偏好分(上限 0.20,只对食品计算)

    生活用品/기타 没有口味概念,不参与。
    命中历史口味标签:基础 0.12,
    每件购买量再 +0.02(最多 +0.08),
    买得越多的口味权重越高。
    """
    if not is_food(product):
        return 0

    taste = clean_tag(product.taste_tag)

    if not taste:
        return 0

    count = preferences["taste"].get(taste)

    if not count:
        return 0

    return min(
        0.12 + count * 0.02,
        WEIGHTS["taste"]
    )


def calculate_price_score(product, preferences):
    """
    价格偏好分(上限 0.15)

    命中历史价格档:基础 0.10,
    每件购买量再 +0.01(最多 +0.05)。
    """
    count = preferences["price"].get(
        product.price_tag
    )

    if not count:
        return 0

    return min(
        0.10 + count * 0.01,
        WEIGHTS["price"]
    )


def calculate_health_score(product, preferences):
    """
    健康偏好分(上限 0.10,只对食品计算)

    生活用品/기타 没有健康标准,不参与;
    食品的占位值 'none' 同样跳过。
    """
    if not is_food(product):
        return 0

    health = clean_tag(product.health_tag)

    if not health:
        return 0

    count = preferences["health"].get(health)

    if not count:
        return 0

    return WEIGHTS["health"]


def calculate_season_score(product):
    """
    季节分(上限 0.10)

    商品季节标签命中当前季节得满,否则 0。
    """
    current_month = timezone.now().month

    if current_month in [3, 4, 5]:
        season = "spring"
    elif current_month in [6, 7, 8]:
        season = "summer"
    elif current_month in [9, 10, 11]:
        season = "autumn"
    else:
        season = "winter"

    if product.time_tag == season:
        return WEIGHTS["season"]

    return 0


def calculate_promotion_score(
    product,
    cap=WEIGHTS["promotion"]
):
    """
    促销分

    当前有效促销的 promotion_weight 累加,封顶 cap。
    老用户 cap=0.10,冷启动 cap=0.20。
    """
    now = timezone.now()

    promotions = Promotion.objects.filter(
        product=product,
        is_active=True,
        start_date__lte=now,
        end_date__gte=now
    )

    score = sum(
        promotion.promotion_weight
        for promotion in promotions
    )

    return min(score, cap)


def calculate_popularity_score(product):
    """
    热门度分(只用于冷启动,上限 0.30)

    按全站所有用户的累计购买件数分档。
    """
    purchase_count = (
        PurchaseHistory.objects
        .filter(product=product)
        .aggregate(
            total_quantity=Sum("quantity")
        )["total_quantity"]
        or 0
    )

    if purchase_count >= 20:
        return 0.30

    elif purchase_count >= 10:
        return 0.25

    elif purchase_count >= 7:
        return 0.20

    elif purchase_count >= 5:
        return 0.15

    elif purchase_count >= 3:
        return 0.10

    elif purchase_count >= 1:
        return 0.05

    return 0


def calculate_score_breakdown(product, preferences):
    """
    老用户:各分项得分明细(total 未含近期降权)
    """
    breakdown = {
        "category": calculate_category_score(
            product, preferences
        ),
        "similar": calculate_similar_score(
            product, preferences
        ),
        "repurchase": calculate_repurchase_score(
            product, preferences
        ),
        "taste": calculate_taste_score(
            product, preferences
        ),
        "price": calculate_price_score(
            product, preferences
        ),
        "health": calculate_health_score(
            product, preferences
        ),
        "season": calculate_season_score(product),
        "promotion": calculate_promotion_score(product),
    }

    breakdown["total"] = sum(breakdown.values())

    return breakdown


def apply_recent_purchase_penalty(
    score,
    product,
    preferences
):
    """
    近期购买降权(只作用于同一商品)

    3 天内买过 -> x0.50
    7 天内买过 -> x0.75

    高频复购豁免:同一商品买过 >= 3 次或累计 >= 5 件,
    说明这是用户的常用品(如天天买的可乐),
    持续复购本身就是最强的推荐信号,不再降权。

    两种场景因此自动区分:
    - 偶尔买一次可口可乐 -> 可口可乐降权,
      没买过的百事可乐顶上来;
    - 一直买可口可乐 -> 可口可乐是常用品,
      照常推荐。
    """
    info = preferences["purchased_products"].get(
        product.id
    )

    if not info:
        return score

    # 高频复购的常用品,不降权
    if (
        info["times"] >= REPURCHASE_HABIT_TIMES
        or info["quantity"] >= REPURCHASE_HABIT_QUANTITY
    ):
        return score

    days = (
        timezone.now().date()
        - info["last"].date()
    ).days

    if days <= 3:
        return score * RECENT_PENALTY_3D

    if days <= 7:
        return score * RECENT_PENALTY_7D

    return score


def get_recommendation_reasons(breakdown, cold_start):
    """
    根据得分明细生成推荐理由(韩语,前端标签展示)
    """
    reasons = []

    if cold_start:

        if breakdown["popularity"] >= 0.25:
            reasons.append(
                "많은 고객이 구매한 인기 상품"
            )

        if breakdown["promotion"] > 0:
            reasons.append(
                "현재 프로모션 상품"
            )

    else:

        if breakdown["category"] > 0:
            reasons.append(
                "최근 구매한 카테고리 상품"
            )

        if breakdown["similar"] > 0:
            reasons.append(
                "구매한 상품과 유사한 상품"
            )

        if breakdown["repurchase"] > 0:
            reasons.append(
                "과거 구매 기록이 있는 상품"
            )

        if breakdown["taste"] > 0:
            reasons.append(
                "선호하는 맛과 유사한 상품"
            )

        if breakdown["health"] > 0:
            reasons.append(
                "선호하는 건강 유형 상품"
            )

        if breakdown["price"] > 0:
            reasons.append(
                "선호하는 가격대 상품"
            )

        if breakdown["season"] > 0:
            reasons.append(
                "현재 계절에 적합한 상품"
            )

        if breakdown["promotion"] > 0:
            reasons.append(
                "현재 프로모션 상품"
            )

    if not reasons:
        reasons.append(
            "고객에게 추천하는 인기 상품"
        )

    return reasons


def get_product_recommendation(
    product,
    preferences,
    cold_start
):
    """
    计算单个商品的推荐结果。

    - 冷启动:热门度 + 促销,上限 0.50
    - 老用户:品类即时 + 相似替代 + 复购
              + 口味 / 价格 / 健康 + 季节 + 促销,
              最后应用近期购买降权
    """

    if cold_start:

        breakdown = {
            "popularity": calculate_popularity_score(
                product
            ),
            "promotion": calculate_promotion_score(
                product,
                cap=0.20
            ),
        }

        score = min(
            breakdown["popularity"]
            + breakdown["promotion"],
            COLD_START_MAX
        )

        max_score = COLD_START_MAX

    else:

        breakdown = calculate_score_breakdown(
            product,
            preferences
        )

        score = apply_recent_purchase_penalty(
            breakdown["total"],
            product,
            preferences
        )

        # 公平评分:分母用该商品品类的可用满分
        max_score = get_applicable_max(product)

    match_ratio = min(score / max_score, 1.0)

    return {
        "product": product,
        "score": round(score, 2),
        "max_score": max_score,
        "match_ratio": round(match_ratio, 4),
        "breakdown": breakdown,
        "cold_start": cold_start,
        "reasons": get_recommendation_reasons(
            breakdown,
            cold_start
        ),
    }


def recommend_products(user_id, limit=5):
    """
    返回推荐商品(只推荐有库存的商品,按分数降序)。
    """
    available_products = Product.objects.filter(
        stock__gt=0
    )

    preferences = get_user_preferences(user_id)

    cold_start = is_cold_start_user(user_id)

    recommendations = []

    for product in available_products:

        item = get_product_recommendation(
            product,
            preferences,
            cold_start
        )

        recommendations.append(item)

    # 按匹配率排序(公平:食品按 1.50 归一,
    # 生活用品/기타按 1.05 归一;同分保持稳定顺序)
    recommendations.sort(
        key=lambda item: item["match_ratio"],
        reverse=True
    )

    return recommendations[:limit]
