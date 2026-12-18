const STYLES = `
  :host {
    display: block;
    container-type: inline-size;
    color: var(--primary-text-color, #1a2b36);
    font: 400 .94rem/1.45 var(--paper-font-body1_-_font-family, system-ui, sans-serif);
    --ml-navy: #101b32;
    --ml-ink: #e8f4fc;
    --ml-mint: #a7f0db;
    --ml-win: var(--success-color, #258257);
    --ml-muted: var(--secondary-text-color, #5c6973);
    --ml-surface: var(--ha-card-background, var(--card-background-color, #fff));
    --ml-line: var(--divider-color, #dce5eb);
    --ml-subtle: color-mix(in srgb, var(--ml-surface) 94%, var(--primary-text-color, #243947));
    --ml-radius: 22px;
  }
  *, *::before, *::after { box-sizing: border-box; }
  [hidden] { display: none !important; }
  h2, h3, p { margin: 0; }
  .hero {
    position: relative; isolation: isolate; overflow: hidden;
    display: grid; grid-template-columns: minmax(0, 1fr) minmax(245px, .75fr);
    gap: 20px; align-items: center; min-height: 235px; padding: 32px 38px;
    color: var(--ml-ink); border-radius: var(--ml-radius);
    border: 1px solid #6cc4df38;
    background:
      radial-gradient(ellipse at 91% 31%, #285563 0%, transparent 57%),
      linear-gradient(120deg, #162743, var(--ml-navy) 67%);
    box-shadow: 0 14px 36px #07142727;
  }
  .hero::before {
    content: ""; position: absolute; z-index: -1; width: 58%; aspect-ratio: 1;
    top: -70%; right: -9%; border: 1px solid #b5e7ee2c; border-radius: 50%;
    box-shadow: 0 0 0 28px #b5e7ee15, 0 0 0 58px #b5e7ee0c, 0 0 0 96px #b5e7ee09;
  }
  .hero h2 { font-size: clamp(2.15rem, 5cqi, 3.65rem); font-weight: 760; line-height: 1.05; letter-spacing: -.057em; }
  .hero p { color: #b7c9dc; margin-top: 9px; max-width: 33ch; }
  .hero-actions, .actions, .result-footer, #filter { display: flex; flex-wrap: wrap; align-items: center; gap: 9px; }
  .hero-actions { margin-top: 21px; }
  .hero-art { position: relative; min-height: 168px; align-self: stretch; pointer-events: none; }
  .hero-ticket {
    position: absolute; display: grid; place-items: center;
    width: clamp(156px, 24cqi, 236px); height: 94px; padding: 9px 22px 9px 16px;
    border-radius: 13px; overflow: hidden;
    box-shadow: 0 16px 25px #0005, inset 0 0 0 1px #fff4;
  }
  .hero-ticket::before, .hero-ticket::after {
    content: ""; position: absolute; width: 16px; height: 16px; border-radius: 50%;
    top: calc(50% - 8px); background: #193444;
  }
  .hero-ticket::before { left: -8px; }
  .hero-ticket::after { right: -8px; }
  .hero-ticket.staats { top: 2px; right: 33%; transform: rotate(-11deg); background: #fff; }
  .hero-ticket.postcode { bottom: 0; right: 2%; transform: rotate(8deg); background: #c71c3a; }
  .hero-art.eurojackpot-enabled .hero-ticket.staats { right: 47%; }
  .hero-art.eurojackpot-enabled .hero-ticket.postcode { right: 24%; transform: rotate(-4deg); }
  .hero-art.single-provider .hero-ticket { right: 15%; top: 28px; bottom: auto; }
  .hero-ticket.eurojackpot { top: 21px; right: 0; transform: rotate(11deg); background: #1138ac; color: white; }
  .hero-art.many-providers {
    display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
    align-content: center; gap: 9px;
  }
  .hero-art.many-providers .hero-ticket {
    position: relative; inset: auto; transform: none; width: auto; height: 54px;
    padding: 6px 10px; min-width: 0;
  }
  .hero-art.many-providers .hero-ticket img { height: 41px; max-width: 100%; transform: none; }
  .hero-art.many-providers .logo-fallback { font-size: .73rem; text-align: center; }
  .hero-ticket.vrienden, .brand-tile.vrienden { background: white; color: #003884; }
  .hero-ticket.lotto, .brand-tile.lotto { background: #ffe658; color: #141414; }
  .hero-ticket.luckyday, .brand-tile.luckyday { background: #fff; color: #8533a6; }
  .hero-ticket.miljoenenspel, .brand-tile.miljoenenspel { background: #fff; color: #12527a; }
  .hero-ticket img { width: 117px; height: 53px; object-fit: contain; }
  .hero-ticket .logo-fallback { font-weight: 800; font-size: 1.03rem; }
  .hero-ticket.staats img { width: 98px; height: 65px; transform: translate(-8px, -5px); }
  .hero-ticket.staats .logo-fallback { color: #893721; }
  .hero-ticket.postcode .logo-fallback { color: white; }
  .brand-sections { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 15px; }
  @container (min-width: 860px) {
    .brand-sections.three-columns { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  }
  .brand-sections.single-provider { grid-template-columns: minmax(0, 1fr); }
  main { display: grid; gap: 15px; padding-top: 16px; }
  .brand-section, .setting, .empty {
    min-width: 0; border-radius: var(--ml-radius); background: var(--ml-surface);
    border: 1px solid var(--ml-line); overflow: clip;
  }
  @container (min-width: 481px) {
    .brand-sections:not(.single-provider) .brand-section {
      display: grid; grid-row: span 2; grid-template-rows: subgrid; row-gap: 0;
    }
    .brand-sections:not(.single-provider) .brand-description { align-self: start; }
  }
  .brand-head { display: flex; align-items: center; gap: 12px; padding: 18px; }
  .brand-tile {
    flex: none; display: grid; place-items: center; width: 68px; height: 54px;
    border-radius: 13px; font-size: .73rem; font-weight: 800; line-height: 1.13;
    text-align: center; padding: 4px; background: #fff; color: #893721;
  }
  .brand-tile.postcode { background: #c71c3a; color: white; }
  .brand-tile.eurojackpot { background: #1138ac; color: white; }
  .brand-tile img { width: 56px; height: 44px; object-fit: contain; }
  .brand-description { flex: 1; min-width: 0; }
  .brand-description h3 {
    font-weight: 740; font-size: 1.12rem; letter-spacing: -.024em; line-height: 1.2; overflow-wrap: anywhere;
  }
  .brand-description p, .subtitle, .empty, .notice { color: var(--ml-muted); font-size: .86rem; }
  .brand-description p { margin-top: 4px; }
  .brand-description .jackpot {
    display: inline-flex; flex-wrap: wrap; align-items: baseline; gap: 1px 5px;
    margin-top: 4px; color: var(--primary-text-color); font-size: .85rem;
  }
  .jackpot strong { font-weight: 780; }
  .brand-section .ticket { border-top: 1px solid var(--ml-line); }
  .ticket > summary { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 8px; align-items: center; padding: 13px 18px; }
  .ticket > summary:hover, .setting > summary:hover { background: var(--ml-subtle); }
  .label { font-weight: 690; overflow-wrap: anywhere; }
  .subtitle { display: block; margin-top: 3px; font-weight: 400; }
  .status {
    justify-self: end; border-radius: 999px; font-weight: 650; color: var(--ml-muted);
    font-size: .73rem; background: var(--ml-subtle); text-align: center; padding: 5px 8px;
    max-width: 13rem; overflow-wrap: anywhere;
  }
  .status.won, .status.postcode_win {
    color: var(--ml-win); background: color-mix(in srgb, var(--ml-win) 13%, var(--ml-surface));
  }
  .status.review { color: var(--warning-color, #a65116); }
  .result { margin: 0 18px 15px; padding: 12px 14px; border-radius: 12px; background: var(--ml-subtle); }
  .result ul { padding-inline-start: 18px; margin: 3px 0 10px; }
  .result-footer { justify-content: space-between; margin-top: 8px; }
  .checker-actions { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; }
  .copy-note { margin-top: 8px; }
  .copy-note input { max-width: 13ch; }
  .bundle-numbers { display: flex; flex-wrap: wrap; gap: 5px; margin-block: 9px; }
  .bundle-numbers a, .bundle-numbers button { font-variant-numeric: tabular-nums; }
  .postcode-group { border-top: 1px solid var(--ml-line); }
  .postcode-head {
    display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;
    padding: 10px 17px; gap: 8px; background: var(--ml-subtle);
  }
  .postcode-head button { min-height: 34px; font-size: .79rem; }
  .postcode-group .ticket > summary { padding-inline-start: 22px; }
  .postcode-empty { padding: 6px 17px 9px; }
  .postcode-history > summary { padding: 10px 22px; color: var(--ml-muted); font-size: .82rem; }
  .postcode-history > summary:hover { background: var(--ml-subtle); }
  .euro-draw > summary {
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline;
    gap: 5px 12px; padding: 10px 18px 10px 22px; border-top: 1px solid var(--ml-line);
    background: var(--ml-subtle);
  }
  .euro-draw > summary::before { content: "▸"; color: var(--ml-muted); }
  .euro-draw[open] > summary::before { content: "▾"; }
  .euro-draw > summary .label { flex: 1; }
  .euro-draw > .ticket > summary { padding-inline-start: 34px; }
  .archive-results { list-style: none; margin: 0; padding: 0; }
  .archive-result { border-top: 1px solid var(--ml-line); }
  .archive-result > summary {
    display: flex; flex-wrap: wrap; align-items: start; justify-content: space-between;
    gap: 7px 12px; padding: 10px 17px 10px 22px;
  }
  .archive-result > summary::before { content: "▸"; color: var(--ml-muted); }
  .archive-result[open] > summary::before { content: "▾"; }
  .archive-result > summary .label { flex: 1; }
  .archive-prizes { margin: 0 17px 8px 33px; padding-inline-start: 18px; font-size: .88rem; }
  .archive-link { display: block; margin: 0 17px 10px 33px; font-size: .88rem; }
  fieldset { min-width: 0; border: 0; padding: 0; margin: 0; }
  legend { padding: 0; margin-bottom: 5px; font-weight: 680; }
  .number-picks { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; max-width: 315px; }
  .number-picks.bonus { grid-template-columns: repeat(2, minmax(0, 1fr)); max-width: 125px; }
  .screenshot-import {
    display: grid; justify-items: start; gap: 8px; padding: 12px;
    background: var(--ml-surface); border: 1px solid var(--ml-line); border-radius: 12px;
  }
  .screenshot-import button { display: inline-flex; gap: 6px; align-items: center; }
  .screenshot-import details { max-width: 100%; }
  .screenshot-import img {
    display: block; max-width: 100%; max-height: 240px; margin-top: 8px;
    object-fit: contain; border-radius: 8px;
  }
  .euro-list { display: grid; gap: 8px; margin-block: 4px 8px; }
  .euro-line { border: 1px solid var(--ml-line); border-radius: 12px; padding: 10px; }
  .euro-line-head, .euro-date { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .euro-line-head button, .euro-date button { min-height: 34px; }
  .euro-numbers { display: flex; flex-wrap: wrap; gap: 8px 14px; margin-top: 6px; }
  .euro-numbers > div { min-width: 0; }
  .euro-numbers label { margin-bottom: 4px; }
  .draw-options { display: grid; grid-template-columns: repeat(auto-fit, minmax(128px, 1fr)); gap: 6px; }
  .draw-options label { padding: 5px 8px; border-radius: 9px; background: var(--ml-subtle); }

  .settings { display: grid; gap: 9px; }
  summary { cursor: pointer; list-style: none; }
  summary::-webkit-details-marker { display: none; }
  .setting > summary { display: flex; align-items: center; gap: 11px; padding: 14px 17px; font-weight: 680; }
  .setting > summary .chevron { margin-inline-start: auto; }
  .setting[open] > summary .chevron { transform: rotate(180deg); }
  .setting form { border-top: 1px solid var(--ml-line); padding: 17px; }
  .display-preferences { border-top: 1px solid var(--ml-line); padding: 10px 17px 15px; }
  .display-preferences p { margin: 4px 0 0; }
  .fields { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); align-items: end; gap: 13px; }
  label { display: grid; gap: 6px; min-width: 0; font-size: .83rem; font-weight: 620; }
  input, select, textarea {
    color: inherit; background: var(--ml-subtle); border: 1px solid var(--ml-line);
    font: inherit; min-width: 0; width: 100%; padding: 8px 10px; min-height: 42px; border-radius: 10px;
  }
  input[type="date"] { appearance: none; }
  textarea { min-height: 103px; resize: vertical; }
  .full-width { grid-column: 1 / -1; }
  .entry {
    color: inherit; background: var(--ml-surface); border: 1px solid var(--ml-line);
    border-radius: var(--ml-radius); padding: 0; width: min(94vw, 680px);
    max-height: min(88vh, 760px); margin: auto; overflow: auto;
    box-shadow: 0 24px 70px #08162667;
  }
  .entry::backdrop { background: #05131cb5; backdrop-filter: blur(4px); }
  .entry-heading {
    display: flex; align-items: center; gap: 13px; padding: 16px 21px;
    background: var(--ml-subtle); border-bottom: 1px solid var(--ml-line);
  }
  .entry-heading h3 { font-size: 1.22rem; letter-spacing: -.025em; font-weight: 740; }
  .entry-heading p { color: var(--ml-muted); font-size: .82rem; }
  .entry-heading .brand-tile { width: 52px; height: 45px; }
  .entry-heading .brand-tile img { width: 44px; height: 34px; }
  .entry-heading button { margin-inline-start: auto; width: 38px; min-height: 38px; padding: 0; }
  .entry form { padding: 20px 21px 19px; }
  .entry .actions { justify-content: flex-end; border-top: 1px solid var(--ml-line); padding-top: 13px; }
  .entry .fields { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .iban-actions { display: flex; flex-wrap: wrap; gap: 7px; }
  .entry-feedback:empty { display: none; }
  .entry-feedback { margin-top: 12px; }
  .lottery-options { display: grid; gap: 7px; margin: 12px 0; }
  .lottery-options label { padding: 8px 10px; border-radius: 10px; background: var(--ml-subtle); }
  .lottery-options .brand-tile { width: 43px; height: 34px; }
  .lottery-options .brand-tile img { width: 38px; height: 28px; }
  @media (max-width: 430px) {
    .entry-heading { padding-inline: 14px; }
    .entry form { padding-inline: 14px; }
    .entry .fields { grid-template-columns: 1fr; }
  }
  label.check { display: flex; align-items: center; min-height: 42px; gap: 8px; }
  .check input { min-height: auto; width: 18px; height: 18px; margin: 0; accent-color: var(--primary-color, #258257); }
  .preferences { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin-block: 13px 8px; }
  .preferences label { padding: 7px 10px; border-radius: 10px; background: var(--ml-subtle); }
  button, a.clear, a.checker {
    display: inline-flex; align-items: center; justify-content: center; gap: 6px; font: inherit;
    font-size: .86rem; font-weight: 670; color: inherit; text-decoration: none; cursor: pointer;
    min-height: 40px; padding: 7px 11px; border: 1px solid var(--ml-line); border-radius: 10px; background: transparent;
  }
  button:hover, a.clear:hover, a.checker:hover { background: var(--ml-subtle); }
  button.primary { color: #062d27; background: #a7f0db; border-color: #a7f0db; }
  button.primary:hover { background: #c6faeb; }
  .hero button:not(.primary) { border-color: #d3ebff43; color: #e8f4fc; }
  .hero button:not(.primary):hover { background: #ffffff19; }
  .brand-head button { flex: none; width: 39px; min-height: 39px; padding: 0; }
  button:disabled { opacity: .55; cursor: default; }
  :focus-visible { outline: 2px solid var(--primary-color, #55abac); outline-offset: 3px; }
  a { color: var(--primary-color, #256748); }
  ha-icon { --mdc-icon-size: 19px; flex: none; }
  .actions { margin-top: 13px; }
  .notice { margin: 5px 0; }
  .empty { padding: 14px 16px; }
  .error { color: var(--error-color, #b02c37); }
  #feedback:empty, #load-feedback:empty, #errors:empty { display: none; }
  #feedback, #load-feedback, #errors, #filter { padding-inline: 5px; }
  #filter .clear { padding-inline: 12px; }
  @container (max-width: 650px) {
    .hero { min-height: 205px; padding: 23px 20px; grid-template-columns: minmax(0, 1fr) minmax(130px, .45fr); }
    .hero-ticket { right: 4%; width: 136px; height: 65px; }
    .hero-ticket img { width: 83px; height: 42px; }
    .hero-ticket.staats { top: 11px; right: 12%; }
    .hero-art.eurojackpot-enabled .hero-ticket.staats { right: 35%; }
    .hero-ticket.staats img { width: 85px; height: 42px; transform: translate(-5px, -4px); }
    .hero-ticket.postcode { bottom: 7px; }
    .hero-ticket.eurojackpot { top: 20px; right: 0; }
    .brand-head { padding: 13px; gap: 9px; }
    .brand-tile { width: 54px; height: 44px; }
    .brand-tile img { width: 44px; height: 35px; }
    .fields { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }
  @container (max-width: 480px) {
    .hero { display: block; min-height: 0; }
    .hero-art { display: none; }
    .hero h2 { font-size: 2.45rem; }
    .hero-actions { margin-top: 16px; }
    .brand-sections { grid-template-columns: 1fr; gap: 9px; }
    .brand-head { padding: 13px 15px; }
    .preferences { grid-template-columns: 1fr; }
  }
`;

const STATUS = {
  waiting: "Uitslag afwachten",
  won: "Prijs gewonnen",
  postcode_win: "Prijs op postcode",
  none: "Geen prijs",
  review: "Controle nodig",
};
const NUMBER_GAMES = {
  lotto: { name: "Lotto", entry: "Lotto-loten toevoegen", weekly: true },
  luckyday: { name: "Lucky Day", entry: "Lucky Day-loten toevoegen", weekly: false },
  miljoenenspel: { name: "Miljoenenspel", entry: "Miljoenenspel-loten toevoegen", weekly: true },
};
const VRIENDEN_EXTRAS = { pasen: "Paastrekking", herfst: "Herfsttrekking", kerst: "Kersttrekking" };
const VRIENDEN_RESULTS = "https://www.vriendenloterij.nl/uitslagen/";
const PRODUCT = {
  staats: "Staatsloterij", postcode: "Postcode Loterij", eurojackpot: "Eurojackpot",
  ...Object.fromEntries(Object.entries(NUMBER_GAMES).map(([id, game]) => [id, game.name])),
  vrienden: "VriendenLoterij",
};
const ADD_TITLE = { vrienden: "VriendenLoterij-deelname toevoegen", staats: "Staatslot toevoegen", postcode: "Postcode toevoegen", eurojackpot: "Eurojackpot-lot toevoegen",
  ...Object.fromEntries(Object.entries(NUMBER_GAMES).map(([id, game]) => [id, game.entry])) };
const RESULT_KEY = /^(staats|postcode|eurojackpot|lotto|luckyday|miljoenenspel|vrienden)-(\d{4}-\d{2}-\d{2}(?:-(?:uurprijs-\d{4}|dagprijs|weekprijs|maandhoofdprijs))?|P_(?:MT|ET|BG)_P\d{6}|V_(?:MT|ET)_V\d{6})$/;
const PANEL_PATH = "/nederlandse-loterijen";
const LEGACY_PANEL_PATH = "/mijn-loten";
const SCREENSHOT_MODULE = "/mijn_loten_static/screenshot-ocr.mjs?v=0.14.0-dev.3";
const SCREENSHOT_NUMBER_TYPES = {
  poule: ["Poulespel-nummer", "Poulespel-nummers"],
  staats: ["lotnummer", "lotnummers"],
  "staats-bundle": ["lotnummer", "lotnummers"],
  miljoenenspel: ["lotnummer", "lotnummers"],
  vrienden: ["lotnummer", "lotnummers"],
};
const PRIZE_PREFERENCE = "mijn_loten_show_prizes";
const POSTCODE_DRAW = {
  monthly: "Maandtrekking", thirteenth: "13e trekking", fourteenth: "14e trekking",
  bonus: "Bonustrekking",
};
// Published dates: postcodeloterij.nl/hoe-werkt-het/trekkingsdata and /bonustrekking.
const POSTCODE_EXTRA_DATES = [
  { kind: "thirteenth", date: "2026-06-30", publication: "2026-07-01", period: "P_ET_P202613" },
  { kind: "bonus", date: "2026-07-15", publication: "2026-07-16", period: "P_BG_P202607" },
  { kind: "fourteenth", date: "2027-01-01", publication: "2027-01-01", period: "P_ET_P202614" },
  { kind: "thirteenth", date: "2027-06-30", publication: "2027-07-01", period: "P_ET_P202713" },
  { kind: "fourteenth", date: "2028-01-01", publication: "2028-01-01", period: "P_ET_P202714" },
];
const POSTCODE_DATE_LABEL = new Intl.DateTimeFormat("nl-NL", {
  day: "numeric", month: "long", year: "numeric", timeZone: "UTC",
});

function upcomingPostcodeDraws(today = amsterdamDate()) {
  const firstDay = new Date(today);
  firstDay.setUTCDate(firstDay.getUTCDate() + 7);
  const through = firstDay.toISOString().slice(0, 10);
  return new Map(POSTCODE_EXTRA_DATES.filter(({ date, publication }) =>
    date <= through && today <= publication,
  ).map((draw) => [draw.kind, draw]));
}
const BUNDLE = {
  straatje: ["Straatje", 10], straat: ["Straat", 10],
  boulevardje: ["Boulevardje", 100], boulevard: ["Boulevard", 100],
};
const LOT_PART = { whole: "Heel lot", ONE_FIFTH: "1/5 lot", HALF: "Half lot" };

const DRAW_MONTHS = [
  "januari", "februari", "maart", "april", "mei", "juni",
  "juli", "augustus", "september", "oktober", "november", "december",
];

function amsterdamDate(now = new Date()) {
  const parts = new Intl.DateTimeFormat("nl-NL", {
    timeZone: "Europe/Amsterdam", year: "numeric", month: "2-digit", day: "2-digit",
  }).formatToParts(now);
  const { year: yearText, month: currentMonth, day: currentDay } = Object.fromEntries(
    parts.map(({ type, value }) => [type, value]),
  );
  return `${yearText}-${currentMonth}-${currentDay}`;
}

// The regular schedule is the 10th of each month, with four named special draws.
// The official result page can still override the publication time.
function fillDrawSelect(select, now = new Date()) {
  const localDate = amsterdamDate(now);
  const year = Number(localDate.slice(0, 4));
  const upcoming = document.createElement("optgroup");
  upcoming.label = "Komende trekkingen";
  const recent = document.createElement("optgroup");
  recent.label = "Eerdere trekkingen";

  const past = [];
  for (const drawYear of [year - 1, year, year + 1]) {
    const dates = DRAW_MONTHS.map((_, index) => [index + 1, 10, ""]);
    dates.push(
      [4, 27, "Koningsdagtrekking"],
      [7, 1, "Droomsalaristrekking"],
      [10, 1, "Droomsalaristrekking"],
      [12, 31, "Oudejaarstrekking"],
    );
    for (const [month, day, title] of dates.sort((a, b) => a[0] - b[0] || a[1] - b[1])) {
      const iso = `${drawYear}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
      const label = `${day} ${DRAW_MONTHS[month - 1]} ${drawYear}${title ? ` · ${title}` : ""}`;
      const option = new Option(label, iso);
      if (iso >= localDate) upcoming.append(option);
      else past.push(option);
    }
  }
  recent.append(...past.reverse());
  select.append(upcoming, recent);
}

function fillEurojackpotDates(select, now = new Date()) {
  const today = amsterdamDate(now);
  const end = `${Number(today.slice(0, 4)) + 1}-12-31`;
  const formatter = new Intl.DateTimeFormat("nl-NL", {
    weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC",
  });
  const upcoming = document.createElement("optgroup");
  upcoming.label = "Komende trekkingen";
  const earlier = document.createElement("optgroup");
  earlier.label = "Eerdere trekkingen";
  const past = [];
  for (let iso = shiftDate(today, -28); iso <= end; iso = shiftDate(iso, 1)) {
    const date = new Date(iso);
    if (![2, 5].includes(date.getUTCDay())) continue;
    const option = new Option(formatter.format(date), iso);
    if (iso >= today) upcoming.append(option);
    else past.push(option);
  }
  earlier.append(...past.reverse());
  select.append(upcoming, earlier);
}

const WEEKDAY_LABELS = ["Ma", "Di", "Wo", "Do", "Vr", "Za", "Zo"];
const EURO_WEEKDAYS = { both: [1, 4], tuesday: [1], friday: [4] };

function isSuperSaturday(date) {
  const next = new Date(date);
  next.setUTCDate(next.getUTCDate() + 7);
  return date.getUTCDay() === 6 && date.getUTCMonth() !== next.getUTCMonth();
}

function fillNumberGameDates(select, product, now = new Date()) {
  const today = amsterdamDate(now);
  const end = `${Number(today.slice(0, 4)) + 1}-12-31`;
  const formatter = new Intl.DateTimeFormat("nl-NL", {
    weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC",
  });
  const upcoming = document.createElement("optgroup");
  upcoming.label = "Komende trekkingen";
  const recent = document.createElement("optgroup");
  recent.label = "Eerdere trekkingen";
  const past = [];
  for (let iso = shiftDate(today, -364); iso <= end; iso = shiftDate(iso, 1)) {
    const day = new Date(iso);
    if (iso < "2025-07-12" || (NUMBER_GAMES[product].weekly && day.getUTCDay() !== 6)) continue;
    const label = formatter.format(day) + (product === "lotto" && isSuperSaturday(day) ? " · Super Zaterdag" : "");
    const option = new Option(label, iso);
    if (iso >= today) upcoming.append(option);
    else past.push(option);
  }
  recent.append(...past.reverse());
  select.append(upcoming, recent);
}

function numberGameTotal(entries, product) {
  let cents = 0;
  let free = 0;
  let pending = false;
  let won = false;
  for (const { result } of entries) {
    pending ||= !result || ["waiting", "review"].includes(result.status) || Boolean(result.prize_pending);
    if (result?.status !== "won") continue;
    won = true;
    cents += result.prize_cents || 0;
    free += result.free_lots || 0;
  }
  const parts = [];
  if (cents) parts.push(EURO_CURRENCY.format(cents / 100) + (product === "miljoenenspel" ? "" : " bruto"));
  if (free) parts.push(free === 1 ? "1 gratis lot" : `${free} gratis loten`);
  if (parts.length) return { text: `${pending ? "Bekend totaal" : "Totaal"} ${parts.join(" + ")}`, won };
  return { text: pending ? "Controle nodig" : "Geen prijs", won };
}

function eurojackpotInputs(prefix, size, maximum, label) {
  return Array.from({ length: size }, (_, index) => `<input name="${prefix}_${index + 1}"
    type="number" min="1" max="${maximum}" inputmode="numeric" aria-label="${label} ${index + 1}">`).join("");
}

function shiftDate(day, days) {
  const utc = new Date(day);
  if (!day || Number.isNaN(utc.getTime())) return "";
  utc.setUTCDate(utc.getUTCDate() + days);
  return utc.toISOString().slice(0, 10);
}

function recentResult(day, today) {
  return Boolean(day && day <= today && today <= shiftDate(day, 3));
}

function postcodePublication(period) {
  const extra = POSTCODE_EXTRA_DATES.find((draw) => draw.period === period);
  if (extra) return extra.publication;
  const monthly = /^P_MT_P(\d{4})(0[1-9]|1[0-2])$/.exec(period || "");
  if (!monthly) return "";
  return shiftDate(`${monthly[1]}-${monthly[2]}-01`, 32).slice(0, 7) + "-01";
}

function nextNumberGameDate(ticket, today) {
  const first = [ticket.draw_date, today].sort().at(-1);
  const weekdays = ticket.weekdays?.length ? ticket.weekdays :
    (ticket.product === "luckyday" ? [0, 1, 2, 3, 4, 5, 6] : [5]);
  const secondOnly = ticket.product === "lotto" && ticket.game_lines?.length &&
    ticket.game_lines.every((line) => line.lotto_draw === "second");
  for (let offset = 0; offset < 42; offset += 1) {
    const day = shiftDate(first, offset);
    if (!day || (ticket.through && day > ticket.through)) return "";
    const utc = new Date(day);
    if (weekdays.includes((utc.getUTCDay() + 6) % 7) && (!secondOnly || isSuperSaturday(utc))) return day;
  }
  return "";
}

function ticketDraws(entries, today) {
  const current = [];
  const previous = new Map();
  for (const { ticket, result } of entries) {
    const results = new Map(Object.entries(ticket.history || {}));
    if (result?.period && result.status !== "waiting") results.set(result.period, result);
    const eurojackpot = ticket.product === "eurojackpot";
    const nextEuroDraw = (day) => nextNumberGameDate(
      { draw_date: day, weekdays: EURO_WEEKDAYS.both }, shiftDate(day, 1),
    );
    let shown = false;
    for (const [day, outcome] of [...results].sort(([left], [right]) => right.localeCompare(left))) {
      if (recentResult(day, today) && (!eurojackpot || today < nextEuroDraw(day))) {
        current.push({ ticket, result: outcome, day });
        shown = true;
      } else {
        if (!previous.has(day)) previous.set(day, []);
        previous.get(day).push({ ticket, result: outcome });
      }
    }
    if (shown) continue;
    if (ticket.product === "eurojackpot" && ticket.play_mode === "subscription") {
      const day = nextNumberGameDate(ticket, today);
      if (day) current.push({ ticket, result: null, day });
    } else if (!result || result.status === "waiting") {
      const day = result?.period || ticket.draw_date;
      if (eurojackpot && day && today >= nextEuroDraw(day)) {
        if (!previous.has(day)) previous.set(day, []);
        previous.get(day).push({ ticket, result });
      } else {
        current.push({ ticket, result, day });
      }
    } else if (NUMBER_GAMES[ticket.product]) {
      const day = nextNumberGameDate(ticket, today);
      if (day) current.push({ ticket, result: null, day });
    }
  }
  current.sort((left, right) => (right.day || "").localeCompare(left.day || ""));
  return { current, previous };
}

function overviewPrize(result) {
  if (!["won", "postcode_win"].includes(result?.status)) return "";
  const prize = result.prize_summary ?? result.details?.[0] ?? "";
  return prize.startsWith("Bekijk de officiële") ? "" : prize;
}

function prizeCents(euros, cents) {
  return Number(euros.replaceAll(".", "")) * 100 + Number(cents);
}

const EURO_CURRENCY = new Intl.NumberFormat("nl-NL", { style: "currency", currency: "EUR" });

function eurojackpotDrawTotal(entries) {
  const amounts = { netto: 0, bruto: 0 };
  const kinds = new Set();
  let incomplete = false;
  for (const { ticket, result } of entries) {
    const kind = ticket.euro_kind === "poule" ? "netto" : "bruto";
    kinds.add(kind);
    if (result?.status === "none") continue;
    if (result?.status !== "won") {
      incomplete = true;
      continue;
    }

    // Older saved results carry the amounts in the published prize details.
    const prizes = (result.details || []).map((detail) =>
      /^(?:Speelrij \d+\s*·\s*)?€\s*(\d{1,3}(?:\.\d{3})*|\d+),(\d{2})(?:\s+netto|\s*·|$)/.exec(detail),
    ).filter(Boolean);
    if (!prizes.length) incomplete = true;
    for (const [, euros, cents] of prizes) {
      amounts[kind] += prizeCents(euros, cents);
    }
  }

  const won = amounts.netto > 0 || amounts.bruto > 0;
  if (!won && incomplete) return { text: "Totaal nog in afwachting", won: false };
  const formatted = [...kinds].filter((kind) => amounts[kind] > 0).map(
    (kind) => `${EURO_CURRENCY.format(amounts[kind] / 100)} ${kind}`,
  );
  const total = won ? formatted.join(" + ") : `${EURO_CURRENCY.format(0)}${kinds.size === 1 ? ` ${[...kinds][0]}` : ""}`;
  return { text: `${incomplete ? "Tot nu toe" : "Totaal"} ${total}`, won };
}

function element(tag, value = "", className = "") {
  const node = document.createElement(tag);
  node.textContent = value;
  node.className = className;
  return node;
}

function plainLinkClick(event) {
  return event.button === 0 && !event.altKey && !event.ctrlKey && !event.metaKey && !event.shiftKey;
}

function readableMessage(value, fallback = "") {
  for (const candidate of [value, value?.message, value?.error?.message, value?.message?.message]) {
    if (typeof candidate !== "string") continue;
    const text = candidate.trim();
    if (text && text !== "[object Object]") return text;
  }
  return fallback;
}

class MijnLotenCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `
      <style>${STYLES}</style>
      <div class="shell">
        <header class="hero">
          <div>
            <h2 id="page-title">Nederlandse Loterijen</h2>
            <p>Uitslagen worden automatisch gecontroleerd.</p>
            <div class="hero-actions">
              <button id="refresh" type="button"><ha-icon icon="mdi:refresh"></ha-icon> Controleer uitslagen</button>
              <button id="choose-lotteries" type="button" hidden><ha-icon icon="mdi:view-grid-outline"></ha-icon> Loterijen kiezen</button>
            </div>
          </div>
          <div class="hero-art" id="hero-art" aria-hidden="true"></div>
        </header>
        <main>
          <div id="filter" hidden></div>
          <div id="load-feedback" class="error" aria-live="polite"></div>
          <div id="feedback" aria-live="polite"></div>
          <div id="errors" class="notice"></div>
          <div id="tickets" class="brand-sections"><p class="empty">Loten laden…</p></div>
          <div class="settings">
          <dialog id="visibility" class="entry" aria-labelledby="visibility-title">
            <header class="entry-heading">
              <h3 id="visibility-title">Loterijen kiezen</h3>
              <button id="close-visibility" type="button" aria-label="Loterijkeuze sluiten">
                <ha-icon icon="mdi:close"></ha-icon>
              </button>
            </header>
            <form id="visibility-form">
              <p class="notice">Vink aan welke loterijen je op dit overzicht wilt zien.</p>
              <div id="lottery-options" class="lottery-options"></div>
              <p class="notice">Nederlandse Loterijen blijft je opgeslagen loten controleren.</p>
              <div id="visibility-feedback" class="entry-feedback" aria-live="polite"></div>
              <div class="actions"><button type="submit" class="primary">Opslaan</button></div>
            </form>
          </dialog>
          <dialog id="add" class="entry" aria-labelledby="entry-title">
            <header class="entry-heading">
              <div id="entry-logo"></div>
              <div>
                <h3 id="entry-title">Staatslot toevoegen</h3>
                <p id="entry-provider">Staatsloterij</p>
              </div>
              <button id="close-entry" type="button" aria-label="Invoervenster sluiten">
                <ha-icon icon="mdi:close"></ha-icon>
              </button>
            </header>
            <form id="ticket-form">
              <input type="hidden" name="product" value="staats">
              <div class="fields">
                <label id="euro-kind-field" hidden>Soort deelname<select name="euro_kind">
                  <option value="lines">Gewone speelrijen</option>
                  <option value="poule">Poulespel</option>
                </select></label>
                <label id="euro-mode-field" hidden>Trekkingen<select name="euro_play_mode">
                  <option value="single">Losse trekkingen</option>
                  <option value="subscription">Doorlopend meespelen</option>
                </select></label>
                <label id="euro-weekdays-field" hidden>Vaste speeldagen<select name="euro_weekdays">
                  <option value="both">Dinsdag en vrijdag</option>
                  <option value="tuesday">Alleen dinsdag</option>
                  <option value="friday">Alleen vrijdag</option>
                </select></label>
                <label id="lot-type-field">Lotsoort<select name="lot_type">
                  <option value="single">Los Staatslot</option>
                  <option value="straatje">Straatje (10 deelloten)</option>
                  <option value="straat">Straat (10 hele loten)</option>
                  <option value="boulevardje">Boulevardje (100 deelloten)</option>
                  <option value="boulevard">Boulevard (100 hele loten)</option>
                </select></label>
                <label id="number-field"><span id="number-label">Lotnummer</span>
                  <input name="number" placeholder="AB 12345" maxlength="20" required spellcheck="false">
                </label>
                <label id="draw-field"><span id="draw-label">Trekkingsdatum</span><select name="draw_date" required>
                  <option value="">Kies een trekking</option>
                </select></label>
                <label id="game-mode-field" hidden>Deelname<select name="play_mode">
                  <option value="single">Eén trekking</option>
                  <option value="range">Meerdere opeenvolgende trekkingen</option>
                  <option value="subscription">Doorlopend abonnement</option>
                </select></label>
                <label id="game-end-field" hidden>Laatste trekking<select name="through"></select></label>
                <fieldset id="game-weekdays" class="full-width" hidden>
                  <legend>Vaste speeldagen</legend>
                  <div class="draw-options">${WEEKDAY_LABELS.map((label, index) =>
                    `<label class="check"><input name="week_${index}" type="checkbox">${label}</label>`).join("")}</div>
                </fieldset>
                <div id="screenshot-import" class="screenshot-import full-width" hidden>
                  <button id="screenshot-choose" type="button" aria-describedby="screenshot-help">
                    <ha-icon icon="mdi:image-search-outline" aria-hidden="true"></ha-icon> Lees screenshot
                  </button>
                  <input id="screenshot-file" type="file" accept="image/png,image/jpeg,image/webp" hidden>
                  <span id="screenshot-help" class="notice">Gebruik een scherp screenshot van de speelrijen. Je afbeelding blijft op dit apparaat.</span>
                  <div id="screenshot-status" class="notice" role="status" hidden></div>
                  <label id="screenshot-single-choice" hidden>Kies één herkend lotnummer
                    <select id="screenshot-single-select"></select>
                  </label>
                  <details id="screenshot-preview" hidden>
                    <summary>Bekijk je screenshot</summary>
                    <img id="screenshot-image" alt="Jouw screenshot met speelrijen">
                  </details>
                  <label id="screenshot-review" class="check" hidden>
                    <input type="checkbox" name="screenshot_review"> <span id="screenshot-review-text">Ik heb de ingelezen speelrijen gecontroleerd</span>
                  </label>
                </div>
                <fieldset id="game-plays" class="full-width" hidden>
                  <legend>Speelrijen</legend>
                  <div id="game-lines" class="euro-list"></div>
                  <button id="add-game-line" type="button">Speelrij toevoegen</button>
                </fieldset>
                <label id="million-codes-field" class="full-width" hidden>
                  Lotnummers
                  <textarea name="million_codes" rows="4" maxlength="1600" spellcheck="false"
                    placeholder="01234 A" aria-describedby="million-help"></textarea>
                  <span id="million-help" class="notice">Vijf cijfers en één letter per lot. Plak meerdere nummers onder elkaar.</span>
                </label>
                <fieldset id="euro-plays" class="full-width" hidden>
                  <legend>Speelrijen</legend>
                  <div id="euro-lines" class="euro-list"></div>
                  <button id="add-euro-line" type="button">Speelrij toevoegen</button>
                  <div id="euro-dates" class="euro-list"></div>
                  <button id="add-euro-date" type="button">Nog een trekkingsdatum</button>
                </fieldset>
                <label id="euro-poule-field" class="full-width" hidden>
                  Poulespel-nummers
                  <textarea name="euro_poule_codes" rows="4" maxlength="800" inputmode="numeric"
                    placeholder="Plak één of meer nummers" aria-describedby="euro-poule-help"></textarea>
                  <span id="euro-poule-help" class="notice">Plak je nummers onder elkaar of op één regel, gescheiden door spaties, komma’s of puntkomma’s.</span>
                </label>
                <label id="fraction-field">Lotdeel<select name="fraction">
                  <option value="whole">Heel lot</option>
                  <option value="ONE_FIFTH">1/5 lot</option>
                  <option value="HALF">Half lot</option>
                </select></label>
                <label id="xl-field" class="check"><input name="xl" type="checkbox"> XL</label>
                <label>Naam (optioneel)<input name="name" maxlength="50" placeholder="Bijv. Oudejaarslot"></label>
                <fieldset id="postcode-draw-field" class="full-width" hidden>
                  <legend>Trekkingen volgen</legend>
                  <div class="draw-options">
                    <label class="check"><input name="monthly" type="checkbox" checked> Maandtrekking</label>
                    ${Object.entries(POSTCODE_DRAW).filter(([kind]) => kind !== "monthly").map(([kind, label]) => `
                      <label class="check" id="option-${kind}" hidden>
                        <input name="${kind}" type="checkbox">
                        <span>${label}<span id="date-${kind}" class="subtitle"></span></span>
                      </label>`).join("")}
                  </div>
                </fieldset>
                <fieldset id="vrienden-fields" class="full-width fields" hidden disabled>
                  <legend>VriendenLoterij</legend>
                  <label>Soort deelname<select name="vrienden_kind">
                    <option value="lot">VriendenLoterij-lotnummers</option>
                    <option value="bingo">Eredivisie Bingo</option>
                  </select></label>
                  <label id="vrienden-lot-input" class="full-width">Lotnummers, één per regel
                    <textarea name="vrienden_numbers" spellcheck="false" maxlength="400" placeholder="12345-AB"></textarea>
                    <span class="notice">Uur-, dag- en weekprijzen worden vergeleken met de openbare winnaarslijst. Vul alleen lotnummers in.</span>
                  </label>
                  <fieldset id="vrienden-extra-input" class="full-width draw-options">
                    <legend>Extra trekkingen die je volgt</legend>
                    ${Object.entries(VRIENDEN_EXTRAS).map(([kind, label]) => `
                      <label class="check"><input name="vrienden_${kind}" type="checkbox">
                        <span>${label}<span id="vrienden-date-${kind}" class="subtitle"></span></span></label>`).join("")}
                  </fieldset>
                  <label id="vrienden-bingo-mode">Bingo-weken
                    <select name="vrienden_bingo_mode">
                      <option value="single">Eén week</option>
                      <option value="subscription">Doorlopend dezelfde getallen</option>
                    </select>
                  </label>
                  <label id="vrienden-bingo-date">Maandag waarop de Bingo-uitslag verschijnt
                    <input type="date" name="vrienden_bingo_date">
                  </label>
                  <label id="vrienden-bingo-input" class="full-width">De 15 getallen op je Bingokaart
                    <textarea name="vrienden_bingo" maxlength="70" placeholder="1 2 3 …"></textarea>
                    <span class="notice" id="vrienden-bingo-hint">Voeg per week elke kaart afzonderlijk toe.</span>
                  </label>
                </fieldset>
                <label id="numbers-field" class="full-width" hidden>
                  <span id="numbers-label">Lotnummers</span>
                  <textarea name="numbers" spellcheck="false" maxlength="2200"></textarea>
                </label>
              </div>
              <div id="entry-feedback" class="entry-feedback" aria-live="polite"></div>
              <div class="actions">
                <button id="submit-ticket" type="submit" class="primary">Staatslot toevoegen</button>
              </div>
            </form>
          </dialog>
          <dialog id="vrienden-personal" class="entry" aria-labelledby="vrienden-personal-title">
            <header class="entry-heading">
              <div id="vrienden-personal-logo"></div>
              <h3 id="vrienden-personal-title">Persoonlijke uitslag met IBAN</h3>
              <button id="vrienden-personal-close" type="button" aria-label="IBAN-venster sluiten">×</button>
            </header>
            <form id="vrienden-personal-form">
              <p class="notice">Home Assistant bewaart je IBAN lokaal en stuurt het rechtstreeks naar de VriendenLoterij. Doorlopend controleren begint bij de laatst gepubliceerde maandtrekking en volgt daarna nieuwe maand- en extra trekkingen.</p>
              <div class="fields">
                <label id="vrienden-iban-account-field" hidden>Opgeslagen IBAN
                  <select name="account"></select>
                </label>
                <div id="vrienden-iban-account-actions" class="full-width iban-actions" hidden>
                  <button id="vrienden-iban-add" type="button">IBAN toevoegen</button>
                  <button id="vrienden-iban-replace" type="button">Geselecteerd IBAN vervangen</button>
                </div>
                <label id="vrienden-iban-field"><span id="vrienden-iban-label">Nederlands IBAN</span>
                  <input type="password" name="iban" autocomplete="off" spellcheck="false" maxlength="60">
                </label>
                <label>Controle
                  <select name="personal_mode">
                    <option value="automatic">Doorlopend</option>
                    <option value="manual">Specifieke trekking</option>
                  </select>
                </label>
                <label id="vrienden-personal-draw" hidden>Trekking
                  <select name="draw" disabled></select>
                </label>
              </div>
              <p id="vrienden-personal-status" class="notice" role="status"></p>
              <div class="actions">
                <button id="vrienden-iban-submit" type="submit" class="primary">Doorlopende controle inschakelen</button>
                <button id="vrienden-iban-disable" type="button" hidden>Stop controle en wis IBAN</button>
              </div>
            </form>
          </dialog>
          <details class="setting" id="notifications">
            <summary><ha-icon icon="mdi:bell-outline"></ha-icon> Meldingen
              <ha-icon class="chevron" icon="mdi:chevron-down"></ha-icon></summary>
            <form id="settings-form">
              <fieldset id="notify-products">
                <legend>Meldingen voor deze loterijen</legend>
                <div id="notify-product-options" class="draw-options"></div>
              </fieldset>
              <p class="notice">Geldt voor mobiele meldingen, de prijsmelding op het beginscherm en automations.</p>
              <div class="fields">
                <label>Mobiele meldingen<select name="mode">
                  <option value="off">Uit</option>
                  <option value="all">Bij prijs én bij geen prijs</option>
                  <option value="wins">Alleen bij prijs</option>
                </select></label>
              </div>
              <p class="notice">Eén mobiele melding per nieuwe trekking, zodra je uitslag bekend is.</p>
              <fieldset id="mobile-devices">
                <legend>Apparaten voor pushmeldingen</legend>
                <div id="device-options" class="draw-options"></div>
              </fieldset>
              <p id="no-targets" class="notice" hidden>Meld je apparaten aan in de Home Assistant-app en sta meldingen toe.</p>
              <div class="preferences">
                <label class="check"><input name="overlay" type="checkbox"> Prijs tonen op beginscherm</label>
                <label class="check"><input name="sound" type="checkbox"> Kort belletje bij prijs</label>
              </div>
              <p class="notice">De prijsweergave en het belletje werken op het apparaat waarop je dashboard zichtbaar is.</p>
              <div class="actions">
                <button type="submit" class="primary">Opslaan</button>
                <button id="preview" type="button">Test op dit scherm</button>
                <button id="preview-mobile" type="button" disabled>Stuur testmelding</button>
              </div>
              <p id="preview-status" class="notice" role="status" hidden></p>
            </form>
          </details>
          <details class="setting" id="display">
            <summary><ha-icon icon="mdi:eye-outline"></ha-icon> Weergave
              <ha-icon class="chevron" icon="mdi:chevron-down"></ha-icon></summary>
            <div class="display-preferences">
              <label class="check"><input id="show-prize-amount" type="checkbox"> Prijs tonen in het overzicht</label>
              <p class="notice">Zet dit uit om prijzen alleen bij het openen van een lot te zien.</p>
              <p class="notice" id="show-prize-status" role="status" hidden></p>
            </div>
          </details>
          </div>
        </main>
      </div>`;
    this.$ = (id) => this.shadowRoot.getElementById(id);
    this.ticketForm = this.$("ticket-form");
    this.settingsForm = this.$("settings-form");
    this.showPrizes = false;
    this.prizePreferenceRevision = 0;
    this.onLocationChange = () => {
      if (this.lastSnapshot) this.render(this.lastSnapshot);
    };
    this.$("show-prize-amount").addEventListener("change", (event) => this.savePrizePreference(event.target));
    for (const product of Object.keys(PRODUCT)) {
      const art = brandLogo(product, `hero-ticket ${product}`);
      art.id = `hero-${product}`;
      art.hidden = product !== "staats" && product !== "postcode";
      this.$("hero-art").append(art);
    }
    this.ticketForm.elements.vrienden_kind.addEventListener("change", () => this.updateForm());
    this.ticketForm.elements.vrienden_bingo_mode.addEventListener("change", () => this.updateForm());
    this.$("vrienden-personal-close").addEventListener("click", () => this.$("vrienden-personal").close());
    this.$("vrienden-personal").addEventListener("close", () => {
      this.$("vrienden-personal-form").elements.iban.value = "";
    });
    this.$("vrienden-personal-form").addEventListener("submit", (event) => this.submitPersonal(event));
    this.$("vrienden-personal-form").elements.personal_mode.addEventListener("change", () => this.updatePersonalMode());
    const personalAccount = this.$("vrienden-personal-form").elements.account;
    personalAccount.addEventListener("change", () => this.updatePersonalForm());
    this.$("vrienden-iban-add").addEventListener("click", () => {
      personalAccount.value = "";
      this.updatePersonalForm();
    });
    this.$("vrienden-iban-replace").addEventListener("click", () => this.updatePersonalForm(true));

    this.$("vrienden-iban-disable").addEventListener("click", () => this.disablePersonal());
    this.ticketForm.elements.lot_type.addEventListener("change", () => this.updateForm());
    this.ticketForm.elements.euro_kind.addEventListener("change", () => this.updateForm());
    this.ticketForm.elements.euro_play_mode.addEventListener("change", () => this.updateForm());
    this.ticketForm.elements.euro_weekdays.addEventListener("change", () => this.updateForm());
    this.ticketForm.elements.play_mode.addEventListener("change", () => this.updateForm());
    this.ticketForm.elements.draw_date.addEventListener("change", () => this.updateForm());
    this.$("screenshot-choose").addEventListener("click", () => this.$("screenshot-file").click());
    this.$("screenshot-single-select").addEventListener("change", (event) => {
      if (!event.target.value) return;
      this.ticketForm.elements.number.value = event.target.value;
      this.ticketForm.elements.screenshot_review.checked = false;
    });
    this.$("screenshot-file").addEventListener("change", (event) => {
      const file = event.target.files?.[0];
      event.target.value = "";
      if (file) this.importScreenshot(file);
    });
    this.$("add-game-line").addEventListener("click", () =>
      this.appendGameLine(this.ticketForm.elements.product.value)?.querySelector("input").focus());
    this.$("add-euro-line").addEventListener("click", () => this.appendEuroLine().querySelector("input").focus());
    this.$("add-euro-date").addEventListener("click", () => this.appendEuroDate().querySelector("select").focus());
    const entry = this.$("add");
    this.$("close-entry").addEventListener("click", () => entry.close());
    entry.addEventListener("cancel", (event) => { if (this.busy) event.preventDefault(); });
    entry.addEventListener("close", () => {
      this.clearScreenshot();
      this.editingPostcode = false;
      this.ticketForm.elements.number.readOnly = false;
      this.$("entry-feedback").textContent = "";
    });
    this.settingsForm.elements.mode.addEventListener("change", () => this.updateTarget());
    this.$("mobile-devices").addEventListener("change", () => this.updateTarget());
    this.settingsForm.addEventListener("submit", (event) => this.saveSettings(event));
    this.ticketForm.addEventListener("submit", (event) => this.addTicket(event));
    this.$("refresh").addEventListener("click", () => this.send("refresh"));
    this.$("choose-lotteries").addEventListener("click", () => this.chooseLotteries());
    this.$("close-visibility").addEventListener("click", () => this.$("visibility").close());
    this.$("visibility-form").addEventListener("submit", (event) => this.saveVisibility(event));
    this.$("visibility").addEventListener("cancel", (event) => { if (this.busy) event.preventDefault(); });
    this.$("preview").addEventListener("click", () => {
      showCelebration(examplePrize(this.previewProduct, this.showPrizes));
      const sound = this.settingsForm.elements.sound.checked;
      if (sound) playChime().catch(() => this.feedback("Je browser blokkeert het geluid.", true));
    });
    this.$("preview-mobile").addEventListener("click", () => this.sendTestNotification());
    this.setConfig({});
  }

  setConfig(config) {
    this.config = config;
    this.$("page-title").textContent = config.title || "Nederlandse Loterijen";
  }

  static getStubConfig() { return {}; }
  getCardSize() { return 6; }

  set hass(hass) {
    const changed = this._hass?.connection !== hass.connection;
    this._hass = hass;
    if (changed && this.isConnected) this.load();
  }

  connectedCallback() {
    window.addEventListener("location-changed", this.onLocationChange);
    window.addEventListener("popstate", this.onLocationChange);
    if (this._hass) this.load();
    this.timer = window.setInterval(() => this.load(), 20000);
  }

  disconnectedCallback() {
    window.removeEventListener("location-changed", this.onLocationChange);
    window.removeEventListener("popstate", this.onLocationChange);
    window.clearInterval(this.timer);
    this.clearScreenshot();
  }

  prepareEntry(product, savedDraws = null) {
    const editing = savedDraws !== null;
    this.editingPostcode = editing;
    this.previewProduct = product;
    this.ticketForm.reset();
    this.clearScreenshot();
    this.$("game-lines").replaceChildren();
    this.$("euro-lines").replaceChildren();
    this.$("euro-dates").replaceChildren();
    this.$("add-euro-date").disabled = false;
    const form = this.ticketForm.elements;
    form.product.value = product;
    form.number.readOnly = editing;
    const title = editing ? "Trekkingen wijzigen" : ADD_TITLE[product];
    this.$("entry-title").textContent = title;
    this.$("entry-provider").textContent = PRODUCT[product];
    this.$("entry-logo").replaceChildren(brandLogo(product, `brand-tile ${product}`, true));
    this.$("submit-ticket").textContent = editing ? "Trekkingen opslaan" : title;
    this.$("entry-feedback").textContent = "";
    if (product === "postcode") {
      const today = amsterdamDate();
      const upcoming = upcomingPostcodeDraws(today);
      for (const kind of Object.keys(POSTCODE_DRAW).filter((kind) => kind !== "monthly")) {
        const draw = upcoming.get(kind);
        const available = Boolean(draw && today <= draw.date);
        const saved = Boolean(savedDraws?.has(kind));
        this.$(`option-${kind}`).hidden = !available && !saved;
        this.$(`date-${kind}`).textContent = available ? POSTCODE_DATE_LABEL.format(new Date(draw.date)) :
          (saved ? "Opgeslagen keuze" : "");
      }
    } else if (product === "vrienden") {
      const today = amsterdamDate();
      const monday = new Date(`${today}T12:00:00Z`);
      monday.setUTCDate(monday.getUTCDate() + ((8 - monday.getUTCDay()) % 7));
      form.vrienden_bingo_date.value = monday.toISOString().slice(0, 10);
      for (const kind of Object.keys(VRIENDEN_EXTRAS)) {
        const draw = this.lastSnapshot?.vrienden_draws?.find((round) => round.key === kind && round.publication >= today);
        this.$(`vrienden-date-${kind}`).textContent = draw
          ? `Uitslag ${POSTCODE_DATE_LABEL.format(new Date(draw.publication))}` : "";
      }
    } else {
      form.draw_date.replaceChildren(new Option("Kies een trekking", ""));
      if (NUMBER_GAMES[product]) {
        fillNumberGameDates(form.draw_date, product);
        form.through.replaceChildren(new Option("Kies de laatste trekking", ""));
        fillNumberGameDates(form.through, product);
        if (product !== "miljoenenspel") this.appendGameLine(product);
      } else {
        const fill = product === "eurojackpot" ? fillEurojackpotDates : fillDrawSelect;
        fill(form.draw_date);
        if (product === "eurojackpot") this.appendEuroLine();
      }
    }
    this.updateForm();
    return form;
  }

  openAdd(product) {
    const form = this.prepareEntry(product);
    this.$("add").showModal();
    const first = NUMBER_GAMES[product] ? form.draw_date : (product === "eurojackpot" ? form.euro_kind : form.number);
    first.focus();
  }

  clearScreenshot() {
    this.screenshotController?.abort();
    this.screenshotController = null;
    if (this.screenshotURL) URL.revokeObjectURL(this.screenshotURL);
    this.screenshotURL = "";
    this.screenshotKind = null;
    this.screenshotPreviewKind = null;
    this.screenshotDrafts = new Set();
    this.$("screenshot-image").removeAttribute("src");
    this.$("screenshot-preview").hidden = true;
    this.$("screenshot-preview").open = false;
    this.$("screenshot-review").hidden = true;
    const review = this.ticketForm.elements.screenshot_review;
    review.checked = false;
    review.required = false;
    review.disabled = true;
    this.$("screenshot-file").value = "";
    this.$("screenshot-single-choice").hidden = true;
    this.$("screenshot-single-select").replaceChildren();
    this.$("screenshot-choose").disabled = false;
    this.screenshotStatus("");
  }

  screenshotStatus(message) {
    const status = this.$("screenshot-status");
    status.textContent = message;
    status.hidden = !message;
  }

  async importScreenshot(file) {
    const form = this.ticketForm.elements;
    const game = this.screenshotKind;
    const numberType = SCREENSHOT_NUMBER_TYPES[game];
    if (this.$("screenshot-import").hidden || this.screenshotController) return;
    const controller = new AbortController();
    this.screenshotController = controller;
    this.$("screenshot-choose").disabled = true;
    this.screenshotStatus("Tekstherkenning voorbereiden…");
    try {
      const { readScreenshot } = await import(SCREENSHOT_MODULE);
      if (controller.signal.aborted) return;
      const { rows, fields } = await readScreenshot(file, game, controller, (progress) => {
        if (this.screenshotController === controller) this.screenshotStatus(`Screenshot uitlezen… ${progress}%`);
      });
      if (this.screenshotController !== controller || this.$("screenshot-import").hidden) return;
      if (!rows.length) {
        this.screenshotStatus(game === "vrienden-bingo" ?
          "Geen kaart met 15 verschillende getallen gevonden. Snijd het screenshot bij tot één Bingokaart of vul de getallen zelf in." :
          numberType ?
            `Geen ${numberType[0]} gevonden. Snijd het screenshot bij tot de ${numberType[1]} of vul ze handmatig in.` :
            "Geen volledige speelrij gevonden. Snijd het screenshot bij tot de getallen of vul ze handmatig in.");
        return;
      }
      const suggestions = new Set();
      const filled = this.fillScreenshotRows(game, rows, suggestions);
      if (game === "staats" || game === "staats-bundle") {
        if (fields.date && [...form.draw_date.options].some((option) => option.value === fields.date && !option.disabled)) {
          form.draw_date.value = fields.date;
          suggestions.add("trekkingsdatum");
        }
        if (fields.fraction && game === "staats") {
          form.fraction.value = fields.fraction;
          suggestions.add("lotdeel");
        }
        if (fields.xl !== undefined) {
          form.xl.checked = fields.xl;
          suggestions.add("XL");
        }
      }
      const proposed = suggestions.size ? ` Voorgesteld: ${[...suggestions].join(", ")}.` : "";
      if (!filled && !suggestions.size) {
        this.screenshotStatus(numberType ?
          "Geen extra nummers toegevoegd. De herkende nummers staan al in het veld of het veld zit vol." :
          "De lijst zit vol. Verwijder eerst een lege of overbodige speelrij.");
        return;
      }
      if (this.screenshotURL) URL.revokeObjectURL(this.screenshotURL);
      this.screenshotURL = URL.createObjectURL(file);
      this.screenshotPreviewKind = game;
      this.screenshotDrafts.add(game);
      this.$("screenshot-image").src = this.screenshotURL;
      this.$("screenshot-preview").hidden = false;
      this.$("screenshot-review").hidden = false;
      form.screenshot_review.disabled = false;
      form.screenshot_review.required = true;
      form.screenshot_review.checked = false;
      if (numberType) {
        const summary = !filled ? "Lotnummers staan al in het veld." :
          (filled === 1 ? `1 ${numberType[0]} ingevuld.` : `${filled} ${numberType[1]} ingevuld.`);
        const details = {
          poule: "Controleer de nummers op je screenshot.",
          staats: rows.length > 1 ? "Er staan meer lotnummers op dit screenshot. Kies het lot dat je wilt opslaan." :
            "Controleer de trekking, het lotdeel en of je met XL meespeelt.",
          "staats-bundle": "Controleer of alle lotnummers van je bundel compleet zijn. Je kunt nog een screenshot toevoegen.",
          miljoenenspel: "Controleer de cijfers, de eindletters en de trekkingsdatum.",
          vrienden: "Controleer de vijf cijfers en twee eindletters per lotnummer.",
        };
        const dateHint = fields.date && !suggestions.has("trekkingsdatum") ?
          " De herkende trekkingsdatum staat niet in de lijst." : "";
        this.screenshotStatus(`${summary}${proposed}${dateHint} ${details[game]}`);
      } else if (game === "vrienden-bingo") {
        this.screenshotStatus("15 bingogetallen ingevuld. Vergelijk ze met je kaart en kies de juiste Bingo-uitslagdatum.");
      } else {
        const summary = filled === 1 ? "1 speelrij ingevuld." : `${filled} speelrijen ingevuld.`;
        const limit = filled < rows.length ? " De lijst heeft de maximale lengte bereikt." : "";
        const options = {
          lotto: "Stel de trekkingsdatum en Lotto XL of Super Zaterdag zelf in.",
          luckyday: "Kies de trekkingsdatum en controleer de inleg en het Bonusspel per lot.",
          eurojackpot: "Kies zelf de trekkingsdatum of trekkingsdatums.",
        };
        this.screenshotStatus(`${summary}${limit}${proposed} Controleer of alle getallen en speelrijen kloppen. ${options[game]}`);
      }
    } catch (error) {
      if (this.screenshotController === controller) {
        const message = error?.name === "EncodingError" ? "Deze afbeelding kon niet worden geopend." :
          error instanceof Error && !["TypeError", "SecurityError"].includes(error.name) &&
          /^(Kies |Deze |Het uitlezen )/.test(error.message) ? error.message :
          "Het screenshot kon niet worden uitgelezen. Probeer een ander screenshot of vul de speelrijen handmatig in.";
        this.screenshotStatus(message);
      }
    } finally {
      if (this.screenshotController === controller) {
        this.screenshotController = null;
        this.$("screenshot-choose").disabled = false;
      }
    }
  }

  fillScreenshotRows(game, rows, suggestions) {
    const form = this.ticketForm.elements;
    if (game === "staats") {
      const picker = this.$("screenshot-single-select");
      form.number.value = rows[0];
      picker.replaceChildren(...rows.map((code) => new Option(code, code)));
      this.$("screenshot-single-choice").hidden = rows.length < 2;
      return 1;
    }
    if (game === "vrienden-bingo") {
      form.vrienden_bingo.value = rows[0].numbers.join(" ");
      return 1;
    }
    if (SCREENSHOT_NUMBER_TYPES[game]) {
      const [field, separator, maximum] = {
        poule: [form.euro_poule_codes, /[\s,;]+/, 30],
        "staats-bundle": [form.numbers, /[\r\n,;]+/, BUNDLE[form.lot_type.value]?.[1]],
        miljoenenspel: [form.million_codes, /[\r\n,;]+/, 100],
        vrienden: [form.vrienden_numbers, /[\r\n,;]+/, 30],
      }[game];
      const existing = field.value.split(separator).map((code) => code.trim()).filter(Boolean);
      const canonical = (code) => code.replace(game === "vrienden" ? /[\s–—-]+/g : /\s+/g, "").toUpperCase();
      const known = new Set(existing.map(canonical));
      const additions = rows.filter((code) => !known.has(canonical(code))).slice(0, Math.max(0, maximum - existing.length));
      if (additions.length) field.value = [...existing, ...additions].join("\n");
      return additions.length;
    }
    const lotto = game === "lotto";
    const standardRows = lotto || game === "luckyday";
    const list = this.$(standardRows ? "game-lines" : "euro-lines");
    const slots = [...list.children].filter((row) => {
      if (!standardRows) return [...row.querySelectorAll("input")].every((input) => input.value === "");
      return !row.querySelector(".game-numbers").value.trim() && (!lotto || (
        row.querySelector(".lotto-variant").value === "regular" && !row.querySelector(".lotto-xl input").checked &&
        row.querySelector(".lotto-draw select").value === "both"
      ));
    });
    const maximum = standardRows ? 30 : 100;
    const available = maximum - list.childElementCount + slots.length;
    const selected = rows.slice(0, available);
    for (const { numbers, bonus, stake } of selected) {
      const row = slots.shift() ?? (standardRows ? this.appendGameLine(game) : this.appendEuroLine());
      if (standardRows) {
        row.querySelector(".game-numbers").value = numbers.join(" ");
        if (game === "luckyday") {
          const stakeInput = row.querySelector(".game-stake select");
          const bonusInput = row.querySelector(".lucky-bonus input");
          const nextStake = stake ?? Number(stakeInput.value);
          const nextBonus = bonus ?? bonusInput.checked;
          if (!nextBonus || nextStake <= 450) {
            if (stake !== undefined) {
              stakeInput.value = String(stake);
              suggestions.add("inleg");
            }
            if (bonus !== undefined) {
              bonusInput.checked = bonus;
              bonusInput.dispatchEvent(new Event("change"));
              suggestions.add("Bonusspel");
            }
          }
        }
      } else {
        const values = [...numbers, ...bonus];
        [...row.querySelectorAll("input")].forEach((input, index) => { input.value = values[index]; });
      }
    }
    return selected.length;
  }

  appendGameLine(product) {
    const list = this.$("game-lines");
    if (list.childElementCount >= 30) return null;
    const row = element("div", "", "euro-line");
    const isLotto = product === "lotto";
    const stakeOptions = Array.from({ length: 15 }, (_, index) => {
      const cents = (index + 1) * 150;
      return `<option value="${cents}">${EURO_CURRENCY.format(cents / 100)}</option>`;
    }).join("");
    row.innerHTML = `
      <div class="euro-line-head"><strong class="row-title"></strong></div>
      <label>Getallen <input class="game-numbers" required maxlength="45" spellcheck="false"
        inputmode="text" placeholder="${isLotto ? "Bijv. 5 8 19 25 32 42" : "Bijv. 4 25 61"}">
        <span class="notice game-number-hint"></span>
      </label>
      <div class="fields">
        ${isLotto ? `<label>Spelvorm<select class="lotto-variant">
          <option value="regular">Lotto (6 getallen)</option>
          <option value="four">Lotto 4/5 (4 getallen)</option>
          <option value="five">Lotto 4/5 (5 getallen)</option>
        </select></label>
        <label class="lotto-draw">Op Super Zaterdag<select>
          <option value="both">Beide trekkingen</option>
          <option value="first">Alleen de eerste trekking</option>
          <option value="second">Alleen de tweede trekking</option>
        </select></label>
        <label class="check lotto-xl"><input type="checkbox"> Ook Lotto XL</label>` :
        '<label class="check lucky-bonus"><input type="checkbox"> Ook Bonusspel</label>'}
        <label class="game-stake">Inleg per trekking, zonder extra spel<select>${stakeOptions}</select></label>
      </div>`;
    const heading = row.querySelector(".euro-line-head");
    const remove = element("button", "Verwijder");
    remove.type = "button";
    remove.addEventListener("click", () => {
      row.remove();
      this.updateGameLines();
      this.$("add-game-line").focus();
    });
    heading.append(remove);
    row.querySelector(".lotto-variant")?.addEventListener("change", () => this.updateGameLines());
    const bonus = row.querySelector(".lucky-bonus input");
    const stake = row.querySelector(".game-stake select");
    if (bonus) {
      const adjustStake = () => {
        for (const item of stake.options) item.disabled = bonus.checked && Number(item.value) > 450;
        if (bonus.checked && Number(stake.value) > 450) stake.value = "450";
      };
      bonus.addEventListener("change", adjustStake);
    }
    list.append(row);
    this.updateGameLines();
    return row;
  }

  updateGameLines() {
    const form = this.ticketForm.elements;
    const rows = [...this.$("game-lines").children];
    const superOptions = form.play_mode.value !== "single" ||
      (form.draw_date.value && isSuperSaturday(new Date(form.draw_date.value)));
    rows.forEach((row, index) => {
      row.querySelector(".row-title").textContent = `${form.product.value === "lotto" ? "Speelrij" : "Lot"} ${index + 1}`;
      row.querySelector("button").hidden = rows.length === 1;
      const variant = row.querySelector(".lotto-variant")?.value;
      const count = { regular: 6, four: 4, five: 5 }[variant];
      row.querySelector(".game-number-hint").textContent = count ?
        `${count} verschillende getallen van 1 t/m 45` : "1 t/m 10 verschillende getallen van 1 t/m 80";
      if (variant) {
        row.querySelector(".lotto-xl").hidden = variant !== "regular";
        row.querySelector(".game-stake").hidden = variant === "regular";
        row.querySelector(".lotto-draw").hidden = !superOptions;
      }
    });
    this.$("add-game-line").disabled = rows.length >= 30;
  }

  appendEuroLine() {
    const list = this.$("euro-lines");
    const row = element("div", "", "euro-line");
    row.innerHTML = `
      <div class="euro-line-head"><strong class="row-title"></strong></div>
      <div class="euro-numbers">
        <div><label>Vijf getallen van 1 t/m 50</label>
          <div class="number-picks">${eurojackpotInputs("euro_number", 5, 50, "Getal")}</div></div>
        <div><label>Twee bonusgetallen van 1 t/m 12</label>
          <div class="number-picks bonus">${eurojackpotInputs("euro_bonus", 2, 12, "Bonusgetal")}</div></div>
      </div>`;
    for (const input of row.querySelectorAll("input")) input.required = true;
    if (list.childElementCount) {
      const remove = element("button", "Verwijder");
      remove.type = "button";
      remove.addEventListener("click", () => {
        row.remove();
        this.updateEuroLines();
        this.$("add-euro-line").focus();
      });
      row.querySelector(".euro-line-head").append(remove);
    }
    list.append(row);
    this.updateEuroLines();
    return row;
  }

  updateEuroLines() {
    const rows = [...this.$("euro-lines").children];
    rows.forEach((row, index) => {
      row.querySelector(".row-title").textContent = `Speelrij ${index + 1}`;
      row.querySelector("button")?.setAttribute("aria-label", `Verwijder speelrij ${index + 1}`);
    });
    this.$("add-euro-line").disabled = rows.length >= 100;
  }

  appendEuroDate() {
    const list = this.$("euro-dates");
    const row = element("div", "", "euro-date");
    const select = element("select");
    select.setAttribute("aria-label", "Extra trekkingsdatum");
    select.required = true;
    select.append(new Option("Kies nog een trekking", ""));
    fillEurojackpotDates(select);
    const remove = element("button", "Verwijder");
    remove.type = "button";
    remove.setAttribute("aria-label", "Verwijder extra trekkingsdatum");
    remove.addEventListener("click", () => {
      row.remove();
      this.$("add-euro-date").disabled = false;
      this.$("add-euro-date").focus();
    });
    row.append(select, remove);
    list.append(row);
    this.$("add-euro-date").disabled = list.childElementCount >= 23;
    return row;
  }

  editPostcode(tickets) {
    const active = new Set(tickets.filter((ticket) => ticket.active !== false).map(
      (ticket) => ticket.draw_kind || "monthly",
    ));
    const form = this.prepareEntry("postcode", active);
    form.number.value = tickets[0].number;
    form.name.value = tickets.find((ticket) => ticket.name)?.name || "";
    for (const kind of Object.keys(POSTCODE_DRAW)) form[kind].checked = active.has(kind);
    this.$("add").showModal();
    form.monthly.focus();
  }

  updateForm() {
    const state = this.ticketForm.elements;
    const staats = state.product.value === "staats";
    const eurojackpot = state.product.value === "eurojackpot";
    const numberGame = Boolean(NUMBER_GAMES[state.product.value]);
    const million = state.product.value === "miljoenenspel";
    const postcode = state.product.value === "postcode";
    const vrienden = state.product.value === "vrienden";
    const bingo = vrienden && state.vrienden_kind.value === "bingo";
    this.$("vrienden-fields").hidden = !vrienden;
    this.$("vrienden-fields").disabled = !vrienden;
    this.$("vrienden-lot-input").hidden = bingo;
    this.$("vrienden-extra-input").hidden = bingo;
    this.$("vrienden-bingo-mode").hidden = !bingo;
    this.$("vrienden-bingo-date").hidden = !bingo;
    this.$("vrienden-bingo-hint").textContent = state.vrienden_bingo_mode.value === "subscription"
      ? "Vergelijk elke week je officiële kaart. Een match met vaste getallen is nog geen bevestigde prijs."
      : "Voeg per week elke kaart afzonderlijk toe.";
    this.$("vrienden-bingo-input").hidden = !bingo;
    state.vrienden_numbers.required = vrienden && !bingo;
    state.vrienden_bingo_date.required = bingo;
    state.vrienden_bingo.required = bingo;
    const poule = eurojackpot && state.euro_kind.value === "poule";
    const euroPlays = eurojackpot && !poule;
    const euroRecurring = euroPlays && state.euro_play_mode.value === "subscription";
    const bundle = staats && BUNDLE[state.lot_type.value];
    const screenshotKind = {
      eurojackpot: poule ? "poule" : "eurojackpot", staats: bundle ? "staats-bundle" : "staats",
      lotto: "lotto", luckyday: "luckyday", miljoenenspel: "miljoenenspel",
      vrienden: bingo ? "vrienden-bingo" : "vrienden",
    }[state.product.value] || null;
    this.$("screenshot-import").hidden = !screenshotKind;
    if (this.screenshotKind !== screenshotKind) {
      this.screenshotKind = screenshotKind;
      this.screenshotController?.abort();
      this.screenshotController = null;
      this.$("screenshot-choose").disabled = false;
      this.screenshotStatus("");
      this.$("screenshot-preview").hidden = !screenshotKind || this.screenshotPreviewKind !== screenshotKind;
      const numberType = SCREENSHOT_NUMBER_TYPES[screenshotKind];
      const field = numberType?.[1] || (bingo ? "15 getallen op één Bingokaart" : "speelrijen");
      this.$("screenshot-help").textContent = `Gebruik een scherp screenshot van de ${field}. Je afbeelding blijft op dit apparaat.`;
      const reviewLabel = ["staats", "staats-bundle", "luckyday"].includes(screenshotKind) ? "gegevens" :
        (bingo ? "15 bingogetallen" : field);
      this.$("screenshot-review-text").textContent = `Ik heb de ingelezen ${reviewLabel} gecontroleerd`;
      this.$("screenshot-single-choice").hidden = screenshotKind !== "staats" ||
        this.$("screenshot-single-select").options.length < 2;
      const review = Boolean(this.screenshotDrafts.has(screenshotKind));
      this.$("screenshot-review").hidden = !review;
      state.screenshot_review.disabled = !review;
      state.screenshot_review.required = review;
      state.screenshot_review.checked = false;
    }
    this.$("number-label").textContent = staats ? "Lotnummer" : "Postcode";
    state.number.placeholder = staats ? "AB 12345" : "1234 AB";
    state.name.placeholder = numberGame ? "Bijv. Mijn zaterdagloten" :
      (eurojackpot ? "Bijv. Vrijdaglot" : (staats ? "Bijv. Oudejaarslot" : "Bijv. Thuis"));
    state.draw_date.required = staats || euroPlays || numberGame;
    state.number.required = !bundle && !eurojackpot && !numberGame && !vrienden;
    const isRange = numberGame && state.play_mode.value === "range";
    state.through.required = isRange;
    state.through.disabled = !isRange;
    if (isRange) {
      for (const option of state.through.options) option.disabled = Boolean(option.value && option.value < state.draw_date.value);
      if (state.through.selectedOptions[0]?.disabled) state.through.value = "";
    }
    this.$("game-mode-field").hidden = !numberGame;
    this.$("game-end-field").hidden = !isRange;
    this.$("game-weekdays").hidden = state.product.value !== "luckyday" || state.play_mode.value !== "subscription";
    this.$("game-plays").hidden = !numberGame || million;
    this.$("game-plays").disabled = !numberGame || million;
    this.$("million-codes-field").hidden = !million;
    state.million_codes.disabled = !million;
    state.million_codes.required = million;
    if (numberGame && !million) this.updateGameLines();
    state.numbers.required = Boolean(bundle);
    this.$("lot-type-field").hidden = !staats;
    this.$("postcode-draw-field").hidden = !postcode;
    this.$("number-field").hidden = Boolean(bundle) || eurojackpot || numberGame || vrienden;
    this.$("numbers-field").hidden = !bundle;
    this.$("numbers-label").textContent = bundle ? `${bundle[1]} lotnummers, één per regel` : "Lotnummers";
    this.$("fraction-field").hidden = !staats || Boolean(bundle);
    this.$("draw-field").hidden = !state.draw_date.required;
    this.$("draw-label").textContent = euroRecurring ? "Eerste trekking" : "Trekkingsdatum";
    this.$("xl-field").hidden = !staats;
    this.$("euro-kind-field").hidden = !eurojackpot;
    this.$("euro-mode-field").hidden = !euroPlays;
    this.$("euro-weekdays-field").hidden = !euroRecurring;
    if (eurojackpot) {
      const weekdays = EURO_WEEKDAYS[state.euro_weekdays.value];
      for (const option of state.draw_date.options) {
        option.disabled = Boolean(euroRecurring && option.value && !weekdays.includes((new Date(option.value).getUTCDay() + 6) % 7));
      }
      if (euroRecurring && (!state.draw_date.value || state.draw_date.selectedOptions[0]?.disabled)) {
        const today = amsterdamDate();
        state.draw_date.value = [...state.draw_date.options].find((option) => !option.disabled && option.value >= today)?.value || "";
      }
    }
    this.$("add-euro-date").hidden = euroRecurring;
    this.$("euro-dates").hidden = euroRecurring;
    for (const select of this.$("euro-dates").querySelectorAll("select")) select.disabled = euroRecurring;
    this.$("euro-poule-field").hidden = !poule;
    state.euro_poule_codes.required = poule;
    state.euro_poule_codes.disabled = !poule;
    const euroFields = this.$("euro-plays");
    euroFields.hidden = !euroPlays;
    euroFields.disabled = !euroPlays;
  }

  updateTarget() {
    const devices = this.$("mobile-devices");
    devices.disabled = this.settingsForm.elements.mode.value === "off";
    this.$("preview-mobile").disabled = this.testingMobile || devices.disabled ||
      !this.selectedDevices().some((device) => this.availableDevices.has(device.value));
  }

  selectedDevices() {
    return [...this.$("device-options").querySelectorAll("input:checked")];
  }

  async sendTestNotification() {
    if (this.testingMobile || this.$("mobile-devices").disabled || !this._hass) return;
    const devices = this.selectedDevices().filter(({ value }) => this.availableDevices.has(value));
    if (!devices.length) return;
    const action = exampleNotification(this.previewProduct, this.settingsForm.elements.sound.checked);
    const status = this.$("preview-status");
    status.hidden = false;
    this.testingMobile = true;
    this.updateTarget();
    status.textContent = "Testmeldingen verzenden…";
    try {
      const results = await Promise.allSettled(devices.map(async ({ value }) =>
        this._hass.callService("notify", value, action),
      ));
      const sent = devices.filter((_, index) => results[index].status === "fulfilled");
      const failed = devices.filter((_, index) => results[index].status === "rejected");
      const names = (items) => items.map(({ value }) => deviceName(value)).join(", ");
      status.textContent = [
        sent.length ? `Testmelding verstuurd naar ${names(sent)}. Tik op de melding om het voorbeeld te openen.` : "",
        failed.length ? `Versturen mislukt voor ${names(failed)}.` : "",
      ].filter(Boolean).join(" ");
    } finally {
      this.testingMobile = false;
      this.updateTarget();
    }
  }

  async load() {
    if (!this._hass || this.busy) return;
    const connection = this._hass.connection;
    try {
      const revision = this.prizePreferenceRevision;
      const [snapshot, preference] = await Promise.all([
        this._hass.callWS({ type: "mijn_loten/state" }),
        this._hass.callWS({ type: "frontend/get_user_data", key: PRIZE_PREFERENCE }).catch(() => undefined),
      ]);
      if (!this.busy && connection === this._hass.connection) {
        if (preference && revision === this.prizePreferenceRevision && !this.savingPrizePreference) {
          this.showPrizes = preference.value === true;
        }
        this.render(snapshot);
        this.$("load-feedback").textContent = "";
      }
    } catch (error) {
      if (!this.busy && connection === this._hass.connection) {
        this.$("load-feedback").textContent = readableMessage(
          error, "De loten en uitslagen konden niet worden geladen. Probeer het opnieuw.",
        );
      }
    }
  }

  async savePrizePreference(checkbox) {
    const show = checkbox.checked;
    const status = this.$("show-prize-status");
    this.prizePreferenceRevision += 1;
    this.savingPrizePreference = checkbox.disabled = true;
    status.hidden = true;
    try {
      await this._hass.callWS({ type: "frontend/set_user_data", key: PRIZE_PREFERENCE, value: show });
      this.showPrizes = show;
      if (this.lastSnapshot) this.render(this.lastSnapshot);
      status.textContent = "Weergave opgeslagen.";
    } catch (error) {
      checkbox.checked = this.showPrizes;
      status.textContent = readableMessage(error, "De weergave kon niet worden opgeslagen.");
    } finally {
      this.savingPrizePreference = checkbox.disabled = false;
      status.hidden = false;
    }
  }

  feedback(message, error = false) {
    const inForm = this.$("add").open || this.$("visibility").open;
    const node = this.$(this.$("add").open ? "entry-feedback" :
      (this.$("visibility").open ? "visibility-feedback" : "feedback"));
    node.textContent = readableMessage(message, error ? "De actie is mislukt. Probeer het opnieuw." : "");
    node.className = [inForm ? "entry-feedback" : "", error ? "error" : "notice"].filter(Boolean).join(" ");
  }

  async send(command, fields = {}, message = "") {
    if (this.busy || !this._hass) return false;
    this.busy = true;
    const buttons = this.shadowRoot.querySelectorAll("button:not(:disabled)");
    buttons.forEach((button) => { button.disabled = true; });
    this.feedback(fields.euro_poule_codes ? "Poulespel-nummers controleren…" :
      (command === "refresh" ? "Uitslagen controleren…" : ""));
    try {
      this.render(await this._hass.callWS({ type: `mijn_loten/${command}`, ...fields }), command === "settings");
      this.$("load-feedback").textContent = "";
      this.feedback(message);
      return true;
    } catch (error) {
      this.feedback(readableMessage(error, command === "refresh"
        ? "De uitslagen konden niet worden gecontroleerd. Probeer het opnieuw."
        : "De actie is mislukt. Probeer het opnieuw."), true);
      return false;
    } finally {
      this.busy = false;
      buttons.forEach((button) => { button.disabled = false; });
      if (this.settingsInitialized) this.updateTarget();
    }
  }

  async addTicket(event) {
    event.preventDefault();
    if (this.screenshotController) {
      this.screenshotStatus("Wacht even tot het screenshot is uitgelezen.");
      return;
    }
    const form = this.ticketForm.elements;
    if (form.screenshot_review.required && !form.screenshot_review.checked) {
      this.screenshotStatus("Controleer en bevestig eerst de ingelezen gegevens.");
      return;
    }
    const fields = { product: form.product.value, name: form.name.value };
    if (fields.product === "vrienden") {
      fields.vrienden_kind = form.vrienden_kind.value;
      if (fields.vrienden_kind === "bingo") {
        const values = form.vrienden_bingo.value.trim().split(/[\s,;·-]+/).filter(Boolean);
        if (values.length !== 15 || values.some((value) => !/^\d{1,2}$/.test(value))) {
          this.feedback("Vul 15 verschillende getallen in, gescheiden door spaties of komma’s.", true);
          return;
        }
        fields.vrienden_bingo = values.map(Number);
        fields.play_mode = form.vrienden_bingo_mode.value;
        fields.draw_date = form.vrienden_bingo_date.value;
      } else {
        fields.numbers = form.vrienden_numbers.value.trim().split(/[\r\n,;]+/).map((value) => value.trim()).filter(Boolean);
        fields.vrienden_extras = Object.keys(VRIENDEN_EXTRAS).filter((kind) => form[`vrienden_${kind}`].checked);
      }
      if (await this.send("add", fields)) this.closeEntry("VriendenLoterij-deelname toegevoegd.");
      return;
    }
    if (fields.product === "staats") {
      Object.assign(fields, { draw_date: form.draw_date.value, lot_type: form.lot_type.value, xl: form.xl.checked });
      if (BUNDLE[fields.lot_type]) {
        fields.numbers = form.numbers.value.split(/[\r\n,;]+/).map((value) => value.trim()).filter(Boolean);
      } else {
        fields.number = form.number.value;
        fields.fraction = form.fraction.value;
      }
    } else if (fields.product === "eurojackpot") {
      fields.euro_kind = form.euro_kind.value;
      if (fields.euro_kind === "poule") {
        const codes = form.euro_poule_codes.value.split(/[\s,;]+/).filter(Boolean);
        if (!codes.length || codes.length > 30) {
          this.feedback("Vul één tot dertig Poulespel-nummers in.", true);
          return;
        }
        if (this.batchPouleAvailable) {
          fields.euro_poule_codes = codes;
        } else if (codes.length === 1) {
          fields.number = codes[0];
        } else {
          this.feedback("Meerdere nummers toevoegen is beschikbaar zodra Nederlandse Loterijen opnieuw is geladen.", true);
          return;
        }
      } else {
        if (form.euro_play_mode.value === "subscription") {
          fields.play_mode = "subscription";
          fields.draw_date = form.draw_date.value;
          fields.weekdays = EURO_WEEKDAYS[form.euro_weekdays.value];
        } else {
          fields.euro_dates = [form.draw_date, ...this.$("euro-dates").querySelectorAll("select")].map((select) => select.value);
        }
        const values = (row, group) => [...row.querySelectorAll(`input[name^="${group}_"]`)].map((input) => input.valueAsNumber);
        fields.euro_lines = [...this.$("euro-lines").children].map((row) => ({
          euro_numbers: values(row, "euro_number"), euro_bonus: values(row, "euro_bonus"),
        }));
      }
    } else if (NUMBER_GAMES[fields.product]) {
      Object.assign(fields, { draw_date: form.draw_date.value, play_mode: form.play_mode.value });
      if (fields.play_mode === "range") fields.through = form.through.value;
      if (fields.product === "luckyday" && fields.play_mode === "subscription") {
        fields.weekdays = WEEKDAY_LABELS.flatMap((_, index) => form[`week_${index}`].checked ? [index] : []);
      }
      if (fields.product === "miljoenenspel") {
        fields.numbers = form.million_codes.value.trim().split(/[\r\n,;]+/).map((value) => value.trim()).filter(Boolean);
      } else {
        fields.game_lines = [];
        for (const row of this.$("game-lines").children) {
          const values = row.querySelector(".game-numbers").value.trim().split(/[\s,;·-]+/).filter(Boolean);
          if (!values.length || values.some((value) => !/^\d{1,2}$/.test(value))) {
            this.feedback("Vul de getallen in, gescheiden door spaties of komma’s.", true);
            return;
          }
          const line = { numbers: values.map(Number), stake: Number(row.querySelector(".game-stake select").value) };
          if (fields.product === "lotto") {
            line.variant = row.querySelector(".lotto-variant").value;
            line.xl = row.querySelector(".lotto-xl input").checked;
            const draw = row.querySelector(".lotto-draw");
            line.lotto_draw = draw.hidden ? "first" : draw.querySelector("select").value;
          } else {
            line.bonus = row.querySelector(".lucky-bonus input").checked;
          }
          fields.game_lines.push(line);
        }
      }
    } else {
      const wasEditing = Boolean(this.editingPostcode);
      const drawKinds = Object.keys(POSTCODE_DRAW).filter((kind) => form[kind].checked);
      if (await this.send("postcode_draws", {
        number: form.number.value, name: fields.name, draw_kinds: drawKinds, replace: wasEditing,
      })) {
        this.closeEntry(wasEditing ? "Trekkingen opgeslagen." : "Postcode toegevoegd.");
      }
      return;
    }
    if (await this.send("add", fields)) {
      const label = fields.euro_kind === "poule" ? "Poulespel" :
        (fields.product === "eurojackpot" ? "Eurojackpot-lot" :
          (NUMBER_GAMES[fields.product] ? `${PRODUCT[fields.product]}-deelname` : "Staatslot"));
      this.closeEntry(fields.euro_kind === "poule" ? "Poulespel-nummers bijgewerkt." :
        `${label} toegevoegd. Nederlandse Loterijen controleert de uitslag.`);
    }
  }

  setPersonalAccounts(accounts, selected = accounts[0]?.id || "") {
    const field = this.$("vrienden-personal-form").elements.account;
    field.replaceChildren(...accounts.map(({ id, suffix }, index) =>
      new Option(`IBAN ${index + 1} · •••• ${suffix}`, id)), new Option("Nieuw IBAN", ""));
    field.value = selected;
    this.$("vrienden-iban-account-field").hidden = !accounts.length;
    this.$("vrienden-iban-account-actions").hidden = !accounts.length;
    this.updatePersonalForm();
  }

  updatePersonalForm(replacing = false) {
    const form = this.$("vrienden-personal-form").elements;
    const existing = Boolean(form.account.value);
    const entering = !existing || replacing;
    form.iban.value = "";
    form.iban.required = entering;
    form.iban.disabled = !entering;
    this.$("vrienden-iban-field").hidden = !entering;
    this.$("vrienden-iban-label").textContent = replacing ? "Vervangend Nederlands IBAN" : "Nederlands IBAN";
    this.$("vrienden-iban-disable").hidden = !existing || replacing;
    this.$("vrienden-iban-replace").disabled = !existing || replacing;
    this.updatePersonalMode();
    if (replacing) form.iban.focus();
  }

  updatePersonalMode() {
    const form = this.$("vrienden-personal-form").elements;
    const manual = form.personal_mode.value === "manual";
    this.$("vrienden-personal-draw").hidden = !manual;
    form.draw.required = manual;
    form.draw.disabled = !manual;
    this.$("vrienden-iban-submit").textContent = manual
      ? "Controleer persoonlijke uitslag" : "Doorlopende controle inschakelen";
  }

  async openPersonal() {
    const dialog = this.$("vrienden-personal");
    const form = this.$("vrienden-personal-form");
    const status = this.$("vrienden-personal-status");
    form.elements.personal_mode.value = "automatic";
    this.$("vrienden-personal-logo").replaceChildren(brandLogo("vrienden", "brand-tile vrienden", true));
    this.updatePersonalMode();
    dialog.showModal();
    this.setPersonalAccounts([]);
    this.$("vrienden-iban-submit").disabled = true;
    form.elements.draw.replaceChildren(new Option("Kies een trekking", ""));
    status.textContent = "Officiële trekkingen ophalen…";
    try {
      const { draws, accounts } = await this._hass.callApi("GET", "mijn_loten/vrienden_personal");
      if (!dialog.open) return;
      this.setPersonalAccounts(accounts);
      for (const [code, label] of Object.entries(draws)) form.elements.draw.add(new Option(label, code));
      this.$("vrienden-iban-submit").disabled = false;
      status.textContent = !Object.keys(draws).length ? "De officiële trekkingen konden niet worden opgehaald." :
        (accounts.length ? "Automatische controle staat aan." : "");
    } catch {
      status.textContent = "Officiële trekkingen ophalen is niet gelukt.";
    }
  }

  async submitPersonal(event) {
    event.preventDefault();
    const form = event.target.elements;
    const status = this.$("vrienden-personal-status");
    const submit = this.$("vrienden-iban-submit");
    if (submit.disabled) return;
    submit.disabled = true;
    const manual = form.personal_mode.value === "manual";
    const request = manual ? { action: "check", draw: form.draw.value } : { action: "enable" };
    if (form.account.value) request.account = form.account.value;
    if (form.iban.value) request.iban = form.iban.value;
    form.iban.value = "";
    status.textContent = "Persoonlijke uitslag controleren…";
    try {
      const { result, accounts, selected } = await this._hass.callApi("POST", "mijn_loten/vrienden_personal", request);
      this.setPersonalAccounts(accounts, selected);
      this.load();
      status.textContent = !result ? "Automatische controle staat aan." : result.status === "won"
        ? `${result.prize_count === 1 ? "1 prijs gevonden" : `${result.prize_count} prijzen gevonden`}. Bekijk de persoonlijke uitslag in het overzicht.`
        : "Geen persoonlijke prijs gevonden bij deze trekking. Automatische controle staat aan.";
    } catch (error) {
      const message = error?.body?.message;
      status.textContent = message === "Dit IBAN staat al opgeslagen." ? message : error?.status_code === 400
        ? "Controleer je IBAN en gekozen trekking."
        : "Persoonlijke controle niet gelukt. Probeer het later opnieuw.";
    } finally {
      submit.disabled = false;
    }
  }

  async disablePersonal() {
    const account = this.$("vrienden-personal-form").elements.account.value;
    if (!account || !window.confirm("Dit IBAN wissen en de controles voor deze rekening stoppen?")) return;
    const status = this.$("vrienden-personal-status");
    try {
      const { accounts } = await this._hass.callApi("POST", "mijn_loten/vrienden_personal", { action: "disable", account });
      this.setPersonalAccounts(accounts);
      this.load();
      status.textContent = "Dit IBAN is gewist. De opgeslagen uitslagen blijven bewaard.";
    } catch {
      status.textContent = "Het IBAN kon niet worden gewist. Probeer het later opnieuw.";
    }
  }

  closeEntry(message) {
    this.$("add").close();
    this.feedback(message);
    window.setTimeout(() => { if (this.isConnected) this.load(); }, 1800);
  }

  saveSettings(event) {
    event.preventDefault();
    const form = this.settingsForm.elements;
    const targets = this.selectedDevices().map((device) => device.value);
    const status = this.$("preview-status");
    if (form.mode.value !== "off" && !targets.length) {
      status.textContent = "Vink minstens één apparaat aan voor pushmeldingen.";
      status.hidden = false;
      return;
    }
    status.hidden = true;
    this.send("settings", {
      mode: form.mode.value, targets,
      overlay: form.overlay.checked, sound: form.sound.checked,
      products: [...this.$("notify-product-options").querySelectorAll("input:checked")].map((item) => item.value),
    }, "Meldingen opgeslagen.");
  }

  chooseLotteries() {
    const options = this.$("lottery-options");
    options.replaceChildren();
    for (const product of this.supportedProducts) {
      const row = element("label", "", "check");
      const checkbox = element("input");
      checkbox.type = "checkbox";
      checkbox.value = product;
      checkbox.checked = this.visibleProducts.includes(product);
      row.append(checkbox, brandLogo(product, `brand-tile ${product}`, true), element("span", PRODUCT[product]));
      options.append(row);
    }
    this.$("visibility-feedback").textContent = "";
    this.$("visibility").showModal();
  }

  async saveVisibility(event) {
    event.preventDefault();
    const products = [...this.$("lottery-options").querySelectorAll("input:checked")].map((item) => item.value);
    if (!products.length) {
      this.feedback("Vink minstens één loterij aan.", true);
      return;
    }
    if (await this.send("visibility", { products })) {
      this.$("visibility").close();
      this.feedback("Je loterijkeuze is opgeslagen.");
    }
  }

  render(snapshot, resetSettings = false) {
    if (location.pathname === PANEL_PATH) {
      const url = new URL(location.href);
      const preview = url.searchParams.get("mijn_loten_test");
      if (Object.hasOwn(PRODUCT, preview)) {
        showCelebration({
          ...examplePrize(preview, this.showPrizes), offerSound: url.searchParams.get("testgeluid") === "1",
        });
        url.searchParams.delete("mijn_loten_test");
        url.searchParams.delete("testgeluid");
        history.replaceState(history.state, "", url);
      }
    }
    const today = amsterdamDate();
    const filter = new URLSearchParams(location.search).get("trekking");
    const resultFilter = RESULT_KEY.exec(filter || "");
    const renderKey = JSON.stringify([today, this.showPrizes, resultFilter?.[0], snapshot]);
    if (renderKey === this.lastRendered && !resetSettings) return;
    this.lastRendered = renderKey;
    this.lastSnapshot = snapshot;
    this.today = today;
    if (!this.savingPrizePreference) this.$("show-prize-amount").checked = this.showPrizes;
    this.postcodeUpcoming = upcomingPostcodeDraws(today);
    this.postcodeArchive = snapshot.postcode_archive;
    this.jackpots = { staats: snapshot.staats_jackpot, eurojackpot: snapshot.eurojackpot_jackpot, lotto: snapshot.lotto_jackpot };
    const filterBar = this.$("filter");
    filterBar.hidden = !resultFilter;
    filterBar.replaceChildren();
    if (resultFilter) {
      const overview = new URL(location.href);
      overview.searchParams.delete("trekking");
      const clear = element("a", "", "clear");
      clear.href = overview.href;
      const arrow = element("ha-icon");
      arrow.setAttribute("icon", "mdi:arrow-left");
      arrow.setAttribute("aria-hidden", "true");
      clear.append(arrow, element("span", "Terug naar Nederlandse Loterijen"));
      clear.addEventListener("click", (event) => {
        if (!plainLinkClick(event)) return;
        event.preventDefault();
        event.stopPropagation();
        history.replaceState(history.state, "", overview);
        window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: true } }));
      });
      filterBar.append(clear, element("span", "Uitslag uit melding", "notice"));
    }

    const tickets = this.$("tickets");
    const open = new Set([...tickets.querySelectorAll("details[open]")].map((item) => item.dataset.id));
    const visible = snapshot.tickets.flatMap((ticket) => {
      if (!resultFilter) return [{ ticket, result: ticket.result }];
      const [, product, period] = resultFilter;
      const result = ticket.history?.[period] || (ticket.result?.period === period ? ticket.result : null);
      return product === ticket.product && result ? [{ ticket, result }] : [];
    });
    this.supportedProducts = snapshot.products || ["staats", "postcode"];
    this.visibleProducts = snapshot.settings.visible_products || this.supportedProducts;
    this.batchPouleAvailable = Boolean(snapshot.visibility_supported);
    this.$("choose-lotteries").hidden = !snapshot.visibility_supported;
    const products = resultFilter ? [resultFilter[1]] :
      this.supportedProducts.filter((product) => this.visibleProducts.includes(product));
    for (const product of Object.keys(PRODUCT)) this.$(`hero-${product}`).hidden = !products.includes(product);
    const classicHero = products.every((product) => !NUMBER_GAMES[product] && product !== "vrienden");
    this.$("hero-art").classList.toggle("eurojackpot-enabled", classicHero && products.length === 3);
    this.$("hero-art").classList.toggle("single-provider", products.length === 1);
    this.$("hero-art").classList.toggle("many-providers", !classicHero && products.length > 1);
    tickets.classList.toggle("three-columns", products.length >= 3);
    tickets.classList.toggle("single-provider", products.length === 1);
    tickets.replaceChildren(...products.map((product) => this.renderProvider(
      product, visible.filter(({ ticket }) => ticket.product === product), open, Boolean(resultFilter),
    )));
    if (resultFilter && !visible.length) {
      tickets.append(element("p", "Deze uitslag is niet meer in Nederlandse Loterijen aanwezig.", "empty"));
    }
    this.$("errors").replaceChildren(...Object.entries(snapshot.errors).filter(([source]) => products.includes(source)).map(([source, message]) =>
      element("div", `${PRODUCT[source]} · ${message}`)));

    if (!this.settingsInitialized || !this.$("notifications").open || resetSettings) {
      const fields = this.settingsForm.elements;
      this.renderDevices(snapshot.targets, snapshot.settings.targets || []);
      this.renderNotifyProducts(snapshot.settings.notify_products || this.supportedProducts);
      fields.mode.value = snapshot.settings.mode || "off";
      fields.overlay.checked = Boolean(snapshot.settings.overlay);
      fields.sound.checked = Boolean(snapshot.settings.sound);
      this.$("no-targets").hidden = Boolean(snapshot.targets.length);
      this.updateTarget();
      this.settingsInitialized = true;
    }
  }

  renderNotifyProducts(selected) {
    const options = this.$("notify-product-options");
    options.replaceChildren();
    for (const product of this.supportedProducts) {
      const label = element("label", "", "check");
      const checkbox = element("input");
      checkbox.type = "checkbox";
      checkbox.value = product;
      checkbox.checked = selected.includes(product);
      label.append(checkbox, element("span", PRODUCT[product]));
      options.append(label);
    }
  }

  renderDevices(available, selected) {
    this.availableDevices = new Set(available);
    const options = this.$("device-options");
    options.replaceChildren();
    for (const target of new Set([...available, ...selected])) {
      const label = element("label", "", "check");
      const checkbox = element("input");
      checkbox.type = "checkbox";
      checkbox.value = target;
      checkbox.checked = selected.includes(target);
      const name = element("span", deviceName(target));
      if (!this.availableDevices.has(target)) name.append(element("span", "Niet beschikbaar", "subtitle"));
      label.append(checkbox, name);
      options.append(label);
    }
  }

  renderProvider(product, entries, open, filtered) {
    const group = element("section", "", "brand-section");
    const header = element("div", "", "brand-head");
    const body = element("div", "", "brand-description");
    const postcodes = new Map();
    if (product === "postcode" && !filtered) {
      for (const entry of entries) {
        const number = entry.ticket.number;
        if (!postcodes.has(number)) postcodes.set(number, []);
        postcodes.get(number).push(entry);
      }
    }
    const count = postcodes.size || entries.filter(({ ticket }) => ticket.vrienden_kind !== "personal").length;
    const label = product !== "postcode" ? (count === 1 ? "invoer" : "invoeren") :
      (count === 1 ? "postcode" : "postcodes");
    const empty = { staats: "Nog geen Staatsloten", postcode: "Nog geen postcodes", eurojackpot: "Nog geen Eurojackpot-loten" }[product];
    body.append(element("h3", PRODUCT[product]));
    if (this.jackpots[product]) {
      const { amount, date } = this.jackpots[product];
      const jackpot = element("p", "", "jackpot");
      const jackpotLabel = product === "eurojackpot" ? "Verwachte jackpot" : "Jackpot";
      jackpot.append(element("strong", `${jackpotLabel} ${amount}`), element("span",
        `· ${POSTCODE_DATE_LABEL.format(new Date(date))}`, "notice"));
      body.append(jackpot);
    }
    if (product === "miljoenenspel") {
      const prizes = element("p", "", "jackpot");
      prizes.append(element("strong", "Hoofdprijs € 1.000.000"), element("span", "· weekprijs € 50.000", "notice"));
      body.append(prizes);
    }
    if (product === "vrienden") {
      body.append(element("p", "€ 1.000 per uur · € 10.000 per dag · € 100.000 per week"));
    }
    if (product === "luckyday") {
      body.append(element("p", "Dagelijkse uitslag vanaf 19.00 uur"));
    }
    body.append(element("p", count ? `${count} ${label}` : (empty || "Nog geen loten")));
    const add = element("button");
    add.type = "button";
    add.setAttribute("aria-label", `Toevoegen voor ${PRODUCT[product]}`);
    const icon = element("ha-icon");
    icon.setAttribute("icon", "mdi:plus");
    add.append(icon);
    add.addEventListener("click", () => this.openAdd(product));
    header.append(brandLogo(product, `brand-tile ${product}`, true), body, add);
    const results = element("div");
    group.append(header, results);
    if (product === "vrienden") {
      const previous = new Map();
      for (const { ticket, result } of entries) {
        const personal = ticket.vrienden_kind === "personal";
        const recent = recentResult(result?.period?.slice(0, 10), this.today);
        const activeBingo = ticket.vrienden_kind === "bingo" &&
          (result?.status === "waiting" || ticket.play_mode === "subscription");
        const current = filtered || recent || result?.status === "waiting" || personal ? result : null;
        if (filtered || current || activeBingo || ticket.vrienden_kind === "lot") {
          results.append(this.renderTicket(ticket, current, filtered || open.has(ticket.id)));
        }
        if (filtered) continue;
        for (const [period, historical] of Object.entries(ticket.history || {})) {
          if (current?.period === period) continue;
          if (!previous.has(period)) previous.set(period, []);
          previous.get(period).push({ ticket, result: historical });
        }
      }
      if (!filtered) {
        if (previous.size) {
          results.append(this.renderDrawArchive(product, previous, open));
        } else if (entries.some(({ ticket }) => ticket.vrienden_kind === "lot")) {
          results.append(element("p", "Geen oudere lotnummermatch in de beschikbare openbare lijsten.", "notice postcode-empty"));
        }
        const checker = element("div", "", "actions postcode-empty");
        const configure = element("button", this.lastSnapshot?.vrienden_personal_enabled
          ? "IBAN-controle beheren" : "IBAN-controle instellen");
        configure.type = "button";
        configure.addEventListener("click", () => this.openPersonal());
        checker.append(configure, externalLink(VRIENDEN_RESULTS, "Officiële IBAN-checker"));
        results.append(checker);
        if (this.lastSnapshot?.vrienden_personal_error) {
          results.append(element("p", this.lastSnapshot.vrienden_personal_error, "error postcode-empty"));
        }
      }
    } else if (postcodes.size) {
      for (const postcode of postcodes.values()) results.append(this.renderPostcode(postcode, open));
    } else if (!filtered && product !== "postcode") {
      const { current, previous } = ticketDraws(entries, this.today);
      for (const { ticket, result, day } of current) {
        results.append(this.renderTicket(ticket, result, open.has(`${ticket.id}-${day}`), false, day));
      }
      if (previous.size) results.append(this.renderDrawArchive(product, previous, open));
    } else {
      results.append(...entries.map(({ ticket, result }) => this.renderTicket(
        ticket, result, filtered || open.has(ticket.id),
      )));
    }
    return group;
  }

  renderDrawArchive(product, draws, open) {
    const archive = element("details", "", "postcode-history");
    archive.dataset.id = `${product}-history`;
    archive.open = open.has(archive.dataset.id);
    const heading = product === "vrienden" ? `Eerdere VriendenLoterij-uitslagen (${draws.size})` :
      `Eerdere ${PRODUCT[product]}-uitslagen`;
    archive.append(element("summary", heading));
    for (const [day, entries] of [...draws].sort(([left], [right]) => right.localeCompare(left))) {
      const draw = element("details", "", "euro-draw");
      draw.dataset.id = `${product}-draw-${day}`;
      draw.open = open.has(draw.dataset.id);
      const summary = element("summary");
      const dateLabel = product === "vrienden" ? entries[0].result.label : POSTCODE_DATE_LABEL.format(new Date(day));
      const label = element("span", dateLabel, "label");
      label.append(element("span", entries.length === 1 ? "1 lot" : `${entries.length} loten`, "subtitle"));
      summary.append(label);
      if (this.showPrizes) {
        let total;
        if (product === "staats") {
          const won = entries.some(({ result }) => result.status === "won");
          total = { won, text: staatsCelebrationTotal(entries) ||
            (won ? "Prijs gewonnen" : "Uitslag bekijken") };
        } else if (product === "vrienden") {
          const winners = entries.filter(({ result }) => result.status === "won").map(({ result }) => result);
          total = {
            won: Boolean(winners.length),
            text: vriendenPrizeTotal(winners) || (winners.length ? "Prijs gewonnen" : "Uitslag bekijken"),
          };
        } else {
          total = NUMBER_GAMES[product] ? numberGameTotal(entries, product) : eurojackpotDrawTotal(entries);
        }
        summary.append(element("span", total.text, total.won ? "status won" : "status"));
      }
      draw.append(summary, ...entries.map(({ ticket, result }) => this.renderTicket(
        ticket, result, open.has(`${ticket.id}-${day}`), false, day,
      )));
      archive.append(draw);
    }
    return archive;
  }

  renderPostcode(entries, open) {
    const section = element("div", "", "postcode-group");
    const header = element("div", "", "postcode-head");
    const first = entries[0].ticket;
    const title = element("div", first.name || first.number, "label");
    if (first.name) title.append(element("span", first.number, "subtitle"));
    const edit = element("button", "Trekkingen wijzigen");
    edit.type = "button";
    edit.addEventListener("click", () => this.editPostcode(entries.map(({ ticket }) => ticket)));
    header.append(title, edit);
    section.append(header);
    const active = entries.filter(({ ticket }) => ticket.active !== false);
    let visible = 0;
    for (const { ticket, result } of active) {
      const kind = ticket.draw_kind || "monthly";
      const draw = this.postcodeUpcoming.get(kind);
      const recent = recentResult(postcodePublication(result?.period), this.today);
      if (kind === "monthly" || draw || recent) {
        const current = recent ? result : null;
        const resultDate = this.postcodeArchive?.draws.find(({ code }) => code === result?.period)?.date;
        section.append(this.renderTicket(ticket, current, open.has(ticket.id), true, recent ? resultDate : draw?.date));
        visible += 1;
      }
    }
    if (!visible) section.append(element("p", "Geen trekkingen in het overzicht", "postcode-empty notice"));
    if (this.postcodeArchive) section.append(this.renderPostcodeArchive(first, open));
    return section;
  }

  renderPostcodeArchive(postcode, open) {
    const { year, draws, results, unavailable } = this.postcodeArchive;
    const history = element("details", "", "postcode-history");
    history.dataset.id = `postcode-history-${postcode.id}`;
    history.open = open.has(history.dataset.id);
    history.append(element("summary", `Eerdere uitslagen · ${year}`));
    if (!draws.length) {
      history.append(element("p", "Er zijn nog geen gepubliceerde trekkingen opgehaald.", "postcode-empty notice"));
      return history;
    }

    history.append(element("p", "Openbare uitslagen voor deze postcode. Je deelname en persoonlijke prijzen staan in Mijn Postcode Loterij.", "postcode-empty notice"));
    const checked = results[postcode.number] || {};
    const failed = new Set(unavailable[postcode.number]);
    const list = element("ul", "", "archive-results");
    for (const draw of draws) {
      const result = checked[draw.code];
      const row = element("li");
      const detail = element("details", "", "archive-result");
      detail.dataset.id = `postcode-${postcode.id}-${draw.code}`;
      detail.open = open.has(detail.dataset.id);
      const summary = element("summary");
      const label = element("div", draw.label, "label");
      const date = draw.date ? POSTCODE_DATE_LABEL.format(new Date(draw.date)) : "Trekkingsdatum nog niet bevestigd";
      label.append(element("span", date, "subtitle"));
      const status = result?.status || "waiting";
      const text = result ? (status === "none" ? "Geen openbare prijs" : STATUS[status]) :
        (failed.has(draw.code) ? "Uitslag tijdelijk niet beschikbaar" : "Wordt opgehaald");
      const amount = this.showPrizes ? overviewPrize(result) : "";
      summary.append(label, element("span", amount || text, `status ${status}`));
      detail.append(summary);
      if (result?.details.length) {
        const prizes = element("ul", "", "archive-prizes");
        for (const prize of result.details) prizes.append(element("li", prize));
        detail.append(prizes);
      }
      if (result?.url) detail.append(externalLink(result.url, "Officiële uitslag", "archive-link"));
      else detail.append(element("p", text, "notice archive-link"));
      row.append(detail);
      list.append(row);
    }
    history.append(list);
    return history;
  }

  renderTicket(ticket, result, expanded, withinPostcode = false, drawDate) {
    const container = element("details", "", "ticket");
    const game = NUMBER_GAMES[ticket.product];
    container.dataset.id = !withinPostcode && drawDate ? `${ticket.id}-${drawDate}` : ticket.id;
    container.open = expanded;
    const summary = element("summary");
    const vrienden = ticket.product === "vrienden";
    const bingo = vrienden && ticket.vrienden_kind === "bingo";
    const recurringBingo = bingo && ticket.play_mode === "subscription";
    const personal = vrienden && ticket.vrienden_kind === "personal";
    const label = element("div", withinPostcode ? POSTCODE_DRAW[ticket.draw_kind || "monthly"] : ticket.name || (
      ticket.product === "eurojackpot" ? (ticket.euro_kind === "poule" ? "Eurojackpot Poulespel" : "Eurojackpot-lot") :
        (bingo ? "Eredivisie Bingo" : (game ? `${game.name}-deelname` : (BUNDLE[ticket.lot_type]?.[0] || ticket.number)))
    ), "label");
    const bundle = BUNDLE[ticket.lot_type];
    if (vrienden) {
      const bingoDay = bingo ? drawDate || result?.period || (recurringBingo
        ? nextNumberGameDate({ ...ticket, weekdays: [0] }, this.today) : ticket.draw_date) : "";
      const subtitle = bingo
        ? POSTCODE_DATE_LABEL.format(new Date(bingoDay)) + (recurringBingo ? " · Doorlopend" : "")
        : (result?.period ? result.label : "Openbare geldprijzen");
      label.append(element("span", subtitle, "subtitle"));
    } else if (ticket.product === "eurojackpot") {
      const day = drawDate || result?.period || ticket.draw_date;
      const date = POSTCODE_DATE_LABEL.format(new Date(day));
      const recurring = ticket.play_mode === "subscription" ? " · Doorlopend" : "";
      label.append(element("span", date + recurring, "subtitle"));
    } else if (game) {
      const participation = ticket.play_mode === "subscription" ? "Abonnement" :
        (ticket.play_mode === "range" ? "Meerdere trekkingen" : "");
      const day = drawDate || result?.period || ticket.draw_date;
      const formatted = POSTCODE_DATE_LABEL.format(new Date(day));
      label.append(element("span", [formatted, participation].filter(Boolean).join(" · "), "subtitle"));
    } else if (drawDate && withinPostcode) {
      label.append(element("span", POSTCODE_DATE_LABEL.format(new Date(drawDate)), "subtitle"));
    } else if (withinPostcode && result?.period) {
      const resultLabel = result.label.replace(new RegExp(`^${POSTCODE_DRAW[ticket.draw_kind || "monthly"]} `), "");
      label.append(element("span", resultLabel, "subtitle"));
    } else if (!withinPostcode) {
      const drawKind = POSTCODE_DRAW[ticket.draw_kind || "monthly"];
      const ticketDescription = ticket.product === "postcode" ? `${ticket.number} · ${drawKind}` :
        `${bundle ? `${bundle[0]} · ${ticket.numbers.length} loten` : `${ticket.number} · ${LOT_PART[ticket.fraction]}`}${ticket.xl ? " · XL" : ""}`;
      const dateLabel = result?.period ? result.label :
        (drawDate ? POSTCODE_DATE_LABEL.format(new Date(drawDate)) : "");
      const period = dateLabel ? ` · ${dateLabel}` : "";
      const meta = bundle && !ticket.name ? `${ticket.numbers.length} loten${ticket.xl ? " · XL" : ""}` :
        ticket.name ? ticketDescription : ticketDescription.replace(`${ticket.number} · `, "");
      label.append(element("span", meta + period, "subtitle"));
    }
    const status = result?.status || "waiting";
    const prize = this.showPrizes ? overviewPrize(result) : "";
    const text = (result?.bingo_match ? "Bingo-match · kaart controleren" : "") || prize || (vrienden && !bingo && status === "waiting" ? "Openbare prijzen volgen" : "") || (status === "none" && ticket.product === "postcode" ? "Geen openbare prijs" : STATUS[status]);
    summary.append(label, element("span", text, `status ${status}`));
    container.append(summary);
    const body = element("div", "", "result");
    if (ticket.product === "eurojackpot" && ticket.euro_kind === "poule") {
      body.append(element("p", `Poulespel-nummer ${ticket.number}`, "label"));
    } else if (ticket.product === "eurojackpot") {
      const lines = ticket.euro_lines || [ticket];
      lines.forEach(({ euro_numbers, euro_bonus }, index) => {
        body.append(element("p", `${lines.length > 1 ? `Speelrij ${index + 1} · ` : ""}${euro_numbers.join(" · ")} | Bonus ${euro_bonus.join(" · ")}`, "label"));
      });
    }
    if (game) {
      if (ticket.product === "miljoenenspel") {
        body.append(element("p", ticket.numbers.map((number) => `${number.slice(0, 5)} ${number.slice(5)}`).join(" · "), "label"));
      } else {
        ticket.game_lines.forEach((line, index) => {
          let mode = line.xl ? "Lotto XL" : "";
          if (line.variant && line.variant !== "regular") mode = `Lotto 4/5 · ${EURO_CURRENCY.format(line.stake / 100)} inleg`;
          if (ticket.product === "luckyday") mode = `${EURO_CURRENCY.format(line.stake / 100)} inleg${line.bonus ? " + Bonusspel" : ""}`;
          body.append(element("p", [`Rij ${index + 1}`, line.numbers.join(" · "), mode].filter(Boolean).join(" | "), "label"));
        });
      }
      if (ticket.play_mode !== "single") {
        const from = POSTCODE_DATE_LABEL.format(new Date(ticket.draw_date));
        const through = ticket.through ? POSTCODE_DATE_LABEL.format(new Date(ticket.through)) : "";
        const weekdays = ticket.weekdays.map((index) => WEEKDAY_LABELS[index]).join(", ");
        body.append(element("p", [through ? `${from} t/m ${through}` : `Vanaf ${from}`, weekdays].filter(Boolean).join(" · "), "notice"));
      }
    }
    if (vrienden) {
      if (bingo) {
        body.append(element("p", ticket.vrienden_bingo.join(" · "), "label"));
      } else if (!personal) {
        if (ticket.name) body.append(element("p", ticket.number, "label"));
        const rounds = ticket.vrienden_calendar || [];
        for (const key of ticket.vrienden_extras || []) {
          const selected = rounds.filter((round) => round.key === key);
          if (!selected.length) body.append(element("p", `${VRIENDEN_EXTRAS[key]} · publicatiedatum volgt`, "notice"));
          for (const round of selected) {
            const published = round.publication <= this.today;
            const date = POSTCODE_DATE_LABEL.format(new Date(round.publication));
            const row = element("p", `${round.label} · ${date} `, "notice");
            if (published) row.append(externalLink(round.url, "Bekijk officiële uitslag"));
            body.append(row);
          }
        }
      }
    }
    if (result?.details.length) {
      const list = element("ul");
      for (const detail of result.details) list.append(element("li", detail));
      body.append(list);
    }
    if (ticket.product === "postcode" && result?.status === "postcode_win") {
      body.append(element("p", "Controleer je persoonlijke prijs in Mijn Postcode Loterij.", "notice"));
    }
    const footer = element("div", "", "result-footer");
    const actions = element("div", "", "checker-actions");
    const copyNote = element("div", "", "copy-note notice");
    copyNote.setAttribute("aria-live", "polite");
    copyNote.hidden = true;
    const checkerUrl = ticket.product === "staats" && status !== "waiting" ? staatsCheckerUrl(result?.url) : "";
    if (bundle) {
      const numbers = element("details");
      numbers.append(element("summary", "Alle lotnummers"));
      const list = element("div", "", "bundle-numbers");
      for (const number of ticket.numbers) {
        list.append(ticketCheckerAction(number, checkerUrl, copyNote, true));
      }
      numbers.append(list);
      body.append(numbers);
    } else if (ticket.product === "staats") {
      actions.append(ticketCheckerAction(ticket.number, checkerUrl, copyNote));
    }
    if (result?.url) {
      actions.append(externalLink(checkerUrl || result.url,
        checkerUrl ? "Open lotchecker" : (status === "waiting" ? "Officiële uitslagen" : "Officiële uitslag"),
      ));
    }
    footer.append(actions);
    const remove = element("button", withinPostcode ? "Trekking verwijderen" : "Verwijderen");
    remove.type = "button";
    remove.addEventListener("click", () => {
      if (window.confirm("Dit lot of deze postcode uit Nederlandse Loterijen verwijderen?")) {
        this.send("remove", { ticket_id: ticket.id }, "Verwijderd.");
      }
    });
    if (!personal) footer.append(remove);
    body.append(footer, copyNote);
    container.append(body);
    return container;
  }
}

function staatsCheckerUrl(rawUrl) {
  if (!rawUrl) return "";
  const url = new URL(rawUrl);
  if (url.protocol !== "https:" || url.host !== "staatsloterij.nederlandseloterij.nl") return "";
  url.hash = "tickets%5B0%5D";
  return url.href;
}

function externalLink(url, label, className = "") {
  const link = element("a", label, className);
  link.href = url;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  return link;
}

function copyInThisPage(note, number) {
  const field = element("input");
  field.type = "text";
  field.value = number;
  field.readOnly = true;
  field.setAttribute("aria-label", "Lotnummer om te kopiëren");
  note.hidden = false;
  note.replaceChildren(document.createTextNode("Kopieer dit lotnummer: "), field);
  field.focus();
  field.select();
  try {
    return Boolean(document.execCommand?.("copy"));
  } catch {
    return false;
  }
}

function ticketCheckerAction(number, url, note, compact = false) {
  const action = url ? externalLink(url, compact ? number : "Kopieer en open lotchecker", "checker") :
    element("button", compact ? number : "Kopieer lotnummer");
  if (!url) action.type = "button";
  if (compact) action.setAttribute("aria-label", url ?
    `Kopieer ${number} en open lotchecker` : `Kopieer ${number}`);
  const message = url ?
    "Lotnummer gekopieerd. Plak het in het eerste vakje van de lotchecker en kies daar je lotdeel en XL." :
    "Lotnummer gekopieerd.";
  const showSuccess = () => {
    note.hidden = false;
    note.textContent = message;
  };
  action.addEventListener("click", (event) => {
    if (navigator.clipboard?.writeText) {
      navigator.clipboard.writeText(number).then(showSuccess, () => {
        if (copyInThisPage(note, number)) showSuccess();
      });
    } else if (copyInThisPage(note, number)) {
      showSuccess();
    } else {
      event.preventDefault();
    }
  });
  return action;
}

class MijnLotenPanel extends HTMLElement {
  constructor() {
    super();
    const root = this.attachShadow({ mode: "open" });
    root.innerHTML = `
      <style>
        :host { display: block; }
        .toolbar { height: 56px; padding: 0 12px; display: flex; align-items: center; gap: 14px;
          color: var(--app-header-text-color, var(--primary-text-color));
          background: var(--app-header-background-color, var(--card-background-color)); }
        .card { max-width: 1080px; margin: clamp(12px, 3vw, 36px) auto; padding: 0 16px 28px; }
      </style>
      <div class="toolbar"><ha-menu-button></ha-menu-button><strong>Nederlandse Loterijen</strong></div>
      <div class="card"><mijn-loten-card></mijn-loten-card></div>`;
    this.card = root.querySelector("mijn-loten-card");
    this.menu = root.querySelector("ha-menu-button");
  }

  connectedCallback() {
    const url = new URL(location.href);
    if (url.pathname.replace(/\/$/, "") === LEGACY_PANEL_PATH) {
      url.pathname = PANEL_PATH;
      location.replace(url.href);
    }
  }

  set hass(hass) { this.card.hass = hass; this.menu.hass = hass; }
  set narrow(value) { this.menu.narrow = value; }
}

// Official artwork used across the dashboard and the prize overlay.
const LOTTERY_ART = {
  vrienden: { color: "#003884", photo: "/mijn_loten_static/vriendenloterij.jpg" },
  staats: {
    color: "#fc7443",
    photo: "https://staatsloterij.nederlandseloterij.nl/_nuxt-assets/images/jackpot-vis-small.webp",
  },
  postcode: {
    color: "#ff5366",
    photo: "https://www.postcodeloterij.nl/error/404/_/attachment/inline/dfcf3a47-9b10-445b-99c9-d60c44741e05:30c82937ae5d62b689f82a3ada923289de890528/Lottery=Netherlands,%20Color=White,%20Variant=Stacked%20text,%20With%20country%20name=No%20(2).png",
  },
  lotto: {
    color: "#ffe658",
    photo: "https://miljoenenspel.nederlandseloterij.nl/_nuxt-assets/logos/logo-lotto.svg",
  },
  luckyday: {
    color: "#b65ce4",
    photo: "https://lotto.nederlandseloterij.nl/_nuxt-assets/logos/logo-luckyday.svg",
  },
  miljoenenspel: {
    color: "#52c7fd",
    photo: "https://lotto.nederlandseloterij.nl/_nuxt-assets/logos/logo-miljoenenspel.svg",
  },
  eurojackpot: {
    color: "#e5bd59",
    photo: "https://www.nederlandseloterij.nl/assets/39c2748c-200e-431b-8a8e-b24c7234df23?w=320&h=180&x=0&y=0&fx=320&fy=180&format=webp&c=cc99e1588b66c1b1343b4f1b0443226e0736fc1168d42657567340e2a6f41bee",
  },
};

function brandLogo(product, className, decorative = false) {
  const logo = element("span", "", className);
  if (decorative) logo.setAttribute("aria-hidden", "true");
  const fallback = element("span", PRODUCT[product], "logo-fallback");
  const image = element("img");
  image.alt = decorative ? "" : PRODUCT[product];
  image.referrerPolicy = "no-referrer";
  image.hidden = true;
  image.addEventListener("load", () => { fallback.hidden = true; image.hidden = false; }, { once: true });
  image.src = LOTTERY_ART[product].photo;
  logo.append(fallback, image);
  return logo;
}

const CELEBRATION_STYLES = `
  dialog {
    --gold: #a7f0db; box-sizing: border-box; width: min(91vw, 31rem); margin: auto;
    border-radius: 26px; border: 1px solid #ffffff36; padding: 0;
    color: #edf7ff; background: #121e33; box-shadow: 0 24px 100px #080f219c;
    font: 1rem/1.5 var(--paper-font-body1_-_font-family, system-ui, sans-serif);
    overflow: hidden;
  }
  dialog::backdrop { background: #061423b5; backdrop-filter: blur(5px); }
  .content {
    position: relative; z-index: 1; text-align: center; padding: 45px 24px 31px;
    background:
      radial-gradient(ellipse at 50% -6%, color-mix(in srgb, var(--accent) 42%, transparent), transparent 67%),
      repeating-radial-gradient(circle at 50% -17%, #ffffff12 0 1px, transparent 2px 29px);

  }
  .logo {
    width: 126px; height: 76px; border-radius: 15px; padding: 8px;
    align-items: center; justify-content: center; display: flex; margin: 0 auto 17px;
    box-shadow: 0 10px 24px #0003; transform: rotate(-5deg);
  }
  .logo.staats { background: #fff; color: #893721; }
  .logo.vrienden { background: #fff; color: #003884; }
  .logo.lotto { background: #ffe658; color: #141414; }
  .logo.luckyday, .logo.miljoenenspel { background: #fff; color: #12527a; }
  .logo.eurojackpot { background: #1138ac; color: white; }
  .logo.postcode { background: #c71c3a; color: white; }
  .logo img { object-fit: contain; width: 110px; height: 57px; }
  .logo img[hidden] { display: none; }
  .logo span[hidden] { display: none; }
  .logo-fallback { font-weight: 780; }
  button, a { font: inherit; }
  .close { position: absolute; top: 10px; right: 12px; width: 38px; height: 38px; border: 0;
    border-radius: 50%; color: #fff8f1; background: #ffffff19; cursor: pointer; font-size: 1.5rem; }
  h2 { font-size: clamp(1.7rem, 6vw, 2.45rem); line-height: 1.1; margin: 0 0 8px; }
  .draw { margin: 0; color: #bacce0; }
  .prize { margin: 10px 0 18px; color: var(--gold); font-size: clamp(1.7rem, 6vw, 2.6rem);
    font-weight: 760; line-height: 1.15; letter-spacing: -.035em; }
  .result { display: inline-block; border-radius: 999px; padding: 10px 19px; text-decoration: none;
    color: #092e29; background: var(--gold); font-weight: 700; }
  .spark { position: absolute; z-index: 2; pointer-events: none; width: 5px; height: 10px;
    border-radius: 4px; background: var(--spark); animation: burst 1.12s var(--delay) both; }
  @keyframes burst {
    0% { opacity: 0; transform: translate(0, 0) scale(.5); }
    18% { opacity: 1; }
    100% { opacity: 0; transform: translate(var(--x), var(--y)) rotate(var(--angle)) scale(.3); }
  }
  @media (prefers-reduced-motion: reduce) { .spark { display: none; } }
`;

let audioContext;
async function playChime() {
  const Audio = window.AudioContext || window.webkitAudioContext;
  if (!Audio) return;
  audioContext ||= new Audio();
  if (audioContext.state === "suspended") await audioContext.resume();
  const start = audioContext.currentTime;
  [523.25, 659.25, 783.99].forEach((frequency, index) => {
    const oscillator = audioContext.createOscillator();
    const volume = audioContext.createGain();
    const noteStart = start + index * 0.105;
    oscillator.type = "sine";
    oscillator.frequency.value = frequency;
    volume.gain.setValueAtTime(0.001, noteStart);
    volume.gain.exponentialRampToValueAtTime(0.095, noteStart + 0.035);
    volume.gain.exponentialRampToValueAtTime(0.001, noteStart + 0.24);
    oscillator.connect(volume);
    volume.connect(audioContext.destination);
    oscillator.start(noteStart);
    oscillator.stop(noteStart + 0.25);
  });
}

function deviceName(target) {
  return target.replace(/^mobile_app_/, "").replaceAll("_", " ");
}

function examplePrize(product = "staats", showPrizes = false) {
  return {
    product, draw: "Voorbeeldmelding", detail: showPrizes ? (product === "postcode" ? "Cadeauprijs" : "Totaal € 25,00") : "",
    preview: true,
  };
}

function exampleNotification(product = "staats", sound = false) {
  const link = `${PANEL_PATH}?mijn_loten_test=${product}${sound ? "&testgeluid=1" : ""}`;
  return {
    title: "Nederlandse Loterijen · Testmelding",
    message: "Tik om het prijsvoorbeeld op dit apparaat te openen.",
    data: { url: link, clickAction: link, tag: "mijn_loten-test" },
  };
}

function showCelebration(event) {
  const brand = LOTTERY_ART[event.product];
  if (!brand || document.querySelector("mijn-loten-celebration")) return;
  const host = element("mijn-loten-celebration");
  const root = host.attachShadow({ mode: "open" });
  const modal = element("dialog");
  modal.setAttribute("aria-labelledby", "ml-celebrate-title");
  modal.style.setProperty("--accent", brand.color);
  const content = element("div", "", "content");
  const close = element("button", "×", "close");
  close.type = "button";
  close.setAttribute("aria-label", "Melding sluiten");
  close.addEventListener("click", () => modal.close());
  modal.addEventListener("close", () => host.remove(), { once: true });

  const logo = brandLogo(event.product, `logo ${event.product}`);
  const title = element("h2", event.preview ? "Zo ziet een prijs eruit" :
    (event.product === "postcode" ? "Prijs op je postcode!" : "Je hebt prijs!"));
  title.id = "ml-celebrate-title";
  const prize = element("p", event.detail || "", "prize");
  prize.hidden = !event.detail;
  prize.setAttribute("aria-live", "polite");
  content.append(close, logo, title, element("p", event.draw, "draw"), prize);
  if (event.offerSound) {
    const sound = element("button", "Speel belletje af", "result");
    sound.type = "button";
    sound.addEventListener("click", () => playChime().catch(() => {
      sound.textContent = "Geluid is geblokkeerd";
    }));
    content.append(sound);
  }
  const resultPrefix = `${PANEL_PATH}?trekking=`;
  if (event.url?.startsWith(resultPrefix) && RESULT_KEY.test(event.url.slice(resultPrefix.length))) {
    const link = element("a", "Bekijk je uitslag", "result");
    link.href = event.url;
    link.addEventListener("click", (clickEvent) => {
      if (!plainLinkClick(clickEvent)) return;
      clickEvent.preventDefault();
      clickEvent.stopPropagation();
      modal.close();
      location.assign(link.href);
    });
    content.append(link);
  }
  modal.append(content);

  const palette = ["#f8d591", brand.color, "#e5a5ff", "#fff3c9"];
  for (const [burst, x, y] of [[0, 19, 25], [1, 82, 24], [2, 72, 69]]) {
    for (let ray = 0; ray < 14; ray++) {
      const particle = element("span", "", "spark");
      particle.setAttribute("aria-hidden", "true");
      const angle = ray * Math.PI / 7;
      const length = 30 + (ray % 5) * 13;
      particle.style.left = `${x}%`;
      particle.style.top = `${y}%`;
      particle.style.setProperty("--x", `${Math.cos(angle) * length}px`);
      particle.style.setProperty("--y", `${Math.sin(angle) * length}px`);
      particle.style.setProperty("--angle", `${ray * 47}deg`);
      particle.style.setProperty("--spark", palette[ray % palette.length]);
      particle.style.setProperty("--delay", `${burst * 0.15}s`);
      modal.append(particle);
    }
  }
  root.append(element("style", CELEBRATION_STYLES), modal);
  document.body.append(host);
  modal.showModal();
  return prize;
}

const receivedCelebrations = new Set();

function staatsCelebrationTotal(entries) {
  let cents = 0;
  let hasOtherPrizes = false;
  let incomplete = false;
  for (const { result } of entries) {
    if (result?.status === "none") continue;
    if (result?.status !== "won") {
      incomplete = true;
      continue;
    }
    for (const line of result.details || []) {
      if (/^Prijs op \d+ van \d+ loten$/.test(line)) continue;
      const description = line.replace(/^[A-Z]{2}\d{5}:\s*/, "");
      for (const detail of description.split(/,\s+/)) {
        const amount = /^(?:XL:\s*)?€\s*(\d{1,3}(?:\.\d{3})*|\d+),(\d{2})$/.exec(detail);
        if (amount) cents += prizeCents(amount[1], amount[2]);
        else if (detail.includes("€")) incomplete = true;
        else hasOtherPrizes = true;
      }
    }
  }
  if (!cents) return "";
  const prefix = incomplete ? "Tot nu toe" : (hasOtherPrizes ? "Totaal geldprijzen" : "Totaal");
  return `${prefix} ${EURO_CURRENCY.format(cents / 100)}`;
}

function vriendenPrizeTotal(results) {
  const amounts = results.map((result) => result.amount);
  return amounts.length && amounts.every(Number.isFinite)
    ? `Totaal ${EURO_CURRENCY.format(amounts.reduce((sum, amount) => sum + amount, 0) / 100)}` : "";
}

async function celebrationPrize(event, hass) {
  const preference = await hass.callWS({ type: "frontend/get_user_data", key: PRIZE_PREFERENCE });
  if (preference?.value !== true) return "";
  const match = RESULT_KEY.exec(event.id || "");
  if (!match || match[1] !== event.product || event.product === "postcode") return event.detail || "";
  try {
    const snapshot = await hass.callWS({ type: "mijn_loten/state" });
    const [, product, period] = match;
    const entries = snapshot.tickets.filter((ticket) => ticket.product === product && (
      NUMBER_GAMES[product] ? ticket.history?.[period] || ticket.result?.period === period : ticket.draw_date === period
    )).map((ticket) => ({
      ticket, result: ticket.history?.[period] || (ticket.result?.period === period ? ticket.result : null),
    }));
    if (product === "vrienden") {
      const results = snapshot.tickets.filter((ticket) => ticket.product === product)
        .map((ticket) => ticket.history?.[period]).filter((result) => result?.status === "won");
      return vriendenPrizeTotal(results) || event.detail || "";
    }
    if (NUMBER_GAMES[product]) {
      const total = numberGameTotal(entries, product);
      return total.won ? total.text : (event.detail || "");
    }
    if (product === "staats") return staatsCelebrationTotal(entries) || event.detail || "";
    const total = eurojackpotDrawTotal(entries);
    return total.won ? total.text : (event.detail || "");
  } catch {
    return event.detail || "";
  }
}

function onDashboard(hass) {
  const path = location.pathname.split("/")[1];
  if (!path || ["home", "lovelace", "lovelace-home"].includes(path)) return true;
  return ["lovelace", "lovelace-home", "home"].includes(hass.panels?.[path]?.component_name);
}

function celebrateOnDashboard(event, hass) {
  if (document.visibilityState !== "visible" || !onDashboard(hass) || receivedCelebrations.has(event.id)) return;
  receivedCelebrations.add(event.id);
  if (receivedCelebrations.size > 24) receivedCelebrations.delete(receivedCelebrations.values().next().value);
  if (event.overlay) {
    const prize = showCelebration({ ...event, detail: "" });
    if (prize) {
      celebrationPrize(event, hass).then((text) => {
        if (!text || !prize.isConnected) return;
        prize.textContent = text;
        prize.hidden = false;
      }).catch(() => { /* Keep the amount hidden if the display preference is unavailable. */ });
    }
  }
  if (event.sound) playChime().catch(() => { /* Browser audio requires a user gesture on some devices. */ });
}

let activeConnection;
let unsubscribeCelebrations;
async function listenForDashboardPrizes() {
  const currentHass = () => document.querySelector("home-assistant")?.hass;
  const hass = currentHass();
  if (!hass?.user?.is_admin || !hass.connection || activeConnection === hass.connection) return;
  activeConnection = hass.connection;
  if (unsubscribeCelebrations) await unsubscribeCelebrations().catch(() => {});
  try {
    unsubscribeCelebrations = await hass.connection.subscribeMessage(
      (event) => celebrateOnDashboard(event, currentHass() || hass), { type: "mijn_loten/celebrations" },
    );
  } catch {
    activeConnection = undefined;
  }
}

if (!customElements.get("mijn-loten-card")) {
  customElements.define("mijn-loten-card", MijnLotenCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "mijn-loten-card", name: "Nederlandse Loterijen", description: "Staatsloterij, Postcode Loterij en Eurojackpot in één overzicht.",
  });
}
if (!customElements.get("mijn-loten-panel")) customElements.define("mijn-loten-panel", MijnLotenPanel);

if (!window.mijnLotenDashboardListener) {
  window.mijnLotenDashboardListener = true;
  window.setInterval(listenForDashboardPrizes, 2500);
  listenForDashboardPrizes();
}
