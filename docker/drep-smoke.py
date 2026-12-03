#!/usr/bin/env python3
"""独立离线 smoke：每个 mode 使用唯一私有 scratch，不依赖前一项或 wrapper bind。"""
import argparse
import importlib.util
import json
import csv
import gzip
import hashlib
import importlib.metadata
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile
import traceback

VERSION = "4.0.6"


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def run(args, cwd, expect=0):
    result = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, timeout=180)
    print("$", repr(args), "\n", result.stdout, sep="", flush=True)
    require(result.returncode == expect, f"exit {result.returncode}, expected {expect}: {args}")
    return result.stdout


def fixture(root):
    """Synthetic A/B are closely related, C is unrelated; not production genomes."""
    rng = random.Random(20261002)
    seq = "".join(rng.choice("ACGT") for _ in range(200000))
    seqb = list(seq)
    for i in range(0, len(seq), 1000):
        seqb[i] = "ACGT"[("ACGT".index(seqb[i]) + 1) % 4]
    seqc = "".join(rng.choice("ACGT") for _ in range(200000))
    for name, dna in zip(("a", "b", "c"), (seq, "".join(seqb), seqc)):
        (root / (name + ".fa")).write_text(f">{name}\n{dna}\n")
    return ["a.fa", "b.fa", "c.fa"]


def rows(path):
    with path.open() as handle:
        values = list(csv.DictReader(handle))
    require(bool(values), f"empty table: {path}")
    return values


def clusters(root, output, expected=3):
    out = root / output
    b = rows(out / "data_tables/Bdb.csv")
    require(len(b) == expected, "unexpected retained genome count")
    c = rows(out / "data_tables/Cdb.csv")
    by = {r["genome"]: r for r in c}
    require(by["a.fa"]["secondary_cluster"] == by["b.fa"]["secondary_cluster"], "A/B not clustered")
    if expected == 3:
        require(by["a.fa"]["primary_cluster"] != by["c.fa"]["primary_cluster"], "unrelated C merged")
    n = rows(out / "data_tables/Ndb.csv")
    require(all(0 <= float(r["ani"]) <= 1 for r in n), "ANI not a fraction")
    require(all(0 <= float(r["alignment_coverage"]) <= 1 for r in n), "coverage not a fraction")
    require(any(r["reference"] != r["querry"] and float(r["ani"]) > .98 for r in n), "missing A/B alignment")
    return out


def pdfs(out):
    files = sorted((out / "figures").glob("*.pdf"))
    require(len(files) >= 2, "plotting did not produce multiple PDFs")
    for f in files:
        data = f.read_bytes()
        require(data.startswith(b"%PDF-") and b"%%EOF" in data[-100:], f"invalid PDF: {f}")
    print("PDF_OUTPUTS", [f.name for f in files])


def winners(root, out, names):
    w = rows(out / "data_tables/Wdb.csv")
    require({r["genome"] for r in w} == names, "unexpected representative genomes")
    for r in w:
        name = r["genome"]
        require((out / "dereplicated_genomes" / name).read_bytes() == (root / name).read_bytes(),
                "representative FASTA differs from input")
    quality = rows(out / "data_tables/Widb.csv")
    require(all(r["completeness"] not in ("", "NA", "nan") for r in quality), "missing winner quality")


def main(mode, root):
    if mode == "identity":
        import drep
        require(importlib.metadata.version("drep") == VERSION, "distribution version")
        require((Path(drep.__file__).parent / "VERSION").read_text().strip() == VERSION, "runtime VERSION")
        require(f"dRep v{VERSION}" in run(["dRep", "-h"], root), "banner version")
        require(run(["skani", "--version"], root).strip() == "skani 0.3.2", "skani version")
        run([sys.executable, "-m", "pip", "check"], root)
        run([sys.executable, "/usr/share/drep/upstream-verify.py", "/usr/share/drep/upstream.json"], root)
        import numpy as np
        from scipy.cluster.hierarchy import linkage
        from sklearn.metrics import pairwise_distances
        require(np.allclose(np.dot([1., 2.], [3., 4.]), 11.), "BLAS calculation")
        require(linkage([[0.], [1.], [3.]]).shape == (2, 4), "SciPy linkage")
        require(pairwise_distances([[0.], [1.]]).shape == (2, 2), "sklearn native import")
    elif mode == "interface":
        require("compare" in run(["dRep", "-h"], root), "main help")
        for sub in ["compare", "dereplicate"]:
            text = run(["dRep", sub, "-h"], root)
            require("--primary_algorithm" in text and "skani" in text and "--S_algorithm" in text, "v4 help")
            require("--primary_skani_min_af_both" in text, "4.0.3 coverage option")
        for cmd in ["parse_stb.py", "ScaffoldLevel_dRep.py"]:
            run([cmd, "-h"], root)
    elif mode == "dependencies":
        text = run(["dRep", "check_dependencies"], root)
        for cmd in ["skani", "mash", "nucmer", "delta-filter", "show-coords", "fastANI", "prodigal"]:
            require(shutil.which(cmd) is not None, "missing " + cmd)
        for cmd in ["skani", "mash", "nucmer", "fastANI", "prodigal"]:
            require(re.search(r"(?m)^" + cmd + r"\.+\s+all good", text), "unavailable " + cmd)
    elif mode == "default":
        genomes = fixture(root)
        run(["dRep", "compare", "out", "-g", *genomes, "-p", "1"], root)
        out = clusters(root, "out")
        m = rows(out / "data_tables/Mdb.csv")
        require("alignment_coverage" in m[0] and len(m) < 9, "not v4 sparse primary table")
        pdfs(out)
    elif mode in ("animf", "anin", "fastani"):
        genomes = fixture(root)[:2]
        algorithm = {"animf": "ANImf", "anin": "ANIn", "fastani": "fastANI"}[mode]
        run(["dRep", "compare", "out", "-g", *genomes, "-p", "1",
             "--primary_algorithm", "MASH", "--primary_clusterAlg", "average", "--S_algorithm", algorithm], root)
        out = clusters(root, "out", expected=2)
        pdfs(out)
    elif mode in ("quality-csv", "checkm1-table", "checkm2-table"):
        genomes = fixture(root)
        if mode == "quality-csv":
            (root / "quality").write_text("genome,completeness,contamination\na.fa,99,1\nb.fa,85,3\nc.fa,98,1\n")
        else:
            name = "Bin Id" if mode == "checkm1-table" else "Name"
            (root / "quality").write_text(f"{name}\tCompleteness\tContamination\tStrain heterogeneity\n"
                                          "a\t99\t1\t0\nb\t85\t3\t0\nc\t98\t1\t0\n")
        run(["dRep", "dereplicate", "out", "-g", *genomes, "--genomeInfo", "quality", "-p", "1"], root)
        out = clusters(root, "out")
        winners(root, out, {"a.fa", "c.fa"})
        pdfs(out)
    elif mode == "zero-thresholds":
        import pandas as pd
        from drep.d_filter import filter_bdb
        names = ["clean.fa", "contaminated.fa", "missing.fa", "zero.fa"]
        bdb = pd.DataFrame({"genome": names, "location": [str(root / n) for n in names]})
        gdb = pd.DataFrame({"genome": names, "completeness": [95., 95., float("nan"), 0.],
                            "contamination": [0., 15., 0., 0.]})
        for comp, con, expected in [(75., 0., ["clean.fa"]),
                                    (0., 0., ["clean.fa", "zero.fa"]),
                                    (0., False, ["clean.fa", "contaminated.fa", "zero.fa"]),
                                    (False, False, names), (None, None, names)]:
            actual = filter_bdb(bdb, gdb, completeness=comp, contamination=con)["genome"].tolist()
            require(actual == expected, f"zero/sentinel filter mismatch: {comp}, {con}: {actual}")
        require(filter_bdb(bdb, gdb)["genome"].tolist() == names, "omitted filters changed")
        genomes = fixture(root)
        cases = [("zero-con", "a.fa,95,0\nb.fa,95,15\nc.fa,95,0\n", ["-con", "0"], {"a.fa", "c.fa"}),
                 ("zero-comp", "a.fa,95,0\nb.fa,,0\nc.fa,0,0\n", ["-comp", "0", "-con", "0"], {"a.fa", "c.fa"})]
        for label, table, flags, expected in cases:
            (root / "quality.csv").write_text("genome,completeness,contamination\n" + table)
            run(["dRep", "dereplicate", label, "-g", *genomes, "--genomeInfo", "quality.csv", "-p", "1", *flags], root)
            out = root / label
            require({r["genome"] for r in rows(out / "data_tables/Bdb.csv")} == expected,
                    "zero threshold retained the wrong genomes")
            winners(root, out, expected)
            # Both survivors are singleton clusters; upstream has no MDS panel
            # for this case. PDF rendering is covered by multi-member fixtures.
    elif mode == "bypass":
        genomes = fixture(root)[:2]
        run(["dRep", "dereplicate", "out", "-g", *genomes, "--ignoreGenomeQuality", "-p", "1"], root)
        out = clusters(root, "out", expected=2)
        require(len(rows(out / "data_tables/Wdb.csv")) == 1, "bypass did not select one winner")
        pdfs(out)
    elif mode == "helpers":
        fixture(root)
        with gzip.open(root / "a.fa.gz", "wb") as handle:
            handle.write((root / "a.fa").read_bytes())
        run(["parse_stb.py", "--reverse", "-f", "a.fa.gz", "b.fa", "-o", "bins.stb"], root)
        require((root / "bins.stb").read_text() == "a\ta.fa.gz\nb\tb.fa\n", "stb content")
        # scaffold 缺陷不是本 helper 的成功路径；独立 known-defect mode 明确记录。
    elif mode == "plasmid":
        rng = random.Random(403)
        small = "".join(rng.choice("ACGT") for _ in range(80000))
        extra = "".join(rng.choice("ACGT") for _ in range(720000))
        (root / "small.fa").write_text(">small\n" + small + "\n")
        (root / "large.fa").write_text(">large\n" + small + extra + "\n")
        results = {}
        for label, flags in (("either", []), ("both", ["--primary_skani_min_af_both"])):
            run(["dRep", "compare", label, "-g", "small.fa", "large.fa", "-p", "1",
                 "--primary_skani_min_af", "50", *flags], root)
            table = rows(root / label / "data_tables/Cdb.csv")
            results[label] = len({r["primary_cluster"] for r in table})
        require(results == {"either": 1, "both": 2}, "4.0.3 bidirectional coverage did not separate embedded fragment")
        print("PLASMID_PRIMARY_CLUSTERS", results)
    elif mode == "missing-quality":
        genomes = fixture(root)[:2]
        (root / "quality").write_text("genome,completeness,contamination\na.fa,99,1\n")
        p = subprocess.run(["dRep", "dereplicate", "out", "-g", *genomes,
                            "--genomeInfo", "quality", "-p", "1"], cwd=root,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=180)
        print(p.stdout, flush=True)
        # 上游 _checkm_get_exe 使用无参数 sys.exit()，因此错误可能退出 0。
        # 检查明确诊断及无 winner，而不是替上游伪造非零退出。
        require("Cannot locate the program checkm" in p.stdout, "partial quality did not stop at unbundled CheckM")
        print("UPSTREAM_MISSING_CHECKM_EXIT", p.returncode)
        require(not (root / "out/data_tables/Wdb.csv").exists(), "invalid quality yielded winners")
    elif mode == "filename-safety":
        import drep
        fixture(root)
        unusual = 'bin 2_$(touch drep_marker)`touch drep_marker2`;name.fa'
        shutil.copyfile(root / "b.fa", root / unusual)
        inputs = [root / "a.fa", root / unusual]
        before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
        previous = Path.cwd()
        try:
            os.chdir(root)
            drep.run_cmd([sys.executable, "-c", "import sys; print(sys.argv[1])", unusual,
                          ">", str(root / "literal.txt")])
            require((root / "literal.txt").read_text().strip() == unusual, "argv was not literal")
            for command, options, error in [("echo unsafe", {}, TypeError),
                                            (["echo", "unsafe"], {"shell": True}, ValueError)]:
                try:
                    drep.run_cmd(command, **options)
                except error:
                    pass
                else:
                    raise RuntimeError("upstream shell-command rejection failed")
        finally:
            os.chdir(previous)
        run(["dRep", "compare", "safe-out", "-g", "a.fa", unusual, "-p", "1",
             "--primary_algorithm", "MASH", "--S_algorithm", "ANImf", "--debug"], root)
        out = root / "safe-out"
        c = rows(out / "data_tables/Cdb.csv")
        require({r["genome"] for r in c} == set(before), "literal genome names changed")
        require(len({r["secondary_cluster"] for r in c}) == 1, "literal-name ANI cluster changed")
        n = rows(out / "data_tables/Ndb.csv")
        pairs = [r for r in n if r["reference"] != r["querry"]]
        require(len(pairs) == 2 and all(float(r["ani"]) > .98 for r in pairs), "literal-name ANI failed")
        neutral = list((out / "data/ANImf_files/nucmer_safe_names").glob("*.fasta"))
        require(len(neutral) == 2 and all(not p.is_symlink() for p in neutral), "neutral input links missing")
        require(not list(root.rglob("drep_marker*")), "a filename was interpreted as shell code")
        require(before == {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}, "inputs changed")
        pdfs(out)
    elif mode == "input-diagnostics":
        from drep.d_filter import calc_fasta_length, calc_n50
        genomes = fixture(root)[:2]
        commented = "; metadata is not sequence\n\n" + (root / "a.fa").read_text()
        for name in ("commented.fa", "commented.fa.gz"):
            path = root / name
            path.write_bytes(gzip.compress(commented.encode()) if name.endswith(".gz") else commented.encode())
            require(calc_fasta_length(str(path)) == 200000 and calc_n50(str(path)) == 200000,
                    "leading FASTA comments affected length/N50")
        bad = "unreadable.fa"
        (root / bad).write_text("this line is not FASTA\n" + (root / "a.fa").read_text())
        for label, flags, stage, column in [
                ("primary", [], "primary skani", "primary_cluster"),
                ("secondary", ["--primary_algorithm", "MASH"], "secondary clustering (skani)", "secondary_cluster")]:
            text = run(["dRep", "compare", label, "-g", *genomes, bad, "-p", "1", *flags], root)
            require(f"missing from the {stage} results: {bad}" in text, "missing unreadable-input diagnostic")
            c = rows(root / label / "data_tables/Cdb.csv")
            require({r["genome"] for r in c} == {*genomes, bad}, "unreadable genome silently dropped")
            bad_cluster = next(r[column] for r in c if r["genome"] == bad)
            require(sum(r[column] == bad_cluster for r in c) == 1, "unreadable genome not isolated")
        shutil.copyfile(root / bad, root / "unreadable2.fa")
        # A singleton skips comparison upstream; use two inputs to exercise skani.
        p = subprocess.run(["dRep", "compare", "all-bad", "-g", bad, "unreadable2.fa", "-p", "1"], cwd=root,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=180)
        print(p.stdout, flush=True)
        require(p.returncode != 0 and "wrote no output" in p.stdout, "all-bad input did not fail clearly")
        require(not (root / "all-bad/data_tables/Cdb.csv").exists(), "all-bad input produced clusters")
    elif mode == "known-defect":
        # 加载实际安装的完整官方脚本；不替换任何科学函数或输入解析器。
        spec = importlib.util.spec_from_file_location("original_scaffold", shutil.which("ScaffoldLevel_dRep.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        import pandas as pd
        cases = [("single.fa", ">s\nACGTACGT\n", {"s": 8}, {"s": 0}),
                 ("wrapped.fa", ">s\nACGT\nACGT\n", {"s": 8}, {"s": 4}),
                 ("wrapped.fa.gz", ">s\nACGT\nACGT\n", {"s": 8}, {"s": 4}),
                 ("records.fa", ">s\nACGT\nACGT\n>t\nACGTA\n", {"s": 8, "t": 5}, {"s": 4, "t": 0})]
        defects = []
        for name, text, correct, affected in cases:
            path = root / name
            path.write_bytes(gzip.compress(text.encode()) if name.endswith(".gz") else text.encode())
            actual = module.load_scaffold2length(str(path)).set_index("scaffold")["length"].to_dict()
            require(actual == affected and actual != correct, "known upstream defect changed: re-review required")
            row = dict(fixture=name, expected=correct, observed=actual)
            delta = pd.DataFrame({"r_aln_length": [8], "r_scaff": ["s"], "q_scaff": ["q"], "total_errors": [0]})
            try:
                alignment, _ = module.add_cov_ani(delta, actual)
                row["coverage"] = float(alignment.iloc[0]["coverage"])
                require(row["coverage"] == 2, "unexpected coverage defect")
            except ZeroDivisionError:
                require(actual["s"] == 0, "unexpected zero division")
                row["error"] = "ZeroDivisionError"
            defects.append(row)
        genomes = fixture(root)[:2]
        p = subprocess.run(["ScaffoldLevel_dRep.py", "-f", *genomes, "-o", "scaffolds", "-p", "1"],
                           cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=180)
        print(p.stdout, flush=True)
        require(p.returncode != 0 and "ZeroDivisionError" in p.stdout, "expected unmodified scaffold CLI failure absent")
        print("KNOWN_UPSTREAM_DEFECT_NOT_FUNCTIONAL_PASS", json.dumps(defects), flush=True)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["identity", "interface", "dependencies", "default", "animf",
                                       "anin", "fastani", "quality-csv", "checkm1-table", "checkm2-table", "bypass", "helpers",
                                       "plasmid", "missing-quality", "filename-safety", "input-diagnostics", "zero-thresholds", "known-defect"])
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="drep-smoke-") as directory:
        root = Path(directory)
        os.environ["MPLCONFIGDIR"] = str(root / "matplotlib")
        try:
            main(args.mode, root)
        except Exception:
            traceback.print_exc()
            for path in root.rglob("*.log"):
                print(f"DIAGNOSTIC {path.relative_to(root)}\n{path.read_text(errors='replace')[-12000:]}", file=sys.stderr)
            sys.exit(1)
    print(("EXPECTED_UPSTREAM_FAILURE" if args.mode == "known-defect" else "PASS") + f" drep-smoke {args.mode}", flush=True)
