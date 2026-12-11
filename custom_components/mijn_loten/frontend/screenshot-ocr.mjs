/** Preview extraction. The only network requests load OCR assets from Home Assistant. */

const ASSETS = new URL("./ocr/", import.meta.url);
const MAX_FILE_BYTES = 12 * 1024 * 1024;
const MAX_IMAGE_PIXELS = 40_000_000;
const MAX_EDGE = 2300;
const TIME_LIMIT = 60_000;
const ROW_LABEL = /^(?:(?:speelrij|speelregel|rij|regel|combinatie|spelrij)\s*(?:\d{1,2}|[a-z])?\s*(?:[:.)-]\s*)?)/i;
const GROUP_LABEL = /^(?:(?:hoofdgetallen|getallen|nummers|bonus(?:getallen|nummers)?|sterren|eurogetallen)\b\s*[:=]?\s*)/i;
const BONUS_LABEL = /\b(?:bonus(?:getallen|nummers)?|sterren|eurogetallen)\b/i;

function balls(text) {
  const clean = text.replace(ROW_LABEL, "").replace(GROUP_LABEL, "").trim();
  if (!/^\d{1,2}(?:[\s,;|+•·:–—-]+\d{1,2})*$/.test(clean)) return [];
  return clean.split(/[\s,;|+•·:–—-]+/).map(Number);
}

function valid(numbers, count, max) {
  return numbers.length === count && numbers.every((number) => number > 0 && number <= max) &&
    new Set(numbers).size === count;
}

const POULE_LABEL = /^(?:(?:eurojackpot\s+)?poulespel(?:[\s-]*(?:nummer(?:s)?|nr\.?))?|(?:deelname|lot)[\s-]*(?:nummer(?:s)?|nr\.?))\s*[:#-]?\s*/i;
const POULE_METADATA = /^(?:barcode|streepjescode|controle(?:nummer|code)|trekking(?:sdatum)?|datum|betaling)(?:\s*[:#-]\s*)?$/i;

function extractPouleCodes(text) {
  const codes = new Set();
  let label = false;
  let metadata = false;
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line) continue;
    if (POULE_METADATA.test(line)) {
      label = false;
      metadata = true;
      continue;
    }
    const match = POULE_LABEL.exec(line);
    if (metadata && !match) {
      metadata = false;
      continue;
    }
    metadata = false;
    const tail = match ? line.slice(match[0].length).trim() : line;
    if (!tail) {
      label = Boolean(match);
      continue;
    }
    const explicit = Boolean(match) || label;
    const candidates = tail.split(/[\s,;|]+/);
    const validCode = (code) => /^[0-9]{1,20}$/.test(code) && /[1-9]/.test(code) &&
      (explicit || (code.length >= 6 && !/^20[0-9]{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12][0-9]|3[01])$/.test(code)));
    if (candidates.every(validCode)) for (const code of candidates) codes.add(code);
    label = false;
  }
  return [...codes];
}

const LOT_NUMBER = {
  staats: /(?:^|[^A-Z0-9])([A-Z][ \t]?[A-Z])[ \t–-]*(\d{5})(?![A-Z0-9])/gi,
  miljoenenspel: /(?:^|[^A-Z0-9])(\d{5})[ \t–-]*([A-Z])(?![A-Z0-9])/gi,
  vrienden: /(?<![A-Z0-9])([0-9]{5})[ \t–—-]*([A-Z][ \t]?[A-Z])(?![A-Z0-9])/gi,
};

function extractLotNumbers(text, game) {
  const pattern = LOT_NUMBER[game];
  const codes = new Set();
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (/^(?:barcode|streepjescode|controlecode|trekkingsdatum|datum)\b/i.test(line)) continue;
    for (const [, left, right] of line.matchAll(pattern)) {
      const separator = game === "vrienden" ? "-" : " ";
      codes.add(`${left.replace(/\s/g, "").toUpperCase()}${separator}${right.replace(/\s/g, "").toUpperCase()}`);
    }
  }
  return [...codes];
}

function extractBingoCard(text) {
  const candidates = new Map();
  let grid = [];
  const save = () => {
    const numbers = grid.flat();
    if (valid(numbers, 15, 45) && grid.every((row) => row.length === grid[0].length)) {
      const key = [...numbers].sort((a, b) => a - b).join(",");
      candidates.set(key, numbers);
    }
    grid = [];
  };
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line) continue;
    const corrected = line.replace(/[0-9Oo]+/g, (token) => {
      if (token.length > 3 || !/[Oo]/.test(token) || !/[0-9]/.test(token)) return token;
      return token.replace(/[Oo]/g, "0").replace(/^0(?=[0-9]{2}$)/, "");
    });
    const values = balls(corrected);
    if (![1, 3, 5, 15].includes(values.length)) {
      save();
      continue;
    }
    if (grid.length && grid[0].length !== values.length) save();
    if (values.length === 15) {
      save();
      grid = [values];
      save();
    } else {
      grid.push(values);
    }
  }
  save();
  return candidates.size === 1 ? [{ numbers: candidates.values().next().value }] : [];
}

function extractLuckyRows(text, suggest = false) {
  const rows = [];
  const blocks = [[]];
  let heading = false;
  const labels = /^(?:(?:speelrij|speelregel|rij|lot)\s*#?\d{1,2}|(?:je |jouw |gekozen )?(?:geluks)?getallen)\b\s*[:=]?\s*/i;
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line) continue;
    if (/^(?:speelrij|speelregel|rij|lot)\s*#?\d{1,2}\b/i.test(line)) blocks.push([]);
    const block = blocks.at(-1);
    block.push(line);
    const label = labels.exec(line);
    const remaining = label ? line.slice(label[0].length).trim() : line;
    const rest = remaining.split(/\s+(?=(?:inleg|bonusspel)\b)/i)[0].replace(/[|·;:]\s*$/, "");
    // Unlabelled dates, times and prices should never be read as a lucky number.
    if (/^\d{1,2}[.\/-]\d{1,2}[.\/-]\d{2,4}$/.test(rest) || /^\d{1,2}:\d{2}$/.test(rest)) {
      heading = false;
      continue;
    }
    const numbers = balls(rest);
    const minimum = label || heading ? 1 : 2;
    if (numbers.length >= minimum && numbers.length <= 10 && valid(numbers, numbers.length, 80)) {
      rows.push({ numbers, block });
    }
    heading = Boolean(label) && !rest;
  }
  return rows.map(({ numbers, block }) => {
    if (!suggest) return { numbers };
    const uniqueBlock = blocks.length > 1 && block !== blocks[0] &&
      rows.filter((entry) => entry.block === block).length === 1;
    // Multiple rows without clear boundaries cannot safely inherit their neighbours' settings.
    const options = uniqueBlock ? luckyOptions(block.join("\n")) :
      rows.length === 1 && blocks.length <= 1 ? luckyOptions(text) : {};
    return { numbers, ...options };
  });
}

function uniqueValue(values) {
  const valuesFound = new Set(values);
  return valuesFound.size === 1 ? valuesFound.values().next().value : undefined;
}

function uncertainBoolean(text, positive, negative) {
  return uniqueValue([
    ...(positive.test(text) ? [true] : []),
    ...(negative.test(text) ? [false] : []),
  ]);
}

function luckyOptions(text) {
  const stake = uniqueValue([...text.matchAll(
    /(?:^|[|·;\n])\s*(?:(?:basis)?inleg|inzet)(?:\s+per\s+(?:lot|trekking))?[ \t]*[:=]?[ \t]*(?:€|EUR)?[ \t]*(\d{1,2})[,.](\d{2})(?!\d)(?=[ \t]*(?:$|[\n|·;]|bonusspel\b))/gi
  )].map(([, euros, cents]) => Number(euros) * 100 + Number(cents)));
  const bonus = uncertainBoolean(text,
    /\bbonusspel[ \t]*[:=]?[ \t]*(?:ja|aan|actief|ingeschakeld|inbegrepen)\b|\b(?:met|inclusief)\s+bonusspel\b/i,
    /\bbonusspel[ \t]*[:=]?[ \t]*(?:nee|uit|uitgeschakeld)\b|\bzonder\s+bonusspel\b/i);
  if (bonus === true && stake > 450) return {};
  return {
    ...(stake >= 150 && stake <= 2250 && stake % 150 === 0 ? { stake } : {}),
    ...(bonus === undefined ? {} : { bonus }),
  };
}

const DRAW_MONTHS = [
  "januari", "februari", "maart", "april", "mei", "juni",
  "juli", "augustus", "september", "oktober", "november", "december",
];

function drawDate(text) {
  const dates = [];
  const labels = /(?:^|[^\p{L}])(?:trekkingsdatum|datum\s+trekking|(?:oudejaars|koningsdag|droomsalaris)?trekking(?:\s+op)?)\b[\s:=]*/giu;
  for (const match of text.matchAll(labels)) {
    const tail = text.slice(match.index + match[0].length);
    const iso = /^(20\d{2})-(\d{2})-(\d{2})\b/.exec(tail);
    const numeric = /^(\d{1,2})[./-](\d{1,2})[./-](20\d{2})\b/.exec(tail);
    const words = /^(?:(?:maandag|dinsdag|woensdag|donderdag|vrijdag|zaterdag|zondag)[, ]+)?(\d{1,2})\s+([a-z]+)\.?\s+(20\d{2})\b/i.exec(tail);
    let year, month, day;
    if (iso) [, year, month, day] = iso;
    else if (numeric) [, day, month, year] = numeric;
    else if (words) {
      [, day, , year] = words;
      const name = words[2].toLowerCase();
      month = DRAW_MONTHS.findIndex((value) => value === name || value.slice(0, 3) === name) + 1;
    } else continue;
    const value = `${year}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
    const parsed = new Date(value);
    if (!Number.isNaN(parsed.getTime()) && parsed.toISOString().slice(0, 10) === value) dates.push(value);
  }
  return uniqueValue(dates);
}

export function extractScreenshot(text, game) {
  if (game === "luckyday") return { rows: extractLuckyRows(text, true), fields: {} };
  const rows = extractRows(text, game);
  if (game !== "staats" && game !== "staats-bundle") return { rows, fields: {} };
  // A list of loose tickets may contain different lotdelen, draws or XL choices.
  if (game === "staats" && rows.length !== 1) return { rows, fields: {} };
  const date = drawDate(text);
  const fraction = uniqueValue([
    ...(/\b(?:heel|volledig)\s+(?:staats)?lot\b|\blotdeel\s*[:=]\s*(?:heel|volledig|1\/1)\b/i.test(text) ? ["whole"] : []),
    ...(/\bhalf\s+(?:staats)?lot\b|\blotdeel\s*[:=]\s*half\b|\b1\s*\/\s*2\s*(?:staats)?lot\b|\blotdeel\s*[:=]\s*1\s*\/\s*2\b/i.test(text) ? ["HALF"] : []),
    ...(/\b1\s*\/\s*5\s*(?:staats)?lot\b|\blotdeel\s*[:=]\s*1\s*\/\s*5\b|\been\s+vijfde\s+(?:staats)?lot\b/i.test(text) ? ["ONE_FIFTH"] : []),
  ]);
  const xl = uncertainBoolean(text,
    /\bXL[ \t]*[:=]?[ \t]*(?:ja|aan|actief|ingeschakeld|inbegrepen)\b|\b(?:met|inclusief)\s+XL\b/i,
    /\bXL[ \t]*[:=]?[ \t]*(?:nee|uit|uitgeschakeld)\b|\bzonder\s+XL\b/i);
  return { rows, fields: {
    ...(date ? { date } : {}),
    ...(fraction && game === "staats" ? { fraction } : {}),
    ...(xl === undefined ? {} : { xl }),
  } };
}

export function extractRows(text, game) {
  if (game === "poule") return extractPouleCodes(text);
  if (game === "staats" || game === "staats-bundle") return extractLotNumbers(text, "staats");
  if (game === "miljoenenspel" || game === "vrienden") return extractLotNumbers(text, game);
  if (game === "vrienden-bingo") return extractBingoCard(text);
  if (game === "luckyday") return extractLuckyRows(text);
  if (game !== "lotto" && game !== "eurojackpot") return [];
  const rows = [];
  let main = null;
  let bonusHeading = false;
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line) continue;
    if (game === "lotto") {
      const row = balls(line);
      if (valid(row, 6, 45)) rows.push({ numbers: row });
      continue;
    }

    const delimiter = BONUS_LABEL.exec(line);
    if (delimiter?.index > 0) {
      const numbers = balls(line.slice(0, delimiter.index).replace(/[+:|–—-]\s*$/, ""));
      const bonus = balls(line.slice(delimiter.index));
      if (valid(numbers, 5, 50) && valid(bonus, 2, 12)) rows.push({ numbers, bonus });
      main = null;
      bonusHeading = false;
      continue;
    }
    const row = balls(line);
    if (valid(row.slice(0, 5), 5, 50) && valid(row.slice(5), 2, 12)) {
      rows.push({ numbers: row.slice(0, 5), bonus: row.slice(5) });
    } else if (main && valid(row, 2, 12)) {
      rows.push({ numbers: main, bonus: row });
    } else if (main && !bonusHeading && BONUS_LABEL.test(line) && row.length === 0 &&
               /^(?:bonus(?:getallen|nummers)?|sterren|eurogetallen)\s*:?$/i.test(line)) {
      bonusHeading = true;
      continue;
    }
    main = valid(row, 5, 50) ? row : null;
    bonusHeading = false;
  }
  return rows;
}

function untilAbort(promise, signal) {
  signal.throwIfAborted();
  let listener;
  const aborted = new Promise((_, reject) => {
    listener = () => reject(signal.reason);
    signal.addEventListener("abort", listener, { once: true });
  });
  return Promise.race([promise, aborted]).finally(() => signal.removeEventListener("abort", listener));
}

async function screenshotCanvas(file, signal) {
  const url = URL.createObjectURL(file);
  const image = new Image();
  try {
    image.src = url;
    await untilAbort(image.decode(), signal);
    const { naturalWidth: width, naturalHeight: height } = image;
    if (!width || !height || width * height > MAX_IMAGE_PIXELS) {
      throw new Error("Deze afbeelding is te groot. Snijd het screenshot bij tot de speelrijen.");
    }
    const scale = Math.min(1.6, MAX_EDGE / Math.max(width, height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.max(1, Math.round(width * scale));
    canvas.height = Math.max(1, Math.round(height * scale));
    const context = canvas.getContext("2d", { alpha: false });
    if (!context) throw new Error("Deze browser kan de afbeelding niet verwerken.");
    context.fillStyle = "white";
    context.fillRect(0, 0, canvas.width, canvas.height);
    context.drawImage(image, 0, 0, canvas.width, canvas.height);
    return canvas;
  } finally {
    URL.revokeObjectURL(url);
  }
}

export async function readScreenshot(file, game, controller, onProgress) {
  if (!["image/png", "image/jpeg", "image/webp"].includes(file.type)) {
    throw new Error("Kies een screenshot als PNG, JPEG of WebP.");
  }
  if (file.size > MAX_FILE_BYTES) {
    throw new Error("Kies een screenshot van maximaal 12 MB.");
  }
  if (!window.WebAssembly || !window.Worker) {
    throw new Error("Deze browser ondersteunt geen lokale tekstherkenning. Voer je speelrijen handmatig in.");
  }

  const signal = controller.signal;
  const timer = setTimeout(() => controller.abort(new Error(
    "Het uitlezen duurde te lang. Probeer een bijgesneden screenshot.",
  )), TIME_LIMIT);
  let canvas;
  let worker;
  try {
    canvas = await screenshotCanvas(file, signal);
    const { default: engine } = await untilAbort(import(new URL("tesseract.esm.min.js", ASSETS)), signal);
    const starting = engine.createWorker("eng", 1, {
      workerPath: new URL("worker.min.js", ASSETS).href,
      workerBlobURL: false,
      // Portable LSTM build. It works without SIMD, which some older mobile browsers lack.
      corePath: new URL("tesseract-core-lstm.wasm.js", ASSETS).href,
      langPath: ASSETS.href,
      cacheMethod: "none",
      errorHandler: () => controller.abort(new Error("Het uitlezen is mislukt. Probeer een bijgesneden screenshot.")),
      logger: ({ status, progress }) => {
        if (!signal.aborted && status === "recognizing text") onProgress(Math.round(progress * 100));
      },
    }).then((started) => {
      if (signal.aborted) {
        started.terminate().catch(() => {});
        throw signal.reason;
      }
      return started;
    });
    worker = await untilAbort(starting, signal);

    let best = { rows: [], fields: {} };
    // A block works for rows of text. Sparse mode can rescue layouts with widely spaced numbers.
    for (const layout of [engine.PSM.SINGLE_BLOCK, engine.PSM.SPARSE_TEXT]) {
      await untilAbort(worker.setParameters({ tessedit_pageseg_mode: layout }), signal);
      const { data } = await untilAbort(worker.recognize(canvas), signal);
      const draft = extractScreenshot(data.text, game);
      if (draft.rows.length) {
        best = draft;
        break;
      }
    }
    return best;
  } finally {
    clearTimeout(timer);
    if (canvas) canvas.width = canvas.height = 0;
    if (worker) await worker.terminate().catch(() => {});
  }
}
