"""Generate portable carousel vectors from the two existing examples."""
import gzip
import io
from pathlib import Path
import shutil
import tarfile
import tempfile

from carousel import derive, index, index_entry
from make_vectors import EXAMPLE, REVIEW, OUT, SIGNATURE, rebuild_manifest, dump, load, digest


def pack(root, target, variant=None):
    with target.open("wb") as f, gzip.GzipFile(filename="", fileobj=f, mode="wb", mtime=0, compresslevel=9) as gz:
        with tarfile.open(fileobj=gz, mode="w") as tar:
            if variant == "unsafe-path":
                tar.addfile(tarfile.TarInfo("bundle/../escape"))
            for file in sorted(root.rglob("*")):
                if file.is_file():
                    info = tarfile.TarInfo("agentcarousel-evidence/" + file.relative_to(root).as_posix())
                    info.size = file.stat().st_size
                    tar.addfile(info, io.BytesIO(file.read_bytes()))
                    if variant == "duplicate-file" and file.name == "carousel.json":
                        tar.addfile(info, io.BytesIO(file.read_bytes()))


def fixture(root):
    (root / "evidence/runs").mkdir(parents=True)
    entries, cases = [], {}
    for n, source in enumerate((REVIEW, EXAMPLE), 1):
        evidence = load(source / "evidence.json")
        rid = evidence["execution"]["run_id"]
        cases[rid] = {case["id"]: case["status"] for case in evidence["cases"]}
        name = f"evidence/runs/agentcarousel-evidence-{n:03}.tar.gz"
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
    document.update(summary=summary, reviews=reviews)
    dump(root / "evidence/carousel.json", document)
    (root / "report.html").write_bytes(report)
    (root / "evidence/results.csv").write_bytes(csv)
    rebuild_manifest(root)


def make():
    target = OUT.parent / "carousel-0.1"
    if target.exists():
        shutil.rmtree(target)
    edits = {
        "valid": ("", None),
        "unsupported": ("CAR-001", lambda d: d["spec"].update(version="9.0.0")),
        "duplicate-run": ("CAR-002", lambda d: d["runs"].append(d["runs"][0])),
        "missing-index": ("CAR-001", None),
        "unsafe-path": ("BND-001", None),
        "inner-tamper": ("CAR-002", None),
        "missing-run": ("CAR-002", None),
        "wrong-plan": ("CAR-003", lambda d: d["plan"]["groups"][0].update(planned=1)),
        "invented-review": ("CAR-004", lambda d: d["reviews"]["decisions"][0].update(case_id="unknown")),
        "wrong-prior": ("CAR-004", lambda d: d["reviews"]["decisions"][0].update(original="failed")),
        "false-summary": ("CAR-005", lambda d: d["summary"]["reviewed"].update(passed=42)),
        "false-report": ("CAR-005", None),
        "false-csv": ("CAR-005", None),
        "extra": ("CAR-002", None),
        "tamper": ("BND-004", None),
        "duplicate-file": ("BND-001", None),
        "nested": ("CAR-002", None),
    }
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "base"
        fixture(base)
        for name, (rule, edit) in edits.items():
            root = Path(tmp) / name
            shutil.copytree(base, root)
            member = next(iter(sorted((root / "evidence/runs").iterdir())))
            index_path = root / "evidence/carousel.json"
            if edit:
                doc = load(index_path)
                edit(doc)
                dump(index_path, doc)
            elif name == "false-report":
                (root / "report.html").write_bytes(b"fabricated")
            elif name == "missing-index":
                index_path.unlink()
            elif name == "inner-tamper":
                altered = Path(tmp) / "altered"
                shutil.copytree(EXAMPLE, altered)
                (altered / "evidence.json").write_bytes(b"{}")
                pack(altered, member)
            elif name == "missing-run":
                member.unlink()
            elif name == "false-csv":
                (root / "evidence/results.csv").write_bytes(b"")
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
