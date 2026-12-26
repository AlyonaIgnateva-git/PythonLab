# Лабораторная «Три бизнеса, один релиз»

**Вариант 1. «Последняя коробка»** — сервис резервирования товара в магазине «Третий ход».

## Установка

Нужен Python 3.12.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements-dev.txt
```

## Запуск

```bash
python -m uvicorn app:app
```

Сервис доступен на http://127.0.0.1:8000, документация — на http://127.0.0.1:8000/docs.

Начальные данные берутся из `examples/config.json`. Другой файл можно передать так:

```bash
APP_CONFIG=path/to/config.json python -m uvicorn app:app                      # Linux, macOS
$env:APP_CONFIG="path\to\config.json"; python -m uvicorn app:app              # PowerShell
```

## Демонстрационный сценарий

Выполняется на только что запущенном сервере (bash или Git Bash).

1. Зарезервировать все пять единиц. Ответ `201 {"id":"r1"}`.

```bash
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r1","sku":"A","quantity":5}'
```

2. Попробовать взять ещё одну. Ответ `409 {"detail":"insufficient_stock"}`.

```bash
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r2","sku":"A","quantity":1}'
```

3. Отменить первый резерв. Ответ `204` без тела.

```bash
curl -i -X DELETE http://127.0.0.1:8000/reservations/r1
```

4. Повторить запрос `r2`. Ответ `201 {"id":"r2"}`.

```bash
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r2","sku":"A","quantity":1}'
```

5. Проверить состояние. Ответ `200 {"available":{"A":4},"active_ids":["r2"]}`.

```bash
curl -i http://127.0.0.1:8000/state
```

## Проверки

```bash
python -m pytest -q
ruff check .
```

## GitHub Actions

Оба запуска из одного Pull Request:

- Запуск с ошибкой: ВСТАВИТЬ_ССЫЛКУ
- Запуск после исправления: ВСТАВИТЬ_ССЫЛКУ
