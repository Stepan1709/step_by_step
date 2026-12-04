"""Общие зависимости API, которые переиспользуются в разных ручках."""

from typing import Annotated

from fastapi import Depends, Query


class Pagination:
    """Параметры постраничного вывода из query-строки: ?page=2&per_page=20."""

    def __init__(
        self,
        page: Annotated[int, Query(ge=1, description="Номер страницы")] = 1,
        per_page: Annotated[
            int, Query(ge=1, le=100, description="Элементов на странице")
        ] = 10,
    ):
        self.page = page
        self.per_page = per_page

    @property
    def offset(self) -> int:
        """Сколько элементов пропустить с начала списка."""
        return (self.page - 1) * self.per_page


PaginationDep = Annotated[Pagination, Depends()]
