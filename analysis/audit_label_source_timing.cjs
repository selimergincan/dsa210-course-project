#!/usr/bin/env node
"use strict";

// Post hoc audit of whether the source used for each match label was available
// before kickoff. The primary label dictionary and frozen analysis are untouched.
// This script re-evaluates two affected fixtures from their selected raw pairs,
// then reports a strict pre-match-source sensitivity beside the frozen result.

const fs = require("node:fs");
const path = require("node:path");
const zlib = require("node:zlib");

const ROOT = path.resolve(__dirname, "..");
const OUTPUTS = path.join(ROOT, "outputs");
const AFFECTED_FIXTURES = ["247199", "234919"];
const MIN_GAP_MINUTES = 10;
const MIN_LIST_LENGTH = 10;
const MIN_VALID_BINS_PER_PHASE = 4;
const MIN_CITIES_PER_FIXTURE = 8;

const STRICT_LABELS = {
  // A pre-match beIN source uses #FBvKNY for this same fixture.
  "247199": ["#FBvKNY"],
  // No exact pre-kickoff match hashtag was verified in the targeted search;
  // use the pre-specified canonical fixture-pair fallback in this sensitivity.
  "234919": ["Kayserispor - Fenerbahçe"],
};

const SAME_DAY_EVIDENCE = {
  "247199": {
    source_timing: "post-kickoff result source",
    source_timing_evidence: "Republika page dated 25 February 2023, 21:10; it quotes the club's 4-0 result post. Kickoff was 19:00 TSI.",
    pre_match_evidence: "beIN match-day post with #FBvKNY; the cited article was published 15:27 before the 19:00 kickoff.",
    pre_match_source_url: "https://www.sporekrani.com/haberler/82311/bedava-canli-mac-izle-fenerbahce-konyaspor-25-subat-bein-link",
    strict_label: "#FBvKNY",
  },
  "234919": {
    source_timing: "post-kickoff in-play goal source",
    source_timing_evidence: "FCUpdate's 4 March article quotes Ziggo Sport's #KYSvFB post on Ferdi Kadıoğlu's 0-2 goal; the fixture record gives a 19:00 TSI kickoff.",
    pre_match_evidence: "No exact pre-kickoff match hashtag was verified in the targeted search. This is not evidence that none existed.",
    pre_match_source_url: "",
    strict_label: "Kayserispor - Fenerbahçe",
  },
  "235036": {
    source_timing: "post-match cited source; pre-match exact-label corroboration found",
    source_timing_evidence: "The cited Independent Türkçe article was published the next day and reports the 3-0 result.",
    pre_match_evidence: "A 4 June beIN match-day article published at 13:45 quotes the same #GSvFB tag before the 19:00 kickoff.",
    pre_match_source_url: "https://www.sporekrani.com/haberler/82509/bein-link-galatasaray-fenerbahce-4-haziran-canli-mac-izle",
    strict_label: "#GSvFB",
  },
  "248738": {
    source_timing: "post-kickoff highlights source; pre-match exact-label corroboration found",
    source_timing_evidence: "The atv video page lists datePublished and uploadDate as 2023-06-11T13:40:32-07:00 (23:40:32 TRT), after the 20:45 kickoff. Checked 28 December 2026.",
    pre_match_evidence: "An 11 June article published at 09:31 quotes Fenerbahçe's 10 June official squad post with #FBvİBFK, before the 20:45 kickoff.",
    pre_match_source_url: "https://www.yenisafak.com/spor/kupada-final-gunu-4537569",
    strict_label: "#FBvİBFK",
  },
  "234884": {
    source_timing: "same-day pre-match source verified",
    source_timing_evidence: "The cited match-day article was published at 15:58; kickoff was 20:00.",
    pre_match_evidence: "Cited beIN match-day hashtag source.",
    pre_match_source_url: "https://www.sporekrani.com/haberler/82262/bedava-canli-mac-izle-umraniyespor-fenerbahce-23-ocak-bein-link",
    strict_label: "#ÜMRvFB",
  },
  "234962": {
    source_timing: "same-day pre-match source verified",
    source_timing_evidence: "The cited match-day article was published at 15:35; kickoff was 20:30.",
    pre_match_evidence: "Cited beIN match-day hashtag source.",
    pre_match_source_url: "https://www.sporekrani.com/haberler/82423/bedava-canli-mac-izle-fenerbahce-ankaragucu-15-nisan-bein-link",
    strict_label: "#FBvANK",
  },
  "234982": {
    source_timing: "same-day pre-match source verified",
    source_timing_evidence: "The cited match-day article was published at 15:51; kickoff was 20:00.",
    pre_match_evidence: "Cited beIN match-day hashtag source.",
    pre_match_source_url: "https://www.sporekrani.com/haberler/82436/bedava-canli-mac-izle-fenerbahce-istanbulspor-24-nisan-bein-link",
    strict_label: "#FBvİST",
  },
  "234991": {
    source_timing: "same-day pre-match source verified",
    source_timing_evidence: "The cited match-day article was published at 14:56; kickoff was 19:00.",
    pre_match_evidence: "Cited beIN match-day hashtag source.",
    pre_match_source_url: "https://www.sporekrani.com/haberler/82442/bedava-canli-mac-izle-sivasspor-fenerbahce-29-nisan-bein-link",
    strict_label: "#SVSvFB",
  },
};

function parseCsvLine(line) {
  const fields = [];
  let value = "";
  let quoted = false;
  for (let i = 0; i < line.length; i += 1) {
    const char = line[i];
    if (char === '"') {
      if (quoted && line[i + 1] === '"') {
        value += '"';
        i += 1;
      } else {
        quoted = !quoted;
      }
    } else if (char === "," && !quoted) {
      fields.push(value);
      value = "";
    } else {
      value += char;
    }
  }
  fields.push(value);
  return fields;
}

function readCsv(file) {
  const lines = fs.readFileSync(file, "utf8").replace(/^\uFEFF/, "").trimEnd().split(/\r?\n/);
  const headers = parseCsvLine(lines[0]);
  return lines.slice(1).map((line) => {
    const values = parseCsvLine(line);
    return Object.fromEntries(headers.map((header, index) => [header, values[index] ?? ""]));
  });
}

function writeCsv(file, headers, rows) {
  const quote = (value) => {
    const text = String(value ?? "");
    return /[",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
  };
  const lines = [headers.join(","), ...rows.map((row) => headers.map((key) => quote(row[key])).join(","))];
  fs.writeFileSync(file, `${lines.join("\n")}\n`, "utf8");
}

function normalizeLabel(value) {
  return value.normalize("NFC")
    .replace(/I/g, "ı")
    .replace(/İ/g, "i")
    .toLowerCase()
    .replace(/\p{P}/gu, " ")
    .trim()
    .replace(/\s+/g, " ");
}

function recordKey(recordId) {
  const separator = recordId.lastIndexOf("|");
  const filename = recordId.slice(0, separator);
  const timestamp = recordId.slice(separator + 1);
  return `${filename}|${Date.parse(timestamp)}`;
}

function mean(values) {
  if (!values.length) throw new Error("Cannot average an empty collection");
  return values.reduce((total, value) => total + value, 0) / values.length;
}

function sameRate(left, right) {
  return Math.abs(left - right) < 1e-12;
}

function main() {
  const labels = readCsv(path.join(ROOT, "data", "match_labels.csv"));
  const fixtures = readCsv(path.join(ROOT, "data", "fixtures_2023_h1.csv"));
  const primary = readCsv(path.join(OUTPUTS, "fixture_phase_summary.csv"));
  const overall = readCsv(path.join(OUTPUTS, "overall_summary.csv"))[0];
  const windows = readCsv(path.join(OUTPUTS, "paired_windows.csv"));
  const fixtureById = new Map(fixtures.map((row) => [row.fixture_id, row]));
  const labelById = new Map(labels.filter((row) => row.tier === "primary" && row.status === "verified")
    .map((row) => [row.fixture_id, row]));
  const primaryById = new Map(primary.map((row) => [row.fixture_id, row]));

  const auditRows = labels.filter((label) => label.tier === "primary" && label.status === "verified").map((label) => {
    const fixture = fixtureById.get(label.fixture_id);
    const matchDate = fixture.kickoff_tsi.slice(0, 10);
    const extra = SAME_DAY_EVIDENCE[label.fixture_id];
    let timing = extra?.source_timing;
    let evidence = extra?.source_timing_evidence;
    let preEvidence = extra?.pre_match_evidence ?? "";
    let preUrl = extra?.pre_match_source_url ?? "";
    let strictLabel = extra?.strict_label ?? label.label;
    if (!timing) {
      if (label.label_type === "canonical_fixture_pair") {
        timing = "official fixture record; event schedule predates kickoff";
        evidence = "The fixture ledger joins short team names in official home-away order. The exact webpage publication timestamp is not used.";
      } else if (label.source_date < matchDate) {
        timing = "source calendar date precedes fixture date";
        evidence = "The archived label-source date is earlier than the local fixture date.";
      } else {
        timing = "same-day source time not separately audited";
        evidence = "No exact source-time verification was recorded for this match-day page.";
      }
    }
    return {
      fixture_id: label.fixture_id,
      fixture: `${fixture.home} - ${fixture.away}`,
      kickoff_tsi: fixture.kickoff_tsi,
      primary_label: label.label,
      source_date: label.source_date,
      cited_source_url: label.source_url,
      source_timing_assessment: timing,
      source_timing_evidence: evidence,
      pre_match_corroboration: preEvidence,
      pre_match_source_url: preUrl,
      strict_sensitivity_label: strictLabel,
      note: extra?.strict_label && extra.strict_label !== label.label
        ? "Exploratory recoding only; frozen primary dictionary remains unchanged."
        : "Frozen primary dictionary remains unchanged.",
    };
  });

  const selectedRows = windows.filter((row) => AFFECTED_FIXTURES.includes(row.fixture_id));
  const wanted = new Map();
  for (const row of selectedRows) {
    for (const column of ["country_record_id", "city_record_id"]) {
      if (row[column]) wanted.set(recordKey(row[column]), null);
    }
  }
  const files = new Set([...wanted.keys()].map((key) => `${key.slice(0, key.lastIndexOf("|"))}.gz`));
  for (const filename of files) {
    const compressed = fs.readFileSync(path.join(ROOT, "data", "raw", filename));
    const content = zlib.gunzipSync(compressed).toString("utf8");
    for (const line of content.split(/\r?\n/)) {
      if (!line) continue;
      const record = JSON.parse(line);
      const key = `${filename.slice(0, -3)}|${Date.parse(record.as_of)}`;
      if (wanted.has(key)) wanted.set(key, record.trends.map((trend) => normalizeLabel(trend.name)));
    }
  }
  const missingRecords = [...wanted].filter(([, trends]) => trends === null).map(([key]) => key);
  if (missingRecords.length) throw new Error(`Selected source records missing: ${missingRecords.slice(0, 5).join("; ")}`);

  function recalculateFixture(fixtureId, candidateLabels) {
    const aliases = new Set(candidateLabels.map(normalizeLabel));
    const groups = new Map();
    for (const row of selectedRows.filter((item) => item.fixture_id === fixtureId)) {
      if (!row.cell_10 || !["both", "neither", "city_only", "country_only"].includes(row.cell_10)) continue;
      if (Number(row.time_gap_minutes) > MIN_GAP_MINUTES || Number(row.minimum_list_length) < MIN_LIST_LENGTH) continue;
      const key = `${row.phase}|${row.city}`;
      const country = wanted.get(recordKey(row.country_record_id)).slice(0, 10);
      const city = wanted.get(recordKey(row.city_record_id)).slice(0, 10);
      const countryPresent = country.some((name) => aliases.has(name));
      const cityPresent = city.some((name) => aliases.has(name));
      const group = groups.get(key) ?? { valid: 0, mismatch: 0 };
      group.valid += 1;
      if (countryPresent !== cityPresent) group.mismatch += 1;
      groups.set(key, group);
    }

    const phaseRates = { pre: [], post: [] };
    for (const [key, group] of groups) {
      const [phase] = key.split("|");
      if (group.valid) phaseRates[phase].push({ city: key.slice(phase.length + 1), valid: group.valid, rate: group.mismatch / group.valid });
    }
    const eligibleCities = phaseRates.pre.filter((pre) => {
      const post = phaseRates.post.find((item) => item.city === pre.city);
      return pre.valid >= MIN_VALID_BINS_PER_PHASE && post?.valid >= MIN_VALID_BINS_PER_PHASE;
    });
    const cityCount = eligibleCities.length;
    if (cityCount < MIN_CITIES_PER_FIXTURE) throw new Error(`${fixtureId}: only ${cityCount} cities meet the frozen threshold`);
    const eligible = new Set(eligibleCities.map((item) => item.city));
    const pre = mean(phaseRates.pre.filter((item) => eligible.has(item.city)).map((item) => item.rate));
    const post = mean(phaseRates.post.filter((item) => eligible.has(item.city)).map((item) => item.rate));
    return { fixture_id: fixtureId, eligible_cities: cityCount, pre, post, delta: post - pre };
  }

  const alternateSummaries = new Map();
  for (const fixtureId of AFFECTED_FIXTURES) {
    const original = recalculateFixture(fixtureId, [labelById.get(fixtureId).label]);
    const expected = primaryById.get(fixtureId);
    if (!sameRate(original.pre, Number(expected.pre_top10_mismatch_rate))
      || !sameRate(original.post, Number(expected.post_top10_mismatch_rate))) {
      throw new Error(`${fixtureId}: raw original-label rates do not reproduce the published fixture summary`);
    }
    alternateSummaries.set(fixtureId, recalculateFixture(fixtureId, STRICT_LABELS[fixtureId]));
  }

  const strictPre = [];
  const strictPost = [];
  const excludedPre = [];
  const excludedPost = [];
  for (const row of primary) {
    if (AFFECTED_FIXTURES.includes(row.fixture_id)) {
      const alternative = alternateSummaries.get(row.fixture_id);
      strictPre.push(alternative.pre);
      strictPost.push(alternative.post);
    } else {
      strictPre.push(Number(row.pre_top10_mismatch_rate));
      strictPost.push(Number(row.post_top10_mismatch_rate));
    }
    if (!AFFECTED_FIXTURES.includes(row.fixture_id)) {
      excludedPre.push(Number(row.pre_top10_mismatch_rate));
      excludedPost.push(Number(row.post_top10_mismatch_rate));
    }
  }

  const results = [
    {
      scenario: "frozen_primary",
      n_fixtures: primary.length,
      pre_mean_mismatch_rate: Number(overall.pre_mean_mismatch_rate),
      post_mean_mismatch_rate: Number(overall.post_mean_mismatch_rate),
      post_minus_pre: Number(overall.mean_difference),
      interpretation: "Pre-analysis estimate; the 95% match-clustered interval is -0.77 to +8.06 percentage points.",
    },
    {
      scenario: "strict_pre_match_source_labels_for_two_affected_fixtures",
      n_fixtures: strictPre.length,
      pre_mean_mismatch_rate: mean(strictPre),
      post_mean_mismatch_rate: mean(strictPost),
      post_minus_pre: mean(strictPost) - mean(strictPre),
      interpretation: "Post hoc descriptive sensitivity; #FBvKNY replaces #FBvKON, and the Kayserispor-Fenerbahçe canonical pair replaces #KYSvFB.",
    },
    {
      scenario: "exclude_two_hashtags_without_verified_pre_kickoff_corroboration",
      n_fixtures: excludedPre.length,
      pre_mean_mismatch_rate: mean(excludedPre),
      post_mean_mismatch_rate: mean(excludedPost),
      post_minus_pre: mean(excludedPost) - mean(excludedPre),
      interpretation: "Post hoc descriptive sensitivity; omit fixtures 247199 and 234919 without changing other labels.",
    },
  ];

  writeCsv(path.join(OUTPUTS, "label_source_timing_audit.csv"), [
    "fixture_id", "fixture", "kickoff_tsi", "primary_label", "source_date", "cited_source_url",
    "source_timing_assessment", "source_timing_evidence", "pre_match_corroboration",
    "pre_match_source_url", "strict_sensitivity_label", "note",
  ], auditRows);
  writeCsv(path.join(OUTPUTS, "source_timing_sensitivity.csv"), [
    "scenario", "n_fixtures", "pre_mean_mismatch_rate", "post_mean_mismatch_rate", "post_minus_pre", "interpretation",
  ], results);

  for (const result of results) {
    console.log(`${result.scenario}: n=${result.n_fixtures}, pre=${result.pre_mean_mismatch_rate}, post=${result.post_mean_mismatch_rate}, delta=${result.post_minus_pre}`);
  }
  console.log(`Audited ${auditRows.length} label rows; raw-pair recheck covered ${selectedRows.length} pairs and ${files.size} compressed monthly files.`);
}

main();
