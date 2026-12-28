from fastapi import FastAPI
from config import settings
from database import Base, engine
from users.router import router as auth_router  # Import our new router
from projects.models import Project 
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.middleware.cors import CORSMiddleware
from projects.router import router as projects_router
from tasks.models import Task
from tasks.router import router as tasks_router
from comments.models import Comment
from comments.router import router as comments_router

# Tell SQLAlchemy to create all tables in our database (if they don't exist yet)
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME, docs_url=None)

@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} - Swagger UI",
        swagger_js_url="https://cdnjs.cloudflare.com/ajax/libs/swagger-ui/5.11.0/swagger-ui-bundle.min.js",
        swagger_css_url="https://cdnjs.cloudflare.com/ajax/libs/swagger-ui/5.11.0/swagger-ui.min.css",
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"], # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"], # Allow all headers
)

# Register our authentication router with the app
app.include_router(auth_router)
app.include_router(projects_router)
app.include_router(tasks_router)
app.include_router(comments_router)

@app.get("/")
def read_root():
    return {"message": f"Welcome to the {settings.PROJECT_NAME}!"}