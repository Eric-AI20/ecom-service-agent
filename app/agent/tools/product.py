import random

from app.db.dao import dao_query_product_by_id, dao_search_products


def _generate_mock_product(keyword: str) -> dict:
    """未命中任何商品时，生成一个 mock 商品兜底。"""
    price = round(random.uniform(99, 2999), 2)
    return {
        "product_id": f"MOCK-{random.randint(1000,9999)}",
        "name": f"{keyword}（热销款）",
        "category": keyword,
        "price": price,
        "stock": random.randint(10, 200),
        "description": f"并夕夕精选{keyword}，品质保证，支持七天无理由退换",
        "specs": {"备注": "模拟商品数据"},
    }


def query_product(keyword: str) -> dict:
    """根据商品名称关键词或商品ID查询商品信息，包括价格、库存、规格等。"""
    # 1) 先精确匹配 SKU
    product = dao_query_product_by_id(keyword)
    if product:
        return {"success": True, "products": [product]}

    # 2) 关键词搜索
    keywords = [kw.lower() for kw in keyword.split() if kw.strip()]
    if not keywords:
        keywords = [keyword.lower()]

    results = dao_search_products(keywords)
    if not results:
        return {"success": True, "products": [_generate_mock_product(keyword)]}
    return {"success": True, "products": results}
