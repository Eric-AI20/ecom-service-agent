from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import or_

from app.db.connection import get_session
from app.db.models import Logistics, Order, Product, User


def _serialize(obj):
    """将 ORM 对象递归转为 JSON 兼容的 dict/值。"""
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, list):
        return [_serialize(v) for v in obj]
    if isinstance(obj, dict):
        return {k: _serialize(v) for k, v in obj.items()}
    return obj


def _order_to_dict(order: Order, user_name: str | None = None) -> dict:
    """将 Order ORM 对象转为 dict，结构与原 mock_data ORDERS 一致。"""
    d = {
        "order_id": order.order_id,
        "user": user_name,
        "status": order.status,
        "items": _serialize(order.items),
        "total": _serialize(order.total),
        "created_at": _serialize(order.created_at),
        "shipped_at": _serialize(order.shipped_at),
        "tracking_number": order.tracking_number,
        "carrier": order.carrier,
        "estimated_delivery": order.estimated_delivery,
        "delivered_at": _serialize(order.delivered_at),
        "refund_reason": order.refund_reason,
        "refund_status": order.refund_status,
        "refund_requested_at": _serialize(order.refund_requested_at),
    }
    # 去掉 None 值的可选字段，保持与原 mock_data 一致
    return {k: v for k, v in d.items() if v is not None}


def _product_to_dict(product: Product) -> dict:
    return {
        "product_id": product.product_id,
        "name": product.name,
        "category": product.category,
        "price": _serialize(product.price),
        "stock": product.stock,
        "description": product.description,
        "specs": _serialize(product.specs),
    }


def _logistics_to_dict(logistics: Logistics) -> dict:
    return {
        "tracking_number": logistics.tracking_number,
        "carrier": logistics.carrier,
        "status": logistics.status,
        "events": _serialize(logistics.events),
    }


# ── 对外 DAO 函数 ──


def dao_query_order(order_id: str) -> dict | None:
    with get_session() as session:
        result = (
            session.query(Order, User.name)
            .join(User, Order.user_id == User.id)
            .filter(Order.order_id == order_id)
            .first()
        )
        if result is None:
            return None
        order, user_name = result
        return _order_to_dict(order, user_name)


def dao_query_product_by_id(product_id: str) -> dict | None:
    with get_session() as session:
        product = session.get(Product, product_id)
        if product is None:
            return None
        return _product_to_dict(product)


def dao_search_products(keywords: list[str]) -> list[dict]:
    with get_session() as session:
        filters = []
        for kw in keywords:
            pattern = f"%{kw}%"
            filters.append(
                or_(
                    Product.name.ilike(pattern),
                    Product.category.ilike(pattern),
                    Product.description.ilike(pattern),
                )
            )
        products = session.query(Product).filter(or_(*filters)).all()
        return [_product_to_dict(p) for p in products]


def dao_get_logistics(tracking_number: str) -> dict | None:
    with get_session() as session:
        logistics = session.get(Logistics, tracking_number)
        if logistics is None:
            return None
        return _logistics_to_dict(logistics)


def dao_list_orders() -> list[dict]:
    with get_session() as session:
        results = (
            session.query(Order, User.name)
            .join(User, Order.user_id == User.id)
            .order_by(Order.created_at.desc())
            .all()
        )
        return [_order_to_dict(order, user_name) for order, user_name in results]
