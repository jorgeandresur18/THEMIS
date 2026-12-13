import assert from "node:assert/strict";
import test from "node:test";
import { coverage } from "../app/workspace/cases/coverage.ts";

const day = (value) => `2024-04-${String(value).padStart(2, "0")}`;
const period = (start, end) => ({
  start_date: start === null ? null : day(start),
  end_date: end === null ? null : day(end),
});
const segment = (start, end, status) => ({ start: day(start), end: day(end), status });
const work = [period(1, 20)];

test("full declared coverage on an inclusive cutoff; overlapping periods are not duplicated", () => {
  const result = coverage(work, [period(8, 15), period(1, 8)], day(15));
  assert.deepEqual(result.segments, [segment(1, 15, "declared")]);
});

test("late start, interruption and future affiliation are distinguished on the timeline", () => {
  const result = coverage(work, [period(5, 8), period(10, 13), period(20, 22)], day(14));
  assert.deepEqual(result.segments, [
    segment(1, 4, "no_evidence"),
    segment(5, 8, "declared"),
    segment(9, 9, "no_evidence"),
    segment(10, 13, "declared"),
    segment(14, 14, "no_evidence"),
  ]);
});

test("absence of evidence differs from an unbounded declaration", () => {
  assert.deepEqual(coverage(work, [], day(20)).segments, [segment(1, 20, "no_evidence")]);
  const result = coverage([...work, period(null, 7)], [period(4, null), period(8, 11)], day(20));
  assert.equal(result.incompleteWork, true);
  assert.equal(result.incompleteAffiliation, true);
  assert.deepEqual(result.segments, [
    segment(1, 7, "indeterminate"), segment(8, 11, "declared"), segment(12, 20, "indeterminate"),
  ]);
});

test("reports only worked segments and preserves coverage across separate work periods", () => {
  const result = coverage([period(1, 4), period(9, 12)], [period(2, 10)], day(12));
  assert.deepEqual(result.segments, [
    segment(1, 1, "no_evidence"), segment(2, 4, "declared"),
    segment(9, 10, "declared"), segment(11, 12, "no_evidence"),
  ]);
});

test("cut before work produces no segments and malformed cutoffs are rejected", () => {
  assert.deepEqual(coverage([period(4, 7)], [], day(3)).segments, []);
  for (const cutoff of ["", "2024-02-31", "2024-4-1"]) {
    assert.throws(() => coverage(work, [], cutoff), RangeError);
  }
});
