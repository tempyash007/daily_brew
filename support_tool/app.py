"""FastAPI web app for the Daily Brew support team."""

from pathlib import Path

from fastapi import FastAPI, Query, Request
from fastapi.templating import Jinja2Templates

from queries import customers_with_multiple_open_tickets, old_shipped_orders, open_tickets, search
from replies import suggested_reply


ROOT = Path(__file__).parent
app = FastAPI(title="Daily Brew Support Tool")
templates = Jinja2Templates(directory=str(ROOT / "templates"))


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/api/search")
def api_search(q: str = Query(default="")):
    return search(q)


@app.get("/api/tickets")
def api_tickets():
    result = []
    for ticket in open_tickets():
        order = None
        if ticket["latest_order_id"]:
            order = {
                "order_id": ticket["latest_order_id"],
                "customer_name": ticket["latest_order_customer_name"],
                "created_at": ticket["latest_order_created_at"],
                "status": ticket["latest_order_status"],
                "courier": ticket["latest_order_courier"],
                "awb": ticket["latest_order_awb"],
                "pincode": ticket["latest_order_pincode"],
                "items": ticket["latest_order_items"],
                "total": ticket["latest_order_total"],
            }
        result.append({**ticket, "suggested_reply": suggested_reply(order)})
    return result


@app.get("/api/flags")
def api_flags():
    delayed = old_shipped_orders()
    repeat_tickets = customers_with_multiple_open_tickets()
    return {
        "delayed_shipments": delayed,
        "multiple_open_tickets": repeat_tickets,
        "delayed_count": len(delayed),
        "multiple_open_ticket_customer_count": len(repeat_tickets),
    }
