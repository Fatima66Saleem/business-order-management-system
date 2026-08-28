from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from api.product_routes import router as product_router
from api.customer_routes import router as customer_router
from api.order_routes import router as order_router
from api.admin_routes import router as admin_router
from api.review_routes import router as review_router

app = FastAPI(title="Uzfa Creations - Business Order Management System API")

# Allow ALL origins so frontend works whether opened via file://, localhost, or Live Server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(product_router)
app.include_router(customer_router)
app.include_router(order_router)
app.include_router(admin_router)
app.include_router(review_router)

# Serve the frontend folder as static files
app.mount("/app", StaticFiles(directory="frontend", html=True), name="frontend")
Path("uploads/products").mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/")
def root():
    return {"message": "Welcome to Uzfa Creations API — visit /app/admin or /app/customer"}