from ninja import NinjaAPI

from users.api import router as auth_router
from blog.api.api_article import router as article_router
from blog.api.api_comments import router as comment_router


api = NinjaAPI(
    title="Мой блог",
    description="API для блога с авторизацией через JWT",
    servers=[
        {"url": "/", "description": "Относительный путь от /api/"},
        {"url": "http://127.0.0.1:8000/api", "description": "Полный локальный"},
    ],
    # auth=jwt_auth, # если нужно логиниться на все ручки
)

api.add_router("/auth", auth_router, tags=["Auth"])
api.add_router("/article", article_router , tags=["Статьи"])
api.add_router("/comment", comment_router, tags=["Комментарии"])
