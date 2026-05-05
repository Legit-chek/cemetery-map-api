from sqlalchemy.orm import Query


DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


def normalize_page(page: int) -> int:
    return page if page > 0 else 1


def normalize_page_size(page_size: int) -> int:
    if page_size <= 0:
        return DEFAULT_PAGE_SIZE
    return min(page_size, MAX_PAGE_SIZE)


def paginate(query: Query, page: int, page_size: int) -> tuple[list, int, int, int]:
    page = normalize_page(page)
    page_size = normalize_page_size(page_size)
    total = query.order_by(None).count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return items, total, page, page_size
