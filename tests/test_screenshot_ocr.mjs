import test from "node:test";
import assert from "node:assert/strict";
import { extractRows, extractScreenshot } from "../custom_components/mijn_loten/frontend/screenshot-ocr.mjs";

test("Lotto imports complete rows without dates, labels and invalid numbers", () => {
  const text = `Lotto XL
Trekkingsdatum 12-12-2026
Speelrij 1
05 08 19 25 32 42
Rij B: 06 · 14 · 21 · 29 · 34 · 41
03 07 12 23 32 49
05 08 19 25 32 32
O5 08 19 25 32 42
5 8 19 25 32
13:04`;
  assert.deepEqual(extractRows(text, "lotto"), [
    { numbers: [5, 8, 19, 25, 32, 42] },
    { numbers: [6, 14, 21, 29, 34, 41] },
  ]);
});

test("Eurojackpot recognises the bonus group on one or two lines", () => {
  const text = `Speelrij 1: 04 13 27 42 49 + 02 11
Speelrij 2
08 · 16 · 22 · 31 · 50
Bonusgetallen:
01, 12
Rij C: 06 09 22 29 44 | Sterren 03 10
1 5 9 10 12 + 08 13
05 12 13 21 28
Trekking 11 december 2026
03 10
01 12 15 23 36
Bonus: 05 09
`;
  assert.deepEqual(extractRows(text, "eurojackpot"), [
    { numbers: [4, 13, 27, 42, 49], bonus: [2, 11] },
    { numbers: [8, 16, 22, 31, 50], bonus: [1, 12] },
    { numbers: [6, 9, 22, 29, 44], bonus: [3, 10] },
    { numbers: [1, 12, 15, 23, 36], bonus: [5, 9] },
  ]);
});

test("no rows are returned for unsupported forms", () => {
  assert.deepEqual(extractRows("05 08 19 25 32 42", "postcode"), []);
});

test("Poulespel imports labeled codes and pasted rows without stripping leading zeros", () => {
  const text = `EUROJACKPOT POULESPEL
    Poulespel-nummer: 001234
    Lotnummer
    008765
    000123456 000123457
    001234
    20261208
    Trekkingsdatum 8 december
    Aandelen: 2 van 10
    Streepjescode:
    123456789012345
    000000
    999999999999999999999999`;
  assert.deepEqual(extractRows(text, "poule"), ["001234", "008765", "000123456", "000123457"]);
});

test("Staatsloterij imports loose and bundled lot numbers without changing zeroes", () => {
  const screenshot = "Staatsloterij XL\nAB 01230\n2. CD-01231\ne f 01232\nAB01230\nGZ 123456\n12345 Q";
  const expected = ["AB 01230", "CD 01231", "EF 01232"];
  assert.deepEqual(extractRows(screenshot, "staats"), expected);
  assert.deepEqual(extractRows(screenshot, "staats-bundle"), expected);
});

test("Miljoenenspel preserves trailing letters for multiple lot numbers", () => {
  assert.deepEqual(extractRows("Miljoenenspel\n01234 A\n01235-b\n01236C\n123456 D\n01234A", "miljoenenspel"),
    ["01234 A", "01235 B", "01236 C"]);
});

test("Lucky Day extracts one to ten unique numbers without dates or stakes", () => {
  assert.deepEqual(extractRows("Lucky Day\nTrekking 12-12-2026\nInleg € 3,00\nGetallen: 07\nSpeelrij 2\n04 21 46 61\n" +
    "Bonusspel: JA\n3\n12:30\n01 02 10 17 26 38 44 57 70 80\n3 3\n12 81", "luckyday"),
    [{ numbers: [7] }, { numbers: [4, 21, 46, 61] }, { numbers: [1, 2, 10, 17, 26, 38, 44, 57, 70, 80] }]);
});

test("Staatslot offers only a clearly labeled draw and unambiguous options", () => {
  const shot = "Staatsloterij\nLotnummer AB 01234\nTrekkingsdatum: donderdag 10 december 2026\nLotdeel: 1/5\nXL: Nee";
  assert.deepEqual(extractScreenshot(shot, "staats"), {
    rows: ["AB 01234"], fields: { date: "2026-12-10", fraction: "ONE_FIFTH", xl: false },
  });
  assert.deepEqual(extractScreenshot("AB 01234\nOudejaarstrekking 31/12/2026\nHalf lot\nMet XL", "staats").fields,
    { date: "2026-12-31", fraction: "HALF", xl: true });
  assert.deepEqual(extractScreenshot("AB 01234\nTrekking 31-02-2026\nXL Ja\nXL Nee\nHeel lot\nHalf lot", "staats").fields, {});
  assert.deepEqual(extractScreenshot(shot + "\nCD 01235", "staats").fields, {});
});

test("Lucky Day matches settings to numbered rows and ignores totals and ambiguous settings", () => {
  const shot = "Lucky Day\nLot 1\n04 21 46 61\nInleg EUR 3,00\nBonusspel JA\nLot 2\nGetallen: 07\nInleg per lot € 6,00\nBonusspel nee\nTotale inleg € 12,00";
  assert.deepEqual(extractScreenshot(shot, "luckyday").rows, [
    { numbers: [4, 21, 46, 61], stake: 300, bonus: true },
    { numbers: [7], stake: 600, bonus: false },
  ]);
  assert.deepEqual(extractScreenshot("04 21\n05 32\nInleg € 3,00\nBonusspel JA", "luckyday").rows,
    [{ numbers: [4, 21] }, { numbers: [5, 32] }]);
  assert.deepEqual(extractScreenshot("04 21\nInleg € 6,00\nBonusspel JA", "luckyday").rows,
    [{ numbers: [4, 21] }]);
});

test("VriendenLoterij preserves the five digits and two letters and ignores barcode metadata", () => {
  assert.deepEqual(extractRows("Lotnummer: 00123 – a b\n54321-CD\n00123AB\nBarcode 99999-ZZ\nNL92BANK0000001234", "vrienden"),
    ["00123-AB", "54321-CD"]);
});

test("VriendenLoterij Bingo recognizes one whole card and rejects ambiguous or invalid cards", () => {
  const card = "01 07 11 15 18\n 20 24 28 30 33\n35 37 40 42 45";
  const values = [1, 7, 11, 15, 18, 20, 24, 28, 30, 33, 35, 37, 40, 42, 45];
  assert.deepEqual(extractRows(`Jouw Bingokaart\n${card}\nUitslag 14-12-2026`, "vrienden-bingo"), [{ numbers: values }]);
  assert.deepEqual(extractRows(card.replace("07", "O07").replace("40", "4O"), "vrienden-bingo"), [{ numbers: values }]);
  assert.deepEqual(extractRows(card.replace("45", "46"), "vrienden-bingo"), []);
  assert.deepEqual(extractRows(card.replace("45", "42"), "vrienden-bingo"), []);
  assert.deepEqual(extractRows(`${card}\nTweede Bingokaart\n${card.replace("45", "44")}`, "vrienden-bingo"), []);
});
