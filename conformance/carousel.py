"""Derived carousel documents for the offline reference verifier and vector builder."""
import csv
import hashlib
import io
from html import escape
from pathlib import Path

STATUSES = "passed failed error timed_out not_tested flaky needs_human_review".split()
REVIEWABLE = {"passed", "failed", "flaky", "needs_human_review"}


class Invalid(ValueError):
    def __init__(self, rule, message):
        self.rule = rule
        super().__init__(message)


def index_entry(evidence, path, digest, signature):
    return dict(run_id=evidence["execution"]["run_id"], path=path, sha256=digest,
                spec_version=evidence["spec"]["version"], subject=evidence["subject"],
                mode=evidence["execution"]["mode"], limitations=evidence["limitations"],
                started_at=evidence["execution"]["started_at"],
                finished_at=evidence["execution"].get("finished_at"), signature=signature)


def index(entries, plan):
    entries = sorted(entries, key=lambda entry: entry["run_id"])
    payload = "".join(entry["sha256"] + "\n" for entry in entries).encode()
    return dict(spec=dict(name="agentcarousel-spec/carousel", version="0.1.0"),
                id="sha256:" + hashlib.sha256(payload).hexdigest(), plan=plan, runs=entries)


def derive(document, cases, reviews, signed=False):
    planned = document["plan"]["groups"]
    groups = {}
    assignments = {}
    for group in planned:
        key = group["id"]
        if key in groups or group["planned"] < len(group["run_ids"]):
            raise Invalid("CAR-003", "duplicate group or too many attempts")
        groups[key] = group
        for rid in group["run_ids"]:
            if rid in assignments:
                raise Invalid("CAR-003", "multiple assignments")
            assignments[rid] = key
    if groups and assignments.keys() != cases.keys():
        raise Invalid("CAR-003", "missing or unknown run assignment")

    final = {rid: row.copy() for rid, row in cases.items()}
    for decision in reviews["decisions"]:
        rid, case = decision["run_id"], decision["case_id"]
        before, after = decision["original"], decision["revised"]
        if (final.get(rid, {}).get(case) != before or before == after
                or {before, after} - REVIEWABLE):
            raise Invalid("CAR-004", "unknown review target or invalid transition")
        final[rid][case] = after

    def counts(ids, n):
        original = dict.fromkeys(STATUSES, 0)
        reviewed = original.copy()
        errors = 0
        for rid in ids:
            errors += bool(set(cases[rid].values()) & {"error", "timed_out"})
            for case, status in cases[rid].items():
                original[status] += 1
                reviewed[final[rid][case]] += 1
        return dict(planned=n, executed=len(ids), completed=len(ids)-errors, errors=errors,
                    unexecuted=None if n is None else n-len(ids), original=original, reviewed=reviewed)

    total = sum(g["planned"] for g in planned) if planned else None
    summary = counts(cases, total)
    summary["groups"] = [dict(id=k, **counts(g["run_ids"], g["planned"]))
                         for k, g in sorted(groups.items())]
    text = io.StringIO(newline="")
    text.write("run_id,group_id,case_id,original,reviewed\n")
    writer = csv.writer(text, quoting=csv.QUOTE_ALL, lineterminator="\n")
    for rid, row in sorted(cases.items()):
        for case, status in sorted(row.items()):
            fields = [rid, assignments.get(rid, ""), case, status, final[rid][case]]
            writer.writerow(["'" + x if x.lstrip().startswith(("=", "+", "-", "@")) else x
                             for x in fields])
    report = render(document, summary, cases, final, reviews, signed)
    return summary, text.getvalue().encode(), report.encode()


def render(document, summary, cases, final, reviews, signed):
    def text(value):
        return value if isinstance(value, str) and value.strip() else "unknown"

    def row(*values):
        return "<tr>" + "".join(f"<td>{escape(str(v)) if v is not None else 'unknown'}</td>"
                               for v in values) + "</tr>"

    def items(lines, empty):
        if not lines:
            return f"<p>{empty}</p>"
        return "<ul>" + "".join(f"<li>{escape(line)}</li>" for line in lines) + "</ul>"

    attempts = row(*(summary[k] for k in ("planned", "executed", "completed", "errors", "unexecuted")))
    outcomes = "".join(row(k.replace("_", " "), summary["original"][k], summary["reviewed"][k])
                       for k in STATUSES)
    dates = set()
    limits = {text(lim["detail"]) for lim in document["plan"]["limitations"]}
    subjects, groups = [], []
    for entry in document["runs"]:
        dates.add(text(entry["started_at"]).split("T")[0])
        if text(entry["finished_at"]) == "unknown":
            limits.add("Finish time unknown for at least one run.")
        limits.update(text(lim["detail"]) for lim in entry["limitations"])
        key = entry["subject"], entry["mode"]
        if key not in subjects:
            subjects.append(key)
            groups.append([])
        groups[subjects.index(key)].append(entry["run_id"])

    configs, consistency = [], []
    for n, ((subject, mode), ids) in enumerate(zip(subjects, groups), 1):
        cfg = subject["configuration"]
        model = cfg.get("model", {})
        name = text(model.get("name"))
        label = (f"#{n} · {text(subject['agent'].get('id'))} · {text(model.get('provider'))} / "
                 f"{name} · {text(cfg.get('test_suite', {}).get('id'))} · {mode}")
        observations = {}
        errors = 0
        before, after = [], []
        for rid in ids:
            errors += bool(set(cases[rid].values()) & {"error", "timed_out"})
            before.extend(cases[rid].values())
            after.extend(final[rid].values())
            for cid, status in cases[rid].items():
                if status != "not_tested":
                    observations.setdefault(cid, []).append((status, final[rid][cid]))
        configs.append(row(label, len(ids), errors, len(before), before.count("passed"),
                           after.count("passed"), after.count("failed")))
        repeated = [v for v in observations.values() if len(v) > 1]
        if repeated and name != "unknown":
            varied = [sum(len({pair[i] for pair in v}) > 1 for v in repeated) for i in (0, 1)]
            consistency.append(f"#{n} · Repeated cases {len(repeated)} · Varied originally {varied[0]} · "
                               f"Varied after review {varied[1]}")

    changes = []
    for d in reviews["decisions"]:
        source = ", ".join(map(text, d["provenance"])) or "unknown"
        changes.append(f"{text(d['run_id'])} / {text(d['case_id'])} · {d['original']} → {d['revised']} · "
                       f"{text(d['method'])} · {text(d['rationale'])} · Source: {source}")
    values = [escape(text(document["plan"]["scope"])), escape(", ".join(sorted(dates))),
              attempts, outcomes, "".join(configs),
              items(consistency, "Unknown. No comparable repeated observations."),
              items(changes, "No decisions supplied."),
              items(sorted(limits), "No additional limitations supplied."), document["id"],
              "present, unchecked" if signed else "absent"]
    template = Path(__file__).resolve().parents[1] / "schemas/carousel/0.1/report.html"
    head, *parts = template.read_text(encoding="utf-8").split("@@")
    return head + "".join(value + part for value, part in zip(values, parts, strict=True))
