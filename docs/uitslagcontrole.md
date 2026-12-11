# Wanneer controleert Nederlandse Loterijen de uitslagen?

Home Assistant controleert openstaande loten ongeveer **elke 10 minuten**. Voor de **Postcode Loterij** kijkt de integratie normaal **elke 30 minuten** of er een nieuwe uitslag is gepubliceerd. Alle tijden hieronder zijn Nederlandse tijd.

| Loterij | Vanaf wanneer controleert Home Assistant? |
|---|---|
| Staatsloterij, inclusief XL en speciale trekkingen | Vanaf de trekkingsdag. De kaart toont de uitslag zodra de Staatsloterij die publiceert en Home Assistant die heeft opgehaald. |
| Eurojackpot, inclusief Poulespel | Op dinsdag en vrijdag vanaf 22.00 uur. Bij doorlopende speelrijen controleert Home Assistant elke gekozen speeldag automatisch. |
| Lotto, inclusief Lotto XL, Lotto 4/5 en Super Zaterdag | Op zaterdag vanaf 21.00 uur. |
| Lucky Day, inclusief Bonusspel | Dagelijks vanaf 19.00 uur. |
| Miljoenenspel | Op zaterdag vanaf 21.30 uur. |
| Postcode Loterij | Doorlopend, voor de opgeslagen postcodes en gekozen trekkingstypen. |
| VriendenLoterij · openbare prijzen | De uurprijslijst bij de eerstvolgende controle na het hele uur. De dag- en weekprijzen normaal elk uur. |
| VriendenLoterij · persoonlijke IBAN-uitslagen | Bij **Doorlopend** eerst de laatst gepubliceerde maandtrekking. Daarna kijkt Home Assistant iedere zes uur naar nieuw gepubliceerde maand- en extra trekkingen. |
| VriendenLoterij · Eredivisie Bingo | Op maandag zodra de getallen van de gekozen week zijn gepubliceerd. In doorlopende modus vergelijkt Home Assistant elke nieuwe ronde met je vaste getallen. |

De eerste controle na het aangegeven tijdstip kan een paar minuten later vallen. Als de officiële uitslag nog ontbreekt, probeert Home Assistant het bij een volgende controle opnieuw. Je kunt op de pagina ook een handmatige controle starten met de knop rechtsboven.

## Wanneer krijg je een melding?

Home Assistant stuurt een melding zodra het een nieuwe uitslag heeft verwerkt, volgens je instellingen. Kies **Alleen bij prijs** of **Bij prijs én bij geen prijs**. Bij de tweede keuze krijg je dus ook een melding als je niets hebt gewonnen. Een volgende controle van dezelfde uitslag leidt niet tot een nieuwe melding.

Persoonlijke IBAN-controle geeft één prijsmelding per trekking per ingesteld apparaat. Een doorlopende Bingo-match vraagt je de officiële kaart van die week te controleren.

Tik op de pushmelding om de bijbehorende trekking te openen. Met **Prijs tonen in het overzicht** verschijnt een bekend prijsbedrag ook op de gesloten uitslagregel en in de melding op het dashboard.
