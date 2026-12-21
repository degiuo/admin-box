from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routers import auth, employees, assets, credentials, profiles, pages, subscriptions

app = FastAPI(
    title="AdminBox API", 
    version="1.0.0", 
    docs_url="/docs",
    swagger_js_url="/static/swagger/swagger-ui-bundle.js",
    swagger_css_url="/static/swagger/swagger-ui.css",
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(auth.router)
app.include_router(employees.router)
app.include_router(assets.router)
app.include_router(credentials.router)
app.include_router(profiles.router)
app.include_router(pages.router)
app.include_router(subscriptions.router)
