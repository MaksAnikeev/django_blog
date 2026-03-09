from typing import Optional

from ninja import Schema


class CategoryGetSchemas(Schema):
    id: int
    title: str
    descriptions: Optional[str] = None
