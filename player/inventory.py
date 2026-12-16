"""Player inventory - stores collected number blocks."""
from uuid import uuid4

from settings import INVENTORY_MAX


class InventoryItem:
    """A single item in the inventory."""

    def __init__(self, value, tier=1, uid=None):
        self.value = value
        self.tier = tier
        self.uid = uid or uuid4().hex  # tells equal stones apart

    def __repr__(self):
        return f"Block({self.value})"


class Inventory:
    """Holds collected number blocks."""

    def __init__(self):
        self.items = []

    def add(self, value, tier=1, uid=None):
        if len(self.items) >= INVENTORY_MAX:
            return False
        self.items.append(InventoryItem(value, tier, uid))
        return True

    def remove(self, index):
        if 0 <= index < len(self.items):
            return self.items.pop(index)
        return None

    def is_full(self):
        return len(self.items) >= INVENTORY_MAX

    def count(self):
        return len(self.items)

    def clear(self):
        self.items.clear()

    def serialize(self):
        return [{"id": item.uid, "value": item.value, "tier": item.tier}
                for item in self.items]

    def deserialize(self, data):
        self.items = [InventoryItem(int(d["value"]), int(d["tier"]), d.get("id"))
                      for d in data]
