"""Nederlandse Loterijen for Home Assistant."""

from pathlib import Path

import voluptuous as vol
from homeassistant.components import frontend, panel_custom, websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.core import callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store

from .results import POSTCODE_DRAW_CODES, STAATS_GROUPS
from .runtime import DOMAIN, INTERVAL, LEGACY_PANEL, NAME, PANEL, SOURCES, LotteryTracker

from .vrienden_personal import STORE_KEY, VriendenPersonalView

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

CARD_URL = "/mijn_loten_static/mijn-loten-card.js"
CARD_MODULE = f"{CARD_URL}?v=0.14.1-2"
PLATFORMS = [Platform.SENSOR]


async def async_setup(hass, config):
    """Serve the frontend and register the admin-only commands once."""
    assets = Path(__file__).parent / "frontend"
    await hass.http.async_register_static_paths([StaticPathConfig("/mijn_loten_static", str(assets), False)])
    hass.http.register_view(VriendenPersonalView)
    for command in (_state, _add, _postcode_draws, _remove, _settings, _visibility, _refresh, _celebrations):
        websocket_api.async_register_command(hass, command)
    return True


async def async_setup_entry(hass, entry):
    tracker = LotteryTracker(hass, entry)
    await tracker.load()
    entry.runtime_data = tracker
    hass.data[DOMAIN] = tracker
    frontend.add_extra_js_url(hass, CARD_MODULE)
    await panel_custom.async_register_panel(
        hass, frontend_url_path=PANEL, webcomponent_name="mijn-loten-panel",
        sidebar_title=NAME, sidebar_icon="mdi:ticket-confirmation-outline",
        module_url=CARD_MODULE, require_admin=True, config_panel_domain=DOMAIN,
    )
    await panel_custom.async_register_panel(
        hass, frontend_url_path=LEGACY_PANEL, webcomponent_name="mijn-loten-panel",
        module_url=CARD_MODULE, require_admin=True,
    )
    if entry.title == "Mijn Loten":
        hass.config_entries.async_update_entry(entry, title=NAME)

    async def refresh(_now=None):
        await tracker.refresh()

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(async_track_time_interval(hass, refresh, INTERVAL))
    entry.async_create_background_task(hass, refresh(), "mijn_loten_startup")
    return True


async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    frontend.async_remove_panel(hass, PANEL)
    frontend.async_remove_panel(hass, LEGACY_PANEL)
    frontend.remove_extra_js_url(hass, CARD_MODULE)
    hass.data.pop(DOMAIN, None)
    return True


async def async_remove_entry(hass, entry):
    await Store(hass, 1, DOMAIN, private=True).async_remove()
    await Store(hass, 1, STORE_KEY, private=True).async_remove()


def _tracker(hass, connection, msg):
    tracker = hass.data.get(DOMAIN)
    if tracker is None:
        connection.send_error(msg["id"], "not_loaded", "Voeg de integratie Nederlandse Loterijen eerst toe.")
    return tracker


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/state"})
@websocket_api.require_admin
@websocket_api.async_response
async def _state(hass, connection, msg):
    if tracker := _tracker(hass, connection, msg):
        connection.send_result(msg["id"], tracker.snapshot())


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/add",
    vol.Required("product"): vol.In(tuple(SOURCES)),
    vol.Optional("number"): vol.All(str, vol.Length(min=1, max=20)),
    vol.Optional("numbers"): vol.All([vol.All(str, vol.Length(min=1, max=20))], vol.Length(max=100)),
    vol.Optional("lot_type"): vol.In(("single", *STAATS_GROUPS)),
    vol.Optional("draw_kind"): vol.In(tuple(POSTCODE_DRAW_CODES)),
    vol.Optional("name"): vol.All(str, vol.Length(max=50)),
    vol.Optional("draw_date"): vol.All(str, vol.Length(max=10)),
    vol.Optional("fraction"): vol.In(("whole", "ONE_FIFTH", "HALF")),
    vol.Optional("xl"): bool,
    vol.Optional("through"): vol.All(str, vol.Length(max=10)),
    vol.Optional("play_mode"): vol.In(("single", "range", "subscription")),
    vol.Optional("weekdays"): vol.All([vol.In(tuple(range(7)))], vol.Length(max=7)),
    vol.Optional("game_lines"): vol.All([{
        vol.Required("numbers"): vol.All([int], vol.Length(min=1, max=10)),
        vol.Optional("xl"): bool,
        vol.Optional("variant"): vol.In(("regular", "four", "five")),
        vol.Optional("lotto_draw"): vol.In(("first", "both", "second")),
        vol.Optional("stake"): int,
        vol.Optional("bonus"): bool,
    }], vol.Length(min=1, max=30)),
    vol.Optional("euro_numbers"): vol.All([int], vol.Length(min=5, max=5)),
    vol.Optional("euro_bonus"): vol.All([int], vol.Length(min=2, max=2)),
    vol.Optional("vrienden_kind"): vol.In(("lot", "bingo")),
    vol.Optional("vrienden_extras"): vol.All([vol.In(("pasen", "herfst", "kerst"))], vol.Length(max=3)),
    vol.Optional("vrienden_bingo"): vol.All([int], vol.Length(min=15, max=15)),
    vol.Optional("euro_kind"): vol.In(("lines", "poule")),
    vol.Optional("euro_poule_codes"): vol.All([vol.All(str, vol.Length(min=1, max=20))], vol.Length(min=1, max=30)),
    vol.Optional("euro_dates"): vol.All([vol.All(str, vol.Length(max=10))], vol.Length(min=1, max=24)),
    vol.Optional("euro_lines"): vol.All([{
        vol.Required("euro_numbers"): vol.All([int], vol.Length(min=5, max=5)),
        vol.Required("euro_bonus"): vol.All([int], vol.Length(min=2, max=2)),
    }], vol.Length(min=1, max=100)),
})
@websocket_api.require_admin
@websocket_api.async_response
async def _add(hass, connection, msg):
    if tracker := _tracker(hass, connection, msg):
        try:
            await tracker.add(msg)
        except ValueError as err:
            connection.send_error(msg["id"], "invalid_ticket", str(err))
            return
        connection.send_result(msg["id"], tracker.snapshot())
        tracker.async_updated()
        tracker.entry.async_create_background_task(hass, tracker.refresh(), "mijn_loten_added")


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/postcode_draws",
    vol.Required("number"): vol.All(str, vol.Length(min=1, max=20)),
    vol.Required("draw_kinds"): vol.All([vol.In(tuple(POSTCODE_DRAW_CODES))], vol.Length(max=4)),
    vol.Optional("name", default=""): vol.All(str, vol.Length(max=50)),
    vol.Optional("replace", default=False): bool,
})
@websocket_api.require_admin
@websocket_api.async_response
async def _postcode_draws(hass, connection, msg):
    if tracker := _tracker(hass, connection, msg):
        try:
            await tracker.set_postcode_draws(
                msg["number"], msg["name"], msg["draw_kinds"], replace=msg["replace"],
            )
        except ValueError as err:
            connection.send_error(msg["id"], "invalid_ticket", str(err))
            return
        connection.send_result(msg["id"], tracker.snapshot())
        tracker.async_updated()
        tracker.entry.async_create_background_task(hass, tracker.refresh(), "mijn_loten_postcode_draws")


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/remove",
    vol.Required("ticket_id"): str,
})
@websocket_api.require_admin
@websocket_api.async_response
async def _remove(hass, connection, msg):
    if tracker := _tracker(hass, connection, msg):
        try:
            await tracker.remove(msg["ticket_id"])
        except ValueError as err:
            connection.send_error(msg["id"], "invalid_ticket", str(err))
            return
        connection.send_result(msg["id"], tracker.snapshot())
        tracker.async_updated()


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/settings",
    vol.Exclusive("target", "notification_targets"): str,
    vol.Exclusive("targets", "notification_targets"): [str],
    vol.Required("mode"): vol.In(("off", "all", "wins")),
    vol.Optional("overlay"): bool,
    vol.Optional("sound"): bool,
    vol.Optional("products"): vol.All([vol.In(tuple(SOURCES))], vol.Length(max=len(SOURCES))),
})
@websocket_api.require_admin
@websocket_api.async_response
async def _settings(hass, connection, msg):
    if tracker := _tracker(hass, connection, msg):
        try:
            await tracker.configure(
                msg.get("targets", [msg["target"]] if msg.get("target") else []),
                msg["mode"], overlay=msg.get("overlay"), sound=msg.get("sound"),
                products=msg.get("products"),
            )
        except ValueError as err:
            connection.send_error(msg["id"], "invalid_target", str(err))
            return
        connection.send_result(msg["id"], tracker.snapshot())


@websocket_api.websocket_command({
    vol.Required("type"): f"{DOMAIN}/visibility",
    vol.Required("products"): vol.All([vol.In(tuple(SOURCES))], vol.Length(min=1, max=len(SOURCES))),
})
@websocket_api.require_admin
@websocket_api.async_response
async def _visibility(hass, connection, msg):
    if tracker := _tracker(hass, connection, msg):
        await tracker.set_visible_products(msg["products"])
        connection.send_result(msg["id"], tracker.snapshot())


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/refresh"})
@websocket_api.require_admin
@websocket_api.async_response
async def _refresh(hass, connection, msg):
    if tracker := _tracker(hass, connection, msg):
        await tracker.refresh(force=True)
        connection.send_result(msg["id"], tracker.snapshot())


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/celebrations"})
@websocket_api.require_admin
@callback
def _celebrations(hass, connection, msg):
    """Send new winning results only to signed-in dashboard administrators."""
    if tracker := _tracker(hass, connection, msg):
        def send(celebration):
            connection.send_event(msg["id"], celebration)

        tracker.celebration_listeners.add(send)
        connection.subscriptions[msg["id"]] = lambda: tracker.celebration_listeners.discard(send)
        connection.send_result(msg["id"])
