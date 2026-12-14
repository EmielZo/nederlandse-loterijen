"""Optional entities for automations: jackpots, the next draw and one result per ticket.

Lot numbers, postcodes and IBANs stay in private storage. A ticket sensor shows only
the name given in the panel (or the last three characters of a Staatslot) and its result.
"""

from datetime import date

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.util import dt as dt_util

from .runtime import DOMAIN, JACKPOT_SOURCES, NAME, NL, SOURCES

STATUSES = ["waiting", "won", "postcode_win", "none", "review"]
_TICKET = "ticket_"


async def async_setup_entry(hass, entry, async_add_entities):
    tracker = entry.runtime_data
    prefix = f"{entry.entry_id}_{_TICKET}"
    known = {}

    registry = er.async_get(hass)
    for item in er.async_entries_for_config_entry(registry, entry.entry_id):
        if item.unique_id.startswith(prefix) and item.unique_id.removeprefix(prefix) not in tracker.data["tickets"]:
            registry.async_remove(item.entity_id)

    @callback
    def sync():
        tickets = tracker.data["tickets"]
        for ticket_id in tuple(known):
            if ticket_id not in tickets:
                entity = known.pop(ticket_id)
                if entity.entity_id and registry.async_get(entity.entity_id):
                    registry.async_remove(entity.entity_id)
        new = [TicketSensor(tracker, entry, ticket_id) for ticket_id in tickets if ticket_id not in known]
        known.update((entity.ticket_id, entity) for entity in new)
        if new:
            async_add_entities(new)

    async_add_entities([
        NextDrawSensor(tracker, entry),
        *(JackpotSensor(tracker, entry, product) for product in JACKPOT_SOURCES),
    ])
    sync()
    tracker.update_listeners.add(sync)
    entry.async_on_unload(lambda: tracker.update_listeners.discard(sync))


def _amount(label):
    """Turn the Dutch amount shown in the panel ("€ 7.900.000") into euros."""
    try:
        return float(label.replace("€", "").replace(".", "").replace(",", ".").strip())
    except (AttributeError, ValueError):
        return None


class _Base(SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, tracker, entry):
        self.tracker = tracker
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name=NAME, entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self):
        self.tracker.update_listeners.add(self._changed)
        self.async_on_remove(lambda: self.tracker.update_listeners.discard(self._changed))

    @callback
    def _changed(self):
        if self.hass and self.available:
            self.async_write_ha_state()


class JackpotSensor(_Base):
    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_native_unit_of_measurement = "EUR"
    _attr_suggested_display_precision = 0
    _attr_icon = "mdi:cash-multiple"

    def __init__(self, tracker, entry, product):
        super().__init__(tracker, entry)
        self.product = product
        self._attr_unique_id = f"{entry.entry_id}_jackpot_{product}"
        self._attr_name = f"Jackpot {SOURCES[product]}"

    def _jackpot(self):
        return self.tracker.current_jackpot(dt_util.now(NL), self.product)

    @property
    def native_value(self):
        jackpot = self._jackpot()
        return _amount(jackpot["amount"]) if jackpot else None

    @property
    def extra_state_attributes(self):
        jackpot = self._jackpot()
        return {"draw_date": jackpot["date"]} if jackpot else {}


class NextDrawSensor(_Base):
    _attr_device_class = SensorDeviceClass.DATE
    _attr_icon = "mdi:calendar-clock"
    _attr_name = "Volgende trekking"

    def __init__(self, tracker, entry):
        super().__init__(tracker, entry)
        self._attr_unique_id = f"{entry.entry_id}_next_draw"

    def _waiting(self):
        rows = []
        for ticket in self.tracker.data["tickets"].values():
            result = ticket.get("result") or {}
            if result.get("status") != "waiting" or not ticket.get("active", True):
                continue
            try:
                rows.append((date.fromisoformat(result["period"]), ticket["product"]))
            except (KeyError, TypeError, ValueError):
                continue
        return sorted(rows)

    @property
    def native_value(self):
        rows = self._waiting()
        return rows[0][0] if rows else None

    @property
    def extra_state_attributes(self):
        rows = self._waiting()
        if not rows:
            return {"tickets": 0}
        first = rows[0][0]
        return {
            "tickets": sum(day == first for day, _ in rows),
            "products": sorted({SOURCES[product] for day, product in rows if day == first}),
        }


class TicketSensor(_Base):
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATUSES
    _attr_translation_key = "ticket"
    _attr_icon = "mdi:ticket-confirmation-outline"

    def __init__(self, tracker, entry, ticket_id):
        super().__init__(tracker, entry)
        self.ticket_id = ticket_id
        self._attr_unique_id = f"{entry.entry_id}_{_TICKET}{ticket_id}"
        ticket = tracker.data["tickets"][ticket_id]
        product = SOURCES[ticket["product"]]
        if ticket.get("name"):
            self._attr_name = f"{product} {ticket['name']}"
        elif ticket["product"] == "staats":
            self._attr_name = f"{product} lot {ticket['number'][-3:]}"
        else:
            self._attr_name = f"{product} {ticket_id[:4]}"

    @property
    def _ticket(self):
        return self.tracker.data["tickets"].get(self.ticket_id)

    @property
    def available(self):
        return self._ticket is not None

    @property
    def native_value(self):
        status = ((self._ticket or {}).get("result") or {}).get("status")
        return status if status in STATUSES else None

    @property
    def extra_state_attributes(self):
        ticket = self._ticket or {}
        result = ticket.get("result") or {}
        return {
            "product": SOURCES.get(ticket.get("product")),
            "draw": result.get("label"),
            "draw_date": result.get("period") or None,
            "details": result.get("details", []),
            "url": result.get("url"),
        }
