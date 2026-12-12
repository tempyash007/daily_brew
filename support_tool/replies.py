"""Short WhatsApp-style support reply templates."""


def _first_name(name):
    return (name or "there").strip().split()[0]


def suggested_reply(order=None):
    """Return a short reply based only on the order facts available."""
    if not order:
        return "Hi, I couldn’t find an order for you. Please share your order number so our support team can help."

    first_name = _first_name(order.get("customer_name"))
    order_id = order["order_id"]
    status = order["status"]
    if status == "packed":
        return f"Hi {first_name}, your Daily Brew order {order_id} is packed and will ship in 1–2 business days."
    if status == "shipped":
        courier = order.get("courier") or "our courier"
        awb = order.get("awb") or "tracking details pending"
        return f"Hi {first_name}, your order {order_id} has shipped with {courier}. AWB: {awb}. Delivery takes 3–7 business days depending on your pin code."
    if status == "delivered":
        return f"Hi {first_name}, your order {order_id} is marked delivered. If you haven’t received it, please share the order number with our support team."
    if status == "returned":
        return f"Hi {first_name}, your order {order_id} is marked returned. Please contact our support team with the order number so they can help with the refund process."
    return f"Hi {first_name}, we’re checking order {order_id}. Our support team will help with the latest update."
