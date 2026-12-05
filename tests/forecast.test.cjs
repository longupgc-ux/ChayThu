const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const html = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");
const inline = html.match(/<script>([\s\S]*?)<\/script>/);
assert.ok(inline, "index.html must include the browser app script");

// Load the actual browser code with idle controls and a disabled external request.
const elements = new Map();
const browser = vm.createContext({
  document: {
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, {value: "", addEventListener() {}});
      return elements.get(id);
    }
  },
  window: {addEventListener() {}},
  location: {protocol: "file:"},
  fetch() { return Promise.reject(new Error("Network disabled for deterministic test")); }
});
vm.runInContext(inline[1], browser, {filename: "index.html"});
const {forecast, adaptiveForecast, parseHistory} =
  vm.runInContext("({forecast, adaptiveForecast, parseHistory})", browser);

const PAIRS = Array.from({length: 100}, (_, i) => String(i).padStart(2, "0"));

function makeHistory(makeTails) {
  return Array.from({length: 1104}, (_, i) => {
    const tails = makeTails(i);
    return {
      date: new Date(Date.UTC(2026, 0, i + 1 + Number(i > 30))).toISOString().slice(0, 10),
      tails,
      special: tails[0]
    };
  });
}

function noisyHistory() {
  let seed = 313_811;
  return makeHistory(() => Array.from({length: 27}, () => {
    seed = (seed * 48_271) % 2_147_483_647;
    return PAIRS[seed % 100];
  }));
}

function appeared(draw, pair, special) {
  return special ? draw.special === pair : draw.tails.includes(pair);
}

function score(training, target, special, theoreticalOnly) {
  const theoretical = special ? 0.01 : 1 - 0.99 ** 27;
  let sum = 0;
  for (const pair of PAIRS) {
    const observed = Number(appeared(target, pair, special));
    const count = training.filter(draw => appeared(draw, pair, special)).length;
    const probability = theoreticalOnly ? theoretical : (count + theoretical * 25) / (training.length + 25);
    sum += (observed - probability) ** 2;
  }
  return sum / 100;
}

function expectedModel(training, special) {
  let theoryLoss = 0;
  let smoothedLoss = 0;
  for (let target = 70; target < 100; target += 1) {
    // This inner prediction has the same five-draw cutoff as the outer forecast.
    const sample = training.filter((_, i) => i <= target - 5);
    theoryLoss += score(sample, training[target], special, true);
    smoothedLoss += score(sample, training[target], special, false);
  }
  return smoothedLoss < theoryLoss ? "smoothed" : "theory";
}

function near(actual, expected) {
  assert.ok(Math.abs(actual - expected) < 1e-12, `Expected ${expected}, got ${actual}`);
}

test("history rejects insufficient, duplicate, unsorted and malformed draws", () => {
  const history = noisyHistory();
  assert.equal(parseHistory(history).length, 1104);
  assert.throws(() => parseHistory(history.slice(1)));
  assert.throws(() => parseHistory([history[0], ...history.slice(0, -1)]));
  assert.throws(() => parseHistory(history.slice().reverse()));
  assert.throws(() => parseHistory([{...history[0], date: "2026-02-30"}, ...history.slice(1)]));
  assert.throws(() => parseHistory([{...history[0], tails: ["00"]}, ...history.slice(1)]));
  const badSpecial = history[0].special === "99" ? "00" : "99";
  assert.throws(() => parseHistory([{...history[0], special: badSpecial}, ...history.slice(1)]));
});

test("all 1000 historical targets and the next draw use exactly the t−5 training window", () => {
  const history = noisyHistory();
  for (const special of [false, true]) {
    for (let i = 104; i <= 1104; i += 1) {
      const target = history[i];
      const result = forecast(history, target, special);
      const expected = history.slice(i - 104, i - 4);
      const baseline = special ? 0.01 : 1 - 0.99 ** 27;
      assert.deepEqual(Array.from(result.training), expected);
      assert.equal(result.ranked.length, 100);
      assert.deepEqual(Array.from(result.ranked, row => row.pair).sort(), PAIRS);
      let previous;
      for (const row of result.ranked) {
        const matches = expected.filter(draw => appeared(draw, row.pair, special)).length;
        assert.equal(row.count, matches);
        near(row.frequency, matches / 100);
        near(row.probability, (matches + baseline * 25) / 125);
        assert.equal(row.appeared, target ? appeared(target, row.pair, special) : null);
        if (previous) {
          assert.ok(previous.count > row.count ||
            (previous.count === row.count && previous.pair < row.pair));
        }
        previous = row;
      }
    }
  }
  const upcoming = forecast(history, undefined, false);
  assert.equal(upcoming.modelScore, null);
  assert.equal(upcoming.baselineScore, null);
});

test("adaptive model choice and daily Brier agree with independent rolling validation", () => {
  const independentData = [noisyHistory(), makeHistory(() => Array(27).fill("00"))];
  const choices = new Set();
  for (const history of independentData) {
    for (const special of [false, true]) {
      for (const i of [104, 121, 1103, 1104]) {
        const result = adaptiveForecast(history, history[i], special);
        const training = history.slice(i - 104, i - 4);
        const choice = expectedModel(training, special);
        assert.equal(result.model, choice);
        choices.add(choice);
        const baseline = special ? 0.01 : 1 - 0.99 ** 27;
        for (const row of result.ranked) {
          near(row.selectedProbability, choice === "smoothed" ? row.probability : baseline);
        }
        if (history[i]) {
          const modelScore = score(training, history[i], special, false);
          const baselineScore = score(training, history[i], special, true);
          near(result.modelScore, modelScore);
          near(result.baselineScore, baselineScore);
          near(result.selectedScore, choice === "smoothed" ? modelScore : baselineScore);
        } else {
          assert.equal(result.selectedScore, null);
        }
      }
    }
  }
  assert.deepEqual(choices, new Set(["theory", "smoothed"]));
});

test("changing all outcomes after the cutoff cannot change estimates or model choice", () => {
  const history = noisyHistory();
  for (const index of [104, 1103, 1104]) {
    const modified = history.map((draw, i) =>
      i <= index - 5 ? draw : {...draw, tails: Array(27).fill("00"), special: "00"});
    for (const special of [false, true]) {
      const before = adaptiveForecast(history, history[index], special);
      const after = adaptiveForecast(modified, modified[index], special);
      assert.equal(before.model, after.model);
      const summaries = result => Array.from(result.ranked, row => [row.pair, row.count, row.probability, row.selectedProbability]);
      assert.deepEqual(summaries(before), summaries(after));
      if (index < history.length) {
        assert.deepEqual(Array.from(after.ranked.filter(row => row.appeared), row => row.pair), ["00"]);
      }
    }
  }
});

test("duplicate endings count once per draw and special scope uses only the special prize", () => {
  const history = makeHistory(() => ["01", ...Array(26).fill("00")]);
  const all = forecast(history, undefined, false);
  const special = forecast(history, undefined, true);
  assert.equal(all.ranked.find(row => row.pair === "00").count, 100);
  assert.equal(all.ranked.find(row => row.pair === "01").count, 100);
  assert.equal(special.ranked.find(row => row.pair === "00").count, 0);
  assert.equal(special.ranked.find(row => row.pair === "01").count, 100);
});
