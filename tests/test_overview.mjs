import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const card = readFileSync(new URL("../custom_components/mijn_loten/frontend/mijn-loten-card.js", import.meta.url), "utf8");
const location = {};
const {
  recentResult, postcodePublication, ticketDraws, MijnLotenPanel, exampleNotification,
  fillDrawSelect, fillEurojackpotDates, fillNumberGameDates, upcomingPostcodeDraws,
} = vm.runInNewContext(
  card + `\n({ recentResult, postcodePublication, ticketDraws, MijnLotenPanel, exampleNotification,
    fillDrawSelect, fillEurojackpotDates, fillNumberGameDates, upcomingPostcodeDraws });`, {
    HTMLElement: class {},
    window: { mijnLotenDashboardListener: true },
    customElements: { get: () => true },
    URL,
    location,
    document: { createElement: () => ({ options: [], append(...options) { this.options.push(...options); } }) },
    Option: class { constructor(label, value) { Object.assign(this, { label, value }); } },
  },
);

test("the 2027 draw options are complete and confirmed Postcode draws appear one week ahead", () => {
  const now = new Date("2026-12-10T12:00:00Z");
  const entries = (fill) => {
    let result;
    fill({ append(upcoming) { result = upcoming.options.filter(({ value }) => value.startsWith("2027")); } });
    return result;
  };
  assert.equal(entries((select) => fillDrawSelect(select, now)).length, 16);
  assert.equal(entries((select) => fillEurojackpotDates(select, now)).length, 105);
  const lotto = entries((select) => fillNumberGameDates(select, "lotto", now));
  assert.equal(lotto.length, 52);
  assert.equal(lotto.filter(({ label }) => label.endsWith("Super Zaterdag")).length, 12);
  assert.equal(entries((select) => fillNumberGameDates(select, "luckyday", now)).length, 365);
  assert.equal(entries((select) => fillNumberGameDates(select, "miljoenenspel", now)).length, 52);
  assert.equal(upcomingPostcodeDraws("2027-06-22").has("thirteenth"), false);
  assert.equal(upcomingPostcodeDraws("2027-06-23").get("thirteenth").date, "2027-06-30");
  assert.equal(upcomingPostcodeDraws("2027-12-25").get("fourteenth").date, "2028-01-01");
  assert.equal(postcodePublication("P_MT_P202712"), "2028-01-01");
  assert.equal(postcodePublication("P_ET_P202713"), "2027-07-01");
});

test("legacy links keep their draw filter and new notifications use the renamed page", () => {
  const expected = "http://home-assistant.example/nederlandse-loterijen?trekking=lotto-2026-12-05#prijzen";
  location.href = expected.replace("/nederlandse-loterijen", "/mijn-loten");
  location.replace = (target) => { location.href = target; };
  MijnLotenPanel.prototype.connectedCallback();
  assert.equal(location.href, expected);
  assert.equal(exampleNotification("lotto", true).data.url, "/nederlandse-loterijen?mijn_loten_test=lotto&testgeluid=1");
});

test("a recurring Eurojackpot ticket moves to the next selected draw and keeps its older result", () => {
  const first = { status: "won", period: "2026-12-08" };
  const ticket = {
    product: "eurojackpot", draw_date: first.period, play_mode: "subscription", weekdays: [1, 4],
    history: { [first.period]: first },
  };
  const before = ticketDraws([{ ticket, result: first }], "2026-12-11");
  assert.equal(before.current[0].result, first);
  const after = ticketDraws([{ ticket, result: first }], "2026-12-12");
  assert.equal(after.current[0].day, "2026-12-15");
  assert.equal(after.current[0].result, null);
  assert.equal(after.previous.get(first.period)[0].result, first);
  const fridayOnly = { ...ticket, weekdays: [4] };
  assert.equal(ticketDraws([{ ticket: fridayOnly, result: first }], "2026-12-12").current[0].day, "2026-12-18");
});

test("the overview keeps published results until the end of the third following day", () => {
  assert.equal(recentResult("2026-12-08", "2026-12-08"), true);
  assert.equal(recentResult("2026-12-08", "2026-12-11"), true);
  assert.equal(recentResult("2026-12-08", "2026-12-12"), false);
  assert.equal(recentResult("2026-12-11", "2026-12-10"), false);
  assert.equal(recentResult("2026-12-31", "2027-01-03"), true);
  assert.equal(postcodePublication("P_MT_P202611"), "2026-12-01");
  assert.equal(postcodePublication("P_ET_P202613"), "2026-07-01");
  assert.equal(postcodePublication("P_BG_P202607"), "2026-07-16");
});

test("older Staatslot results remain accessible and recurring tickets show the next draw", () => {
  const old = { status: "won", period: "2026-12-05", details: ["€ 6,00"] };
  const last = { status: "won", period: "2026-12-08", details: ["€ 2,00"] };
  const staats = { product: "staats", draw_date: old.period };
  const lucky = {
    product: "luckyday", draw_date: old.period, weekdays: [1, 4], through: "2026-12-16",
    history: { [old.period]: old, [last.period]: last },
  };
  const { current, previous } = ticketDraws([{ ticket: staats, result: old }, { ticket: lucky, result: last }], "2026-12-10");
  assert.equal(current.length, 1);
  assert.equal(current[0].result, last);
  assert.equal(previous.get(old.period).length, 2);
  const later = ticketDraws([{ ticket: lucky, result: last }], "2026-12-12");
  assert.equal(later.current[0].day, "2026-12-15");
  assert.equal(later.current[0].result, null);
  assert.equal(later.previous.get(last.period)[0].result, last);
});

test("multiple recent daily results are visible without duplicating the latest result", () => {
  const latest = { status: "won", period: "2026-12-10" };
  const yesterday = { status: "won", period: "2026-12-09" };
  const ticket = { product: "luckyday", draw_date: yesterday.period, history: {
    [latest.period]: latest,
    [yesterday.period]: yesterday,
  } };
  const { current, previous } = ticketDraws([{ ticket, result: latest }], "2026-12-11");
  assert.equal(current.length, 2);
  assert.equal(previous.size, 0);
});
