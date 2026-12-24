# Nederlandse Loterijen

Een onafhankelijke integratie voor Home Assistant.

Gemaakt door [Emiel Zo](https://github.com/EmielZo), met hulp van ChatGPT.

Volg Staatsloterij, Postcode Loterij, Eurojackpot, Lotto, Lucky Day, Miljoenenspel en VriendenLoterij in Home Assistant. Nederlandse Loterijen controleert openbare trekkingsuitslagen en kan een melding sturen naar de Home Assistant-app. Als je erop tikt, opent Home Assistant de bijbehorende trekking met de prijsdetails en een link naar de officiële uitslag.

**Nieuw in v0.14.3** · Je kunt meer dan 30 loten en postcodes bewaren. Er is geen vaste bovengrens meer voor het aantal invoeren, losse lotnummers of speelrijen. De omvang van een Straat of Boulevard blijft gelijk. Bestaande loten en uitslagen blijven bewaard. Werk de integratie bij, herstart Home Assistant en vernieuw de pagina. [Lees de versienotities](docs/release-v0.14.3.md).

Met **Lees screenshot** vult de kaart leesbare lotnummers, speelrijen of een Bingokaart voor je in. Controleer de voorgestelde gegevens en sla daarna je lot op.

[Bekijk de controletijden per loterij en wanneer je een melding krijgt](docs/uitslagcontrole.md).

![Overzicht van zeven loterijen met fictieve lotgegevens en voorbeeldbedragen](docs/screenshots/01-overzicht.png)

[Bekijk alle screenshots](docs/screenshots/README.md).

<!-- ha-marketplace:exclude-start -->
## Installatie

**Vereist Home Assistant 2026.1 of nieuwer.** Voor pushmeldingen heb je de Home Assistant-app op iOS of Android nodig.

### Via de catalogus

1. Open **HACS** en zoek op **Nederlandse Loterijen**. Ga in Home Assistant 2026.11 of nieuwer naar **Instellingen → Marketplace** en zoek daar op dezelfde naam.
2. Installeer **Nederlandse Loterijen**. Herstart Home Assistant als het systeem daarom vraagt.
3. Ga naar **Instellingen → Apparaten & diensten → Integratie toevoegen** en kies **Nederlandse Loterijen**.
4. Open **Nederlandse Loterijen** in het zijmenu. De pagina staat op `/nederlandse-loterijen`. Oude links naar `/mijn-loten` worden doorgestuurd.

### Via een aangepaste repository

Verschijnt **Nederlandse Loterijen** niet in de zoekresultaten? Open **Aangepaste repositories** via het menu in HACS of Marketplace en voeg `https://github.com/EmielZo/nederlandse-loterijen` toe als **Integratie**. Zoek opnieuw en ga verder bij stap 2 hierboven.

[![Open deze integratie in Home Assistant](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=EmielZo&repository=nederlandse-loterijen&category=integration)

Je kunt ook handmatig installeren. Kopieer de map `custom_components/mijn_loten` uit deze download naar `custom_components` in je Home Assistant-configuratiemap. Herstart Home Assistant en volg stap 3 en 4 hierboven.
<!-- ha-marketplace:exclude-end -->

### Op je eigen dashboard

Het zijmenu werkt na het toevoegen van de integratie. Gebruik het plusje bij de loterij om het invoervenster voor die loterij te openen. Vernieuw Home Assistant zodat de dashboardmelding geladen kan worden. Voor een extra kaart op je eigen dashboard voeg je bij **Instellingen → Dashboards → ⋮ → Bronnen** deze bron toe als **JavaScript-module**.

```text
/mijn_loten_static/mijn-loten-card.js?v=0.14.3
```

Open daarna een dashboard in de bewerkmodus en kies de kaart **Nederlandse Loterijen**. Je kunt ook deze YAML gebruiken.

```yaml
type: custom:mijn-loten-card
```

Zowel het zijmenu als de kaart met lotgegevens is voor beheerders in Home Assistant. De melding opent altijd het zijmenu, ook als je de kaart op een ander dashboard hebt gezet.

## Gebruik

Kies bovenaan **Loterijen kiezen** om te bepalen welke kaarten in het overzicht staan. Nederlandse Loterijen blijft alle opgeslagen loten controleren. Bij **Weergave → Prijs tonen in het overzicht** kies je per Home Assistant-profiel of de prijs al op de gesloten uitslagregel staat.

- **Staatsloterij** · Bovenaan de kaart staat de actuele jackpot met de trekkingsdatum. Home Assistant vernieuwt het bedrag automatisch ongeveer elk uur en controleert ongeveer elke tien minuten zolang de nieuwe jackpotstand nog ontbreekt. Kies een heel lot, een 1/5 lot of een half Oudejaarslot. Voor een Straatje, Straat, Boulevardje of Boulevard plak je alle 10 of 100 volledige lotnummers in één keer, één per regel. Nederlandse Loterijen past het lotdeel van de bundel toe en toont de prijzen per lotnummer. Kies per invoer de trekkingsdatum uit de lijst en geef eventuele XL-deelname op. De lijst volgt het vaste schema van twaalf maandtrekkingen en vier speciale trekkingen, met komende trekkingen bovenaan. Gebruik **Kopieer en open lotchecker** om een nummer te kopiëren en naar het eerste invulvak van de officiële lotchecker te gaan. Plak het nummer daar en kies je lotdeel en eventuele XL-deelname. Officiële lotsoorten staan beschreven bij de [Staatsloterij](https://staatsloterij.nederlandseloterij.nl/veelgestelde-vragen/wat-kost-een-staatslot).
- **Postcode Loterij** · Vul de vier cijfers en twee letters van je deelname in. **Maandtrekking** is altijd beschikbaar. De **13e trekking**, **14e trekking** en **Bonustrekking** worden zeven dagen voor de bevestigde trekkingsdatum beschikbaar, met de datum onder de naam. Via **Trekkingen wijzigen** pas je de zichtbare vinkjes aan bij dezelfde postcode. Eerder opgeslagen vinkjes blijven bij het wijzigen zichtbaar, ook buiten de aankondigingsperiode. Onder **Eerdere uitslagen** vind je per opgeslagen postcode de gepubliceerde maand- en extra trekkingen van het huidige loterijjaar. Nederlandse Loterijen vult dit overzicht automatisch aan met de trekkingsdatum en eventuele prijzen uit de openbare uitslagzoeker. De vinkjes bepalen voor welke trekkingen je nieuwe meldingen krijgt. De terugblik stuurt geen meldingen over oude trekkingen. Nederlandse Loterijen leest alleen openbare uitslagen uit de officiële uitslagenzoeker. Deelname of activatie regel je bij de Postcode Loterij. Zie de [trekkingsdata](https://www.postcodeloterij.nl/hoe-werkt-het/trekkingsdata) en de [Bonustrekking](https://www.postcodeloterij.nl/bonustrekking). De bevestigde data voor loterijjaar 2027 staan erin, inclusief de decembertrekking en de 14e trekking op 1 januari 2028. Voor de Bonustrekking van 2027 verschijnt een datum zodra die officieel is bevestigd en in een update is opgenomen.
- **Eurojackpot** · Bovenaan de kaart staat de verwachte jackpot met de datum van de volgende trekking. Home Assistant vernieuwt deze stand automatisch ongeveer elk uur en controleert ongeveer elke tien minuten zolang de nieuwe stand nog ontbreekt. Voer per speelrij vijf getallen van 1 t/m 50 en twee bonusgetallen van 1 t/m 12 in. Voeg alle gespeelde rijen toe en kies één of meerdere dinsdag- of vrijdagtrekkingen. Sommige deelnamebewijzen bevatten meerdere speelrijen en trekkingsdatums. Speel je doorlopend met dezelfde nummers? Kies **Doorlopend meespelen**, **Dinsdag en vrijdag** of één vaste weekdag, en de eerste trekking die je wilt volgen. De integratie controleert daarna elke gekozen speeldag automatisch met dezelfde rijen. Voor **Poulespel** plak je één of meer Poulespel-nummers in het invoerveld. Gebruik aparte regels, spaties, komma’s of puntkomma’s tussen de nummers. De [officiële Poulespel-zoeker](https://eurojackpot.nederlandseloterij.nl/poulespel) geeft de trekkingsdatum, aandelen en eventuele nettowinst terug. Eerdere trekkingen zijn tot vier weken terug selecteerbaar. Op de dag van de volgende Eurojackpot-trekking schuiven de loten van de vorige trekking naar **Eerdere Eurojackpot-uitslagen**. Daar staan ze per trekkingsdatum bij elkaar. Zet **Prijs tonen in het overzicht** aan om het totaal per trekking te zien. Nettoprijzen van het Poulespel en brutoprijzen uit het reguliere prijzenschema staan apart. Nederlandse Loterijen controleert vanaf 22.00 uur Nederlandse tijd en toont de prijs uit het [officiële prijzenschema](https://eurojackpot.nederlandseloterij.nl/uitslag).
- **Mobiele meldingen** · Vink onder **Apparaten voor pushmeldingen** één of meerdere telefoons of tablets aan en klik op **Opslaan**. Met **Bij prijs én bij geen prijs** krijgt elk aangevinkt apparaat één melding per nieuwe gecontroleerde trekking. Je kunt ook **Alleen bij prijs** kiezen. Een eerste postcodecontrole toont de laatst gepubliceerde maand op je kaart. Daarna kan de integratie meldingen sturen voor nieuwe maandtrekkingen. Historische Staatsloten leveren geen pushmelding op. Oudere meldingen openen de bijbehorende trekking zolang de uitslag in het archief staat.
- **Melding op beginscherm** · Zet de overlay met loterijlogo, vuurwerk en een knop naar de trekking aan onder **Meldingen**. **Kort belletje bij prijs** is een aparte keuze en speelt drie oplopende tonen af. Deze twee opties gelden op een zichtbaar Home Assistant-dashboard en staan standaard uit. Met **Prijs tonen in het overzicht** aan verschijnt ook het bekende totaalbedrag in de prijsmelding. Bij prijzen zonder vastgesteld bedrag toont de melding de beschikbare prijsinformatie. **Bekijk je uitslag** sluit de popup en opent de trekking. Klik daarna op **Terug naar Nederlandse Loterijen** om je gewone overzicht te openen. Kies **Test op dit scherm** voor het prijsvoorbeeld op je huidige scherm. Met **Stuur testmelding** krijgen alle aangevinkte, beschikbare apparaten een pushmelding. Tik daarop om het prijsvoorbeeld op dat apparaat te openen. Als het belletje aan staat, kun je het daar met **Speel belletje af** proberen.
- **Uitslagen controleren** · De [bijlage Uitslagcontrole](docs/uitslagcontrole.md) toont het ritme en het starttijdstip per loterij. De knop rechtsboven vraagt een handmatige controle aan.

- **Lotto** · Voer meerdere speelrijen in, inclusief Lotto XL en de winkelvariant Lotto 4/5 met vier of vijf getallen en een eigen inleg. Kies bij Super Zaterdag per rij de trekkingen die op je deelnamebewijs staan. Kies één datum, een reeks of een doorlopend abonnement. De kaart toont de actuele Lotto-jackpot. De controle begint op zaterdag vanaf 21.00 uur. Bij gedeelde jackpots, afwijkende uitbetalingen en de gele bal verwijst de kaart naar de officiële lotchecker voor het persoonlijke bedrag. [Uitslagen](https://lotto.nederlandseloterij.nl/trekkingsuitslag)
- **Lucky Day** · Voeg één of meer loten toe met elk 1 t/m 10 getallen, € 1,50 t/m € 22,50 inleg in stappen van € 1,50 en optioneel het Bonusspel tot € 4,50 inleg. Kies één datum, een reeks of vaste weekdagen voor een abonnement. De controle begint dagelijks om 19.00 uur en telt ook gratis loten en prijzen zonder treffers mee. Bij de hoogste prijsklassen kan het persoonlijke bedrag afwijken van het prijzenschema. Controleer gewonnen gratis deelnames bij Lucky Day en voer de getallen van dat deelnamebewijs in. [Uitslagen](https://luckyday.nederlandseloterij.nl/uitslag)
- **Miljoenenspel** · Plak meerdere lotnummers van vijf cijfers en één letter. Kies één zaterdag, een reeks of een doorlopend abonnement waarbij je dezelfde lotnummers hebt. De controle begint zaterdag om 21.30 uur en toont per lot de weekprijs, hoofdprijs of letterprijs. [Uitslagen](https://miljoenenspel.nederlandseloterij.nl/trekkingsuitslag)

Eerdere resultaten staan op trekkingsdatum en worden tot 365 dagen terug opgehaald voor de opgeslagen speelperiode. Lange periodes worden in delen bijgewerkt. Zet via **Loterijen kiezen** de spellen aan die je wilt zien. Tijdelijke acties met persoonlijke uitslagen kun je controleren in de officiële omgeving. Recente uitslagen blijven op de trekkings- of publicatiedag en de drie daaropvolgende dagen in het overzicht. Onder **Eerdere uitslagen** kun je daarna per trekking de prijs of uitslag openen.

### Speelrijen uit een screenshot

Kies bij **Lotto** of **Eurojackpot** de knop **Lees screenshot**. Gebruik een scherp PNG-, JPEG- of WebP-screenshot met de gewone speelrijen zichtbaar. Nederlandse Loterijen vult de herkende getallen in het formulier. Open desgewenst het voorbeeld van je screenshot en controleer elke speelrij. Kies zelf de trekkingsdatums en de opties voor Lotto XL of Super Zaterdag. Sla daarna je deelname op met de gebruikelijke knop. Voor Lotto 4/5 blijft de handmatige invoer beschikbaar. Kies bij Eurojackpot eerst **Poulespel** om een screenshot met één of meer Poulespel-nummers uit te lezen. Controleer de ingevulde nummers voordat je ze bewaart.

Bij **Staatsloterij** werkt de import voor losse loten en bundels. Kies bij een bundel eerst de juiste soort, zoals Straatje of Boulevardje. Met meerdere screenshots kun je de lijst aanvullen. Bij **Miljoenenspel** worden de cijfers en eindletters ingevuld. Bij **Lucky Day** worden de getallen per speelrij ingevuld. Nederlandse Loterijen stelt bij Staatsloterij de trekkingsdatum, het lotdeel en XL voor als die duidelijk leesbaar zijn. Bij Lucky Day doet het dat voor de inleg en het Bonusspel per speelrij. Controleer de voorstellen en vul ontbrekende velden zelf in.

Home Assistant levert de OCR-bestanden mee. De browser leest de afbeelding op het apparaat waarop je Nederlandse Loterijen opent. Het screenshot en de ruwe OCR-tekst worden nergens opgeslagen of doorgestuurd. Bij een onduidelijke of afwijkende layout helpt het om het screenshot eerst bij te snijden. De licenties van de meegeleverde OCR-bestanden staan in `frontend/ocr/THIRD-PARTY-NOTICES.txt`.

## VriendenLoterij

Plak een of meer volledige lotnummers, één per regel. Nederlandse Loterijen vergelijkt ze lokaal met de openbare uur-, dag- en weekprijzen en verwerkt gevonden prijzen met je bestaande meldingsinstellingen. De uurprijspagina wordt na het hele uur opgehaald bij de eerstvolgende controle. Je kunt vanuit de melding naar de opgeslagen uitslag.

Vink per invoer de extra trekkingen aan waaraan de loten meedoen. De kaart toont de officiële publicatiedatum van de Paas-, Herfst- en Kersttrekking zodra de kalender bekend is. Voor de volledige maanduitslag en persoonlijke prijzen bij extra trekkingen kun je de officiële IBAN-checker openen of persoonlijke controle inschakelen.

Voor Eredivisie Bingo voeg je per kaart de 15 getallen en de maandag van de uitslag toe. De integratie vergelijkt die lokaal met de openbare ballenvolgorde en de prijs bij de bal waarmee je kaart vol raakt. Met **Lees screenshot** kun je ook lotnummers of één Bingokaart laten uitlezen. De afbeelding blijft op je apparaat. Controleer en verbeter de voorstellen voordat je opslaat.

Onder **Eerdere VriendenLoterij-uitslagen** vind je de bekende openbare prijzen en oudere Bingorondes. De integratie haalt oudere dag- en weekprijzen op uit de openbare archieflinks en bewaart gevonden uitslagen maximaal een jaar. Oudere uurprijzen zijn beperkt tot de periode op de openbare uurprijspagina en eerder opgeslagen treffers. Het ophalen van een oude prijs stuurt geen nieuwe prijsmelding.

**Persoonlijke IBAN-controle** staat standaard uit. Kies **Doorlopend** en voer als beheerder een Nederlands IBAN in. Home Assistant controleert eerst de laatst gepubliceerde maandtrekking en daarna nieuw gepubliceerde maand- en extra trekkingen. Met **Specifieke trekking** kun je ook gericht een andere gepubliceerde trekking controleren. Home Assistant stuurt het IBAN rechtstreeks naar de officiële checker en bewaart het in een afzonderlijk lokaal configuratiebestand. Via **IBAN-controle beheren** zie je per rekening de laatste vier cijfers. Voeg meerdere rekeningen toe of vervang de geselecteerde rekening. Dezelfde persoonlijke trekking kan over alle opgeslagen rekeningen samen maximaal één nieuwe prijsmelding per ingesteld apparaat opleveren. Bij een bronfout blijft de vorige uitslag zichtbaar. Met **Stop controle en wis IBAN** houd je je uitslaghistorie en stop je verdere persoonlijke controles.

Bij **Doorlopend dezelfde getallen** gebruikt Home Assistant je vaste selectie vanaf de gekozen maandag. Een waarschuwing voor een Bingo-match vraagt je de officiële kaart van die week te controleren.

Het beeldmerk komt uit de [persbeelden van de VriendenLoterij](https://www.vriendenloterij.nl/over/pers/beeld).

## Sensoren en automations

De integratie maakt sensoren aan onder het apparaat **Nederlandse Loterijen**.

- **Jackpot Staatsloterij**, **Jackpot Eurojackpot** en **Jackpot Lotto** · het bedrag in euro's, met de trekkingsdatum als attribuut.
- **Volgende trekking** · de eerstvolgende trekkingsdatum waarvoor een lot op de uitslag wacht.
- **Eén sensor per lot** · de status `waiting`, `won`, `postcode_win`, `none` of `review`, met de trekking en eventuele prijsbedragen als attributen. De sensornaam gebruikt een willekeurige code. De sensor verdwijnt als je het lot verwijdert.

Bij een nieuwe uitslag geeft de integratie per loterij en trekking één event `mijn_loten_result`. Opnieuw controleren of Home Assistant herstarten geeft voor die uitslag geen tweede event.

### Uitslagen via WhatsApp

Heb je al een WhatsApp-meldingsdienst ingesteld in Home Assistant? Maak dan een automatisering en plak dit voorbeeld in de YAML-editor. Vervang `notify.whatsapp` door jouw WhatsApp-meldingsentiteit. Als jouw dienst een eigen actie levert, kies die actie in de automatisering en gebruik dezelfde berichttekst.

```yaml
alias: Loterijuitslag via WhatsApp
triggers:
  - trigger: event
    event_type: mijn_loten_result
    event_data:
      notify: true
actions:
  - action: notify.send_message
    target:
      entity_id: notify.whatsapp
    data:
      message: >-
        {{ trigger.event.data.product_name }} · {{ trigger.event.data.draw }}:
        {% if trigger.event.data.details %}
          Prijs: {{ trigger.event.data.details | join(', ') }}
        {% elif trigger.event.data.won %}
          Prijs gevonden. Bekijk de uitslag in Home Assistant.
        {% else %}
          Geen prijs.
        {% endif %}
```

Voeg `won: true` toe onder `event_data` als je alleen bij prijs een bericht wilt. Het veld `details` bevat alleen beschikbare prijsbedragen. Het event bevat verder `product`, `product_name`, `draw`, `period`, `status`, `won`, `tickets`, `winning_tickets`, `url` en `notify`.

Onder **Meldingen → Meldingen voor deze loterijen** kies je per loterij of je meldingen wilt. De keuze geldt voor pushmeldingen en de melding op het beginscherm. In het event staat dan `notify: false`, zodat je eigen automations dezelfde keuze kunnen volgen. De sensoren blijven voor alle loterijen bijwerken.

## Uitslagbronnen en privacy

Nederlandse Loterijen leest de [officiële Staatsloterij-uitslag](https://staatsloterij.nederlandseloterij.nl/trekkingsuitslag) en de [officiële Postcode Loterij-uitslagen](https://www.postcodeloterij.nl/uitslagen). Bij de Postcode Loterij stuurt Home Assistant de opgegeven postcode naar de openbare uitslagzoeker van de aanbieder. Staatslotnummers, gewone Eurojackpot-getallen en lotgegevens van Lotto, Lucky Day en Miljoenenspel worden lokaal vergeleken. Voor het Eurojackpot Poulespel stuurt Home Assistant het opgegeven Poulespel-nummer naar de officiële Poulespel-zoeker. Lotnummers, postcodes, speelrijen en eerdere uitslagen staan in de lokale opslag voor de integratie. Sensoren en uitslagevents gebruiken de trekkingsgegevens, uitslagstatus en beschikbare prijsbedragen. Lotnummers, postcodes, IBAN’s en de namen die je op je loterijkaart invult, blijven in de afgeschermde omgeving. De pushmelding bevat de naam van de loterij, de trekking en een samenvatting zonder lotnummer, postcode of IBAN. Als je persoonlijke controle inschakelt, stuurt Home Assistant je IBAN rechtstreeks naar de officiële [VriendenLoterij-uitslagchecker](https://www.vriendenloterij.nl/uitslagen/).

De uitslagpagina’s en uitslagzoeker kunnen wijzigen. Bij een bronfout blijft de vorige gecontroleerde uitslag zichtbaar. Bij een ontbrekende of onduidelijke prijzentabel geeft de kaart aan dat controle nodig is of dat de uitslag nog wordt afgewacht. Dit is een onafhankelijk hobbyproject. Gebruik de officiële uitslag om te controleren of en hoe je een prijs kunt innen.

## Ontwikkeling

```sh
python -m pip install -r requirements-test.txt
python -m pytest -q
node --check custom_components/mijn_loten/frontend/mijn-loten-card.js
```

MIT-licentie.
