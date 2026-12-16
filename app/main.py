from fastapi import FastAPI
from app.routers import auth, employees, assets, credentials, profiles, pages

app = FastAPI(title="AdminBox API", version="1.0.0")

app.include_router(auth.router)
app.include_router(employees.router)
app.include_router(assets.router)
app.include_router(credentials.router)
app.include_router(profiles.router)
app.include_router(pages.router)