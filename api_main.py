from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.product_routes import router as product_router
from api.customer_routes import router as customer_router
from api.order_routes import router as order_router
from api.admin_routes import router as admin_router

app = FastAPI(title="Uzfa Creations - Business Order Management System API")

# Allow the frontend (running on a different port/origin) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(product_router)
app.include_router(customer_router)
app.include_router(order_router)
app.include_router(admin_router)


@app.get("/")
def root():
    return {"message": "Welcome to Uzfa Creations API"}