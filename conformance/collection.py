"""Derived collection documents for the offline reference verifier and vector builder."""
import csv
import hashlib
import io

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
                signature=signature)


def index(entries, plan):
    entries = sorted(entries, key=lambda entry: entry["run_id"])
    payload = "".join(entry["sha256"] + "\n" for entry in entries).encode()
    return dict(spec=dict(name="agentcarousel-spec/collection", version="0.1.0"),
                id="sha256:" + hashlib.sha256(payload).hexdigest(), plan=plan, runs=entries)


def derive(document, cases, reviews):
    planned = document["plan"]["groups"]
    groups = {}
    assignments = {}
    for group in planned:
        key = group["id"]
        if key in groups or group["planned"] < len(group["run_ids"]):
            raise Invalid("COL-003", "duplicate group or too many attempts")
        groups[key] = group
        for rid in group["run_ids"]:
            if rid in assignments:
                raise Invalid("COL-003", "multiple assignments")
            assignments[rid] = key
    if groups and assignments.keys() != cases.keys():
        raise Invalid("COL-003", "missing or unknown run assignment")

    final = {rid: row.copy() for rid, row in cases.items()}
    for decision in reviews["decisions"]:
        rid, case = decision["run_id"], decision["case_id"]
        before, after = decision["original"], decision["revised"]
        if (final.get(rid, {}).get(case) != before or before == after
                or {before, after} - REVIEWABLE):
            raise Invalid("COL-004", "unknown review target or invalid transition")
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
    report = (f"# Evidence collection\n\nRun set: `{document['id']}`\n\n"
              f"Planned: {total if planned else 'unknown'}  \nExecuted: {len(cases)}  \n"
              f"Completed: {summary['completed']}  \nErrors: {summary['errors']}\n\n"
              f"Original passing cases: {summary['original']['passed']}  \n"
              f"Reviewed passing cases: {summary['reviewed']['passed']}\n\n"
              "See collection.json for scope, configurations and limitations, summary.json for all outcomes, results.csv for cases and reviews.json for review history.\n")
    return summary, text.getvalue().encode(), report.encode()
