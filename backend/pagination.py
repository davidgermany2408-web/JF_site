"""
Утилиты для пагинации
"""
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Query
from sqlalchemy import desc


class CursorPagination:
    """
    Курсорная пагинация для больших наборов данных
    Более эффективна чем offset/limit для больших таблиц
    """
    
    @staticmethod
    def paginate_query(
        query: Query,
        cursor: Optional[str] = None,
        limit: int = 20,
        order_by_field=None,
        reverse: bool = False
    ) -> Dict[str, Any]:
        """
        Пагинация запроса с курсором
        
        Args:
            query: SQLAlchemy query
            cursor: Курсор для следующей страницы (обычно ID последнего элемента)
            limit: Количество элементов на странице
            order_by_field: Поле для сортировки (по умолчанию primary key)
            reverse: Обратная сортировка
        
        Returns:
            Dict с результатами и курсором для следующей страницы
        """
        # Применяем курсор если есть
        if cursor:
            if reverse:
                query = query.filter(order_by_field < cursor)
            else:
                query = query.filter(order_by_field > cursor)
        
        # Сортировка
        if order_by_field:
            if reverse:
                query = query.order_by(desc(order_by_field))
            else:
                query = query.order_by(order_by_field)
        
        # Получаем на 1 элемент больше для проверки наличия следующей страницы
        items = query.limit(limit + 1).all()
        
        has_next = len(items) > limit
        if has_next:
            items = items[:limit]
        
        # Генерируем курсор для следующей страницы
        next_cursor = None
        if has_next and items:
            last_item = items[-1]
            if order_by_field:
                next_cursor = str(getattr(last_item, order_by_field.key))
            else:
                next_cursor = str(last_item.id)
        
        return {
            "items": items,
            "next_cursor": next_cursor,
            "has_next": has_next,
            "count": len(items)
        }

Утилиты для пагинации
"""
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Query
from sqlalchemy import desc


class CursorPagination:
    """
    Курсорная пагинация для больших наборов данных
    Более эффективна чем offset/limit для больших таблиц
    """
    
    @staticmethod
    def paginate_query(
        query: Query,
        cursor: Optional[str] = None,
        limit: int = 20,
        order_by_field=None,
        reverse: bool = False
    ) -> Dict[str, Any]:
        """
        Пагинация запроса с курсором
        
        Args:
            query: SQLAlchemy query
            cursor: Курсор для следующей страницы (обычно ID последнего элемента)
            limit: Количество элементов на странице
            order_by_field: Поле для сортировки (по умолчанию primary key)
            reverse: Обратная сортировка
        
        Returns:
            Dict с результатами и курсором для следующей страницы
        """
        # Применяем курсор если есть
        if cursor:
            if reverse:
                query = query.filter(order_by_field < cursor)
            else:
                query = query.filter(order_by_field > cursor)
        
        # Сортировка
        if order_by_field:
            if reverse:
                query = query.order_by(desc(order_by_field))
            else:
                query = query.order_by(order_by_field)
        
        # Получаем на 1 элемент больше для проверки наличия следующей страницы
        items = query.limit(limit + 1).all()
        
        has_next = len(items) > limit
        if has_next:
            items = items[:limit]
        
        # Генерируем курсор для следующей страницы
        next_cursor = None
        if has_next and items:
            last_item = items[-1]
            if order_by_field:
                next_cursor = str(getattr(last_item, order_by_field.key))
            else:
                next_cursor = str(last_item.id)
        
        return {
            "items": items,
            "next_cursor": next_cursor,
            "has_next": has_next,
            "count": len(items)
        }

