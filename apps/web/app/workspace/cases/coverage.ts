type Period = { start_date?: string | null; end_date?: string | null };
type Range = { start: number; end: number };
type Segment = {
  start: string;
  end: string;
  status: "declared" | "no_evidence" | "indeterminate";
};

const dayLength = 86_400_000;
const day = (value: string) => Date.parse(value) / dayLength;
const date = (value: number) => new Date(value * dayLength).toISOString().slice(0, 10);

function bounded(periods: Period[], cutoff: number) {
  const ranges: Range[] = [];
  let incomplete = false;
  for (const period of periods) {
    if (period.start_date && day(period.start_date) > cutoff) continue;
    if (!period.start_date || !period.end_date) {
      incomplete = true;
      continue;
    }
    ranges.push({ start: day(period.start_date), end: Math.min(day(period.end_date), cutoff) });
  }
  ranges.sort((left, right) => left.start - right.start || left.end - right.end);
  const merged: Range[] = [];
  for (const range of ranges) {
    const last = merged.at(-1);
    if (last && range.start <= last.end + 1) last.end = Math.max(last.end, range.end);
    else merged.push(range);
  }
  return { ranges: merged, incomplete };
}

export function coverage(work: Period[], affiliation: Period[], asOf: string) {
  const cutoff = day(asOf);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(asOf) || !Number.isFinite(cutoff) || date(cutoff) !== asOf) {
    throw new RangeError("Fecha de corte inválida");
  }
  const labor = bounded(work, cutoff);
  const reported = bounded(affiliation, cutoff);
  const segments: Segment[] = [];
  const gap = reported.incomplete ? "indeterminate" : "no_evidence";
  function append(start: number, end: number, status: Segment["status"]) {
    if (start <= end) segments.push({ start: date(start), end: date(end), status });
  }
  let index = 0;
  for (const workRange of labor.ranges) {
    let start = workRange.start;
    while (index < reported.ranges.length && reported.ranges[index].end < start) index++;
    while (index < reported.ranges.length) {
      const interval = reported.ranges[index];
      if (interval.start > workRange.end) break;
      append(start, interval.start - 1, gap);
      append(Math.max(start, interval.start), Math.min(workRange.end, interval.end), "declared");
      start = interval.end + 1;
      if (start > workRange.end) break;
      index++;
    }
    append(start, workRange.end, gap);
  }
  return { segments, incompleteWork: labor.incomplete, incompleteAffiliation: reported.incomplete };
}
