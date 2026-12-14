"""Generate portable collection vectors from the two existing examples."""
import gzip
import io
from pathlib import Path
import shutil
import tarfile
import tempfile

from collection import derive, index, index_entry
from make_vectors import EXAMPLE, REVIEW, OUT, SIGNATURE, rebuild_manifest, dump, load, digest


def pack(root, target, variant=None):
    with target.open("wb") as f, gzip.GzipFile(filename="", fileobj=f, mode="wb", mtime=0, compresslevel=9) as gz:
        with tarfile.open(fileobj=gz, mode="w") as tar:
            if variant == "unsafe-path":
                tar.addfile(tarfile.TarInfo("bundle/../escape"))
            for file in sorted(root.rglob("*")):
                if file.is_file():
                    info = tarfile.TarInfo("bundle/" + file.relative_to(root).as_posix())
                    info.size = file.stat().st_size
                    tar.addfile(info, io.BytesIO(file.read_bytes()))
                    if variant == "duplicate-file" and file.name == "summary.json":
                        tar.addfile(info, io.BytesIO(file.read_bytes()))


def fixture(root):
    (root / "runs").mkdir(parents=True)
    entries, cases = [], {}
    for source in (EXAMPLE, REVIEW):
        evidence = load(source / "evidence.json")
        rid = evidence["execution"]["run_id"]
        cases[rid] = {case["id"]: case["status"] for case in evidence["cases"]}
        name = f"runs/agentcarousel-evidence-{rid}.tar.gz"
        run = root.parent / rid
        shutil.copytree(source, run)
        if source == EXAMPLE:
            (run / SIGNATURE).unlink()
        pack(run, root / name)
        entries.append(index_entry(evidence, name, digest(root / name),
                                   "absent" if source == EXAMPLE else "present_unverified"))
    plan = dict(scope="Two synthetic demonstrations", limitations=[],
                groups=[dict(id="example", planned=3, run_ids=sorted(cases))])
    document = index(entries, plan)
    reviews = dict(decisions=[dict(run_id="example-review-demo-mock",
                   case_id="review-demo/summary-tone", original="needs_human_review",
                   revised="passed", method="manual", rationale="Synthetic review",
                   provenance=["demo reviewer"])])
    summary, csv, report = derive(document, cases, reviews)
    dump(root / "collection.json", document)
    dump(root / "reviews.json", reviews)
    dump(root / "summary.json", summary)
    (root / "report.md").write_bytes(report)
    (root / "results.csv").write_bytes(csv)
    rebuild_manifest(root)


def make():
    target = OUT.parent / "collection-0.1"
    if target.exists():
        shutil.rmtree(target)
    edits = {
        "valid": ("", None),
        "unsupported": ("COL-001", lambda d: d["collection"]["spec"].update(version="9.0.0")),
        "duplicate-run": ("COL-002", lambda d: d["collection"]["runs"].append(d["collection"]["runs"][0])),
        "missing-index": ("COL-001", None),
        "unsafe-path": ("BND-001", None),
        "inner-tamper": ("COL-002", None),
        "missing-run": ("COL-002", None),
        "wrong-plan": ("COL-003", lambda d: d["collection"]["plan"]["groups"][0].update(planned=1)),
        "invented-review": ("COL-004", lambda d: d["reviews"]["decisions"][0].update(case_id="unknown")),
        "wrong-prior": ("COL-004", lambda d: d["reviews"]["decisions"][0].update(original="failed")),
        "false-summary": ("COL-005", lambda d: d["summary"]["reviewed"].update(passed=42)),
        "false-csv": ("COL-005", None),
        "extra": ("COL-002", None),
        "tamper": ("BND-004", None),
        "duplicate-file": ("BND-001", None),
        "nested": ("COL-002", None),
    }
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "base"
        fixture(base)
        for name, (rule, edit) in edits.items():
            root = Path(tmp) / name
            shutil.copytree(base, root)
            member = next(iter(sorted((root / "runs").iterdir())))
            if edit:
                docs = {p.stem: load(p) for p in root.glob("*.json")}
                edit(docs)
                for key, doc in docs.items():
                    dump(root / (key + ".json"), doc)
            elif name == "missing-index":
                (root / "collection.json").unlink()
            elif name == "inner-tamper":
                altered = Path(tmp) / "altered"
                shutil.copytree(EXAMPLE, altered)
                (altered / "evidence.json").write_bytes(b"{}")
                pack(altered, member)
            elif name == "missing-run":
                member.unlink()
            elif name == "false-csv":
                (root / "results.csv").write_bytes(b"")
            elif name == "extra":
                (root / "undeclared.txt").touch()
            elif name == "nested":
                pack(base, member)
            rebuild_manifest(root)
            if name == "tamper":
                member.write_bytes(b"changed")
            vector = target / name
            vector.mkdir(parents=True)
            pack(root, vector / "bundle.tar.gz", name)
            result = "integrity_only" if not rule else ("failed" if rule.startswith("BND") else "nonconformant")
            dump(vector / "expected.json", dict(result=result, rules=[rule] if rule else []))


if __name__ == "__main__":
    make()
