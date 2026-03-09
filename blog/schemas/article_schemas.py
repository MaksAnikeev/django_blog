from datetime import datetime
from typing import Optional

from ninja import Schema

from blog.schemas.category_schemas import CategoryGetSchemas
from users.schemas import UserGetSchemas


class ArticleRequestSchemas(Schema):
    title: str
    content: str
    category: str
    published_at: Optional[datetime] = None
    is_published: Optional[bool] = False


class ArticleChangeSchemas(Schema):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[int] = None
    published_at: Optional[datetime] = None
    is_published: Optional[bool] = False


class ArticleGetSchemas(Schema):
    id: int
    title: str
    content: str
    category: CategoryGetSchemas
    author: UserGetSchemas
    published_at: Optional[datetime] = None
    is_published: Optional[bool] = False
    created_at: datetime
    updated_at: Optional[datetime] = None
