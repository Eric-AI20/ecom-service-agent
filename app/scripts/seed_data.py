"""将 mock_data.py 中的初始数据播种到 PostgreSQL。幂等：重复运行不会重复插入。"""

from app.agent.tools.mock_data import ORDERS, PRODUCTS, LOGISTICS
from app.db.connection import get_engine, get_session
from app.db.models import Base, Logistics, Order, Product, User


def seed():
    # 1) 自动建表
    Base.metadata.create_all(get_engine())

    session = get_session()
    try:
        # 2) 播种用户
        for name in set(o["user"] for o in ORDERS.values()):
            existing = session.query(User).filter(User.name == name).first()
            if existing is None:
                session.add(User(name=name))

        session.flush()  # 生成 user.id 供后续使用

        # name → id 映射
        user_map = {u.name: u.id for u in session.query(User).all()}

        # 3) 播种商品
        for p in PRODUCTS.values():
            if session.get(Product, p["product_id"]) is None:
                session.add(Product(
                    product_id=p["product_id"],
                    name=p["name"],
                    category=p["category"],
                    price=p["price"],
                    stock=p["stock"],
                    description=p["description"],
                    specs=p["specs"],
                ))

        # 4) 播种物流
        for l in LOGISTICS.values():
            if session.get(Logistics, l["tracking_number"]) is None:
                session.add(Logistics(
                    tracking_number=l["tracking_number"],
                    carrier=l["carrier"],
                    status=l["status"],
                    events=l["events"],
                ))

        # 5) 播种订单
        for o in ORDERS.values():
            if session.get(Order, o["order_id"]) is None:
                session.add(Order(
                    order_id=o["order_id"],
                    user_id=user_map[o["user"]],
                    status=o["status"],
                    items=o["items"],
                    total=o["total"],
                    created_at=o.get("created_at"),
                    shipped_at=o.get("shipped_at"),
                    tracking_number=o.get("tracking_number"),
                    carrier=o.get("carrier"),
                    estimated_delivery=o.get("estimated_delivery"),
                    delivered_at=o.get("delivered_at"),
                    refund_reason=o.get("refund_reason"),
                    refund_status=o.get("refund_status"),
                    refund_requested_at=o.get("refund_requested_at"),
                ))

        session.commit()
        print("播种完成：已导入用户、商品、物流、订单数据。")

    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed()
