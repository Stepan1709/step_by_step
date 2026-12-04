"""Временное хранилище курсов в памяти процесса.

Заменяется настоящей базой данных в главе 3. Данные пропадают при каждом
перезапуске приложения.
"""

import itertools
from typing import Any

# «Таблица» курсов: ключ это id курса, значение это словарь с его полями.
courses_db: dict[int, dict[str, Any]] = {}

# Генератор автоинкрементных id: next(course_id_counter) даёт 1, 2, 3, ...
course_id_counter = itertools.count(1)
