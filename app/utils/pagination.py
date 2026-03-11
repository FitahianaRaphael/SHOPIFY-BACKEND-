from pydantic import BaseModel
from typing import TypeVar, Generic, List, Optional
from sqlalchemy.orm import Query

T = TypeVar("T")


class PageParams(BaseModel):
    page: int = 1
    size: int = 20

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


class PagedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    size: int
    pages: int


def paginate(query: Query, params: PageParams) -> dict:
    total = query.count()
    items = query.offset(params.offset).limit(params.size).all()
    pages = (total + params.size - 1) // params.size
    return {"items": items, "total": total, "page": params.page,
            "size": params.size, "pages": pages}
