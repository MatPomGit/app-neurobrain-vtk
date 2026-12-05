"""Offline roadmap validation and progress report."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = re.compile(r"^## (M[0-7])\s+\S.*$")
ITEM = re.compile(r"^- \[([ x])\] (M[0-7]\.[1-9]\d*) (.+)$")
EVIDENCE = re.compile(r"https://github\.com/[\w.-]+/[\w.-]+/(?:(?:issues|pull|actions/runs)/[1-9]\d*|commit/[0-9a-f]{40})")


def summarize(body):
    counts = {f"M{i}": [0, 0] for i in range(8)}
    headings, seen, stage = [], set(), None
    for line in body.splitlines():
        if line.startswith("## M"):
            match = HEADER.fullmatch(line)
            if not match:
                raise ValueError(f"Invalid stage: {line}")
            stage = match[1]
            headings.append(stage)
        elif line.lstrip().startswith(("- [", "* [", "+ [")):
            match = ITEM.fullmatch(line)
            if not match:
                raise ValueError(f"Invalid criterion: {line}")
            checked, key, description = match.groups()
            if key in seen or key.split(".")[0] != stage:
                raise ValueError(f"Duplicate or misplaced criterion: {key}")
            seen.add(key)
            text, sep, evidence = description.partition(" | evidence: ")
            if not text.strip() or (checked == "x" and not sep):
                raise ValueError(f"Missing description or evidence: {key}")
            if sep and not EVIDENCE.fullmatch(evidence):
                raise ValueError(f"Invalid evidence URL: {key}")
            counts[stage][1] += 1
            counts[stage][0] += checked == "x"
    if headings != list(counts) or any(t < 2 for _, t in counts.values()):
        raise ValueError("Require stages M0-M7 in order, at least two criteria each")
    achieved = "PRE-M0"
    for stage, (done, total) in counts.items():
        if done != total:
            break
        achieved = stage
    return achieved, sum(x[0] for x in counts.values()), sum(x[1] for x in counts.values()), counts


def check_roadmap(root=ROOT):
    try:
        summarize((root / "ROADMAP.md").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"ROADMAP: {exc}"]
    return []


def main():
    try:
        stage, done, total, counts = summarize((ROOT / "ROADMAP.md").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"ROADMAP: FAIL: {exc}")
        return 1
    print(f"Roadmap: {stage}; {done}/{total} ({100 * done / total:.1f}%)")
    for name, (n, t) in counts.items():
        print(f"{name}: {n}/{t} ({100 * n / t:.1f}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
