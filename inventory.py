"""Бизнес-логика магазина «Третий ход»."""


class BusinessError(Exception):
    """Отказ по правилам магазина. code попадает в поле detail ответа."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class Shop:
    """Хранит остатки и резервы, применяет правила резервирования."""

    def __init__(self, stock: dict[str, int]) -> None:
        self._available = dict(stock)
        self._active: dict[str, tuple[str, int]] = {}  # id -> (sku, quantity)
        self._used_ids: set[str] = set()

    def reserve(self, reservation_id: str, sku: str, quantity: int) -> None:
        # Порядок проверок задан в условии, менять его нельзя.
        if reservation_id in self._used_ids:
            raise BusinessError("duplicate_id")
        if sku not in self._available:
            raise BusinessError("unknown_sku")
        if quantity < 1:
            raise BusinessError("invalid_quantity")
        if quantity > self._available[sku]:
            raise BusinessError("insufficient_stock")

        self._available[sku] -= quantity
        self._active[reservation_id] = (sku, quantity)
        self._used_ids.add(reservation_id)

    def cancel(self, reservation_id: str) -> None:
        if reservation_id not in self._active:
            raise BusinessError("not_active")

        sku, quantity = self._active.pop(reservation_id)
        self._available[sku] += quantity

    def state(self) -> dict:
        return {
            "available": dict(self._available),
            "active_ids": sorted(self._active),
        }
