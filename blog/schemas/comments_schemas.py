from datetime import datetime
from typing import Optional

from ninja import Schema

from blog.schemas.article_schemas import ArticleGetSchemas
from users.schemas import UserGetSchemas


class CommentRequestSchemas(Schema):
    text_comment: str
    article_id: int


class CommentChangeSchemas(Schema):
    text_comment: Optional[str] = None
    article_id: Optional[int] = None


class CommentGetSchemas(Schema):
    id: int
    text_comment: str
    article: ArticleGetSchemas
    author: UserGetSchemas
    created_at: datetime
    updated_at: Optional[datetime] = None