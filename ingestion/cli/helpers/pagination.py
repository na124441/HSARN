# ingestion/hsarn/cli/helpers/pagination.py

from typing import Iterable, TypeVar, Iterator

T = TypeVar("T")

def paginate(items: Iterable[T], limit: int = 100, offset: int = 0) -> Iterator[T]:
    """
    Paginate an iterable of items.

    :param items: Iterable to paginate
    :param limit: Max items per page
    :param offset: Starting index
    :return: Iterator over paginated items
    """
    # Convert to list if not already indexable
    if not hasattr(items, '__getitem__'):
        items = list(items)
    start = offset
    end = offset + limit
    return iter(items[start:end])
