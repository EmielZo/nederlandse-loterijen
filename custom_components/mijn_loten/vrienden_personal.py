"""Private VriendenLoterij checks using the official draw form."""
from datetime import date
import re

from aiohttp import web
from homeassistant.components.http import HomeAssistantView, KEY_HASS_USER

from . import vrienden
from .results import SourceFormatError

STORE_KEY = "mijn_loten.vrienden_iban"
DRAW_CODE = r"V_(?:MT_V20[0-9]{2}(?:0[1-9]|1[0-2])|ET_V20[0-9]{2}1[3-5])"
RESULT_URL = f"{vrienden.HOME}/public/rest/drawresults/winnings/VL"
_IBAN_FORMAT = r"NL[0-9]{2}[A-Z]{4}[0-9]{10}"


def normalize_iban(value):
    """Validate a Dutch IBAN before it can be saved or sent."""
    value = re.sub(r"\s+", "", value).upper()
    if not re.fullmatch(_IBAN_FORMAT, value):
        raise ValueError("Vul een geldig Nederlands IBAN in.")
    rearranged = value[4:] + value[:4]
    digits = "".join(str(ord(char) - 55) if char.isalpha() else char for char in rearranged)
    if int(digits) % 97 != 1:
        raise ValueError("Vul een geldig Nederlands IBAN in.")
    return value


def published_draws(html):
    """Read the real options offered by the public form."""
    selector = re.search(r'<select\b[^>]*\bid="drawcodeselector"[^>]*>(.*?)</select>', html, re.S)
    if not selector:
        raise SourceFormatError("De VriendenLoterij toont geen trekkingskeuze.")
    draws = {
        code: vrienden.clean(label)
        for code, label in re.findall(rf'<option\b[^>]*\bvalue="({DRAW_CODE})"[^>]*>(.*?)</option>',
                                      selector[1], re.S)
        if vrienden.clean(label)
    }
    if not draws:
        raise SourceFormatError("De VriendenLoterij toont geen ondersteunde trekkingen.")
    return draws


def _safe_title(title):
    if not isinstance(title, str):
        return ""
    text = vrienden.clean(title)
    possible_iban = re.search(r"\b[A-Z]{2}[\s-]*[0-9]{2}[\s-]*(?:[A-Z0-9][\s-]*){10,30}", text, re.I)
    return "" if possible_iban else text[:180]


def match_personal(data, code, label):
    """Keep prize titles rather than response keys or raw account data."""
    if not isinstance(data, dict):
        raise SourceFormatError("Onbekend antwoord van de persoonlijke uitslagchecker.")
    count = data.get("prizeCount")
    prizes = data.get("wonPrizes")
    enriched = data.get("enrichedData", [])
    if (type(count) is not int or count < 0 or not isinstance(prizes, list)
            or not isinstance(enriched, list)
            or any(not isinstance(item, dict) for item in prizes + enriched)):
        raise SourceFormatError("Onbekend antwoord van de persoonlijke uitslagchecker.")
    wins = [item for item in prizes if item.get("hasWon") is True]
    if (count == 0 and wins) or (count > 0 and not wins):
        raise SourceFormatError("De persoonlijke prijsgegevens zijn onvolledig.")
    titles = []
    for prize in wins:
        match = next((item for item in enriched if prize.get("contentId") and
                      prize["contentId"] == item.get("contentId")), {})
        title = _safe_title(match.get("prizeTitle") or match.get("title") or prize.get("description"))
        if title:
            titles.append(title)
    if count and not titles:
        titles = ["Prijs bevestigd. Bekijk de officiële uitslag voor de prijsdetails."]

    year, slot = int(code[-6:-2]), int(code[-2:])
    month = slot if slot <= 12 else {13: 3, 14: 8, 15: 11}[slot]
    draw_month = date(year, month, 1)
    result = vrienden.checked_result(code, f"Persoonlijk · {label}", "won" if count else "none",
                                      f"{vrienden.RESULTS}?drawCode={code}", titles)
    result["draw_month"] = draw_month.isoformat()
    result["prize_count"] = count
    return result


class VriendenPersonalView(HomeAssistantView):
    """Keep account inputs off Home Assistant's WebSocket message log."""

    url = "/api/mijn_loten/vrienden_personal"
    name = "api:mijn_loten:vrienden_personal"
    requires_auth = True

    @staticmethod
    def _response(data, status=200):
        return web.json_response(data, status=status, headers={"Cache-Control": "no-store"})

    async def get(self, request):
        if not request[KEY_HASS_USER].is_admin:
            return self._response({"message": "Deze instelling is voor beheerders."}, 403)
        if not (tracker := request.app["hass"].data.get("mijn_loten")):
            return self._response({"message": "Nederlandse Loterijen wordt nog geladen."}, 503)
        try:
            draws = await tracker.vrienden_personal_draws()
        except (ValueError, TimeoutError):
            draws = {}
        return self._response({"draws": draws, "accounts": tracker.vrienden_accounts()})

    async def post(self, request):
        if not request[KEY_HASS_USER].is_admin:
            return self._response({"message": "Deze instelling is voor beheerders."}, 403)
        if not (tracker := request.app["hass"].data.get("mijn_loten")):
            return self._response({"message": "Nederlandse Loterijen wordt nog geladen."}, 503)
        try:
            body = await request.json()
        except ValueError:
            return self._response({"message": "Ongeldige aanvraag."}, 400)
        if not isinstance(body, dict):
            return self._response({"message": "Ongeldige aanvraag."}, 400)
        action = body.get("action")
        account = body.get("account", "")
        if not isinstance(account, str) or len(account) > 60:
            return self._response({"message": "Kies een opgeslagen IBAN."}, 400)
        if action == "disable":
            try:
                await tracker.disable_vrienden_personal(account)
            except ValueError as err:
                return self._response({"message": str(err)}, 400)
            return self._response({"accounts": tracker.vrienden_accounts()})
        iban = body.get("iban", "")
        if action not in ("check", "enable") or not isinstance(iban, str) or len(iban) > 60:
            return self._response({"message": "Ongeldige aanvraag."}, 400)
        code = body.get("draw") if action == "check" else None
        if action == "check" and (not isinstance(code, str) or not re.fullmatch(DRAW_CODE, code)):
            return self._response({"message": "Kies een gepubliceerde trekking."}, 400)
        try:
            result, selected = await tracker.check_vrienden_personal(code, iban, account)
        except SourceFormatError:
            return self._response({"message": "Controle niet gelukt. Probeer het later opnieuw."}, 502)
        except ValueError as err:
            return self._response({"message": str(err)}, 400)
        return self._response({"accounts": tracker.vrienden_accounts(), "selected": selected, "result": result})
