from fastapi import FastAPI
from api.product_routes import router as product_router
from api.customer_routes import router as customer_router
from api.order_routes import router as order_router
from api.admin_routes import router as admin_router

app = FastAPI(title="Uzfa Creations - Business Order Management System API")

app.include_router(product_router)
app.include_router(customer_router)
app.include_router(order_router)
app.include_router(admin_router)


@app.get("/")
def root():
    return {"message": "Welcome to Uzfa Creations API"}