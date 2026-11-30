"""
validate_figure_data.py — Canonical Data Validator & Path Guard for HARP Figures 1–9
====================================================================================

Enforces the Canonical Source Policy (reports/FIGURE_PRODUCTION_SPECIFICATION.md):
  • Allows reads ONLY from the 13 explicit canonical allowlisted relative paths.
  • Blocks forbidden paths (visualization-recreation Logs/, pre-resolution csv_v4/,
    stale TABLES/, archived_versions/, traversal '..', symlinks, non-allowlisted files).
  • Recomputes and cross-checks every assertion in Section 3 item (10) of
    reports/FIGURE_PRODUCTION_SPECIFICATION.md across Figures 1–9.
  • Outputs deterministic structured results (stdout human table or --json)
    plus SHA-256 digests of all 13 canonical files.

Usage:
    python -B figure_scripts/validate_figure_data.py
    python -B figure_scripts/validate_figure_data.py --json
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import random
import sys
import tempfile
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Iterable

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))
import fig_style_and_io  # noqa: E402


# ---------------------------------------------------------------------------
#  Canonical Allowlist & Forbidden Source Guards (Spec §4, Prompt §C)
# ---------------------------------------------------------------------------

CANONICAL_ALLOWLIST: tuple[str, ...] = (
    "original_logs/route_v3.json",
    "original_logs/route_v3_rows.jsonl",
    "original_logs/route_v3_paired.json",
    "original_logs/s1_selection.json",
    "original_logs/clean_split_manifest.json",
    "generated_outputs/csv_v4_resolved/heldout_item_table.csv",
    "generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv",
    "generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv",
    "generated_outputs/csv_v4_resolved/fig10_bootstrap.csv",
    "generated_outputs/csv_v4_resolved/fig11_failure_counts.csv",
    "generated_outputs/csv_v4_resolved/fig12_ablation.csv",
    "generated_outputs/analysis/violations_offline.json",
    "datasets/bench_v02_items_provenance.jsonl",
)

FORBIDDEN_SUBSTRINGS: tuple[str, ...] = (
    "logs/",                      # covers visualization-recreation Logs/ (case-insensitive)
    "generated_outputs/csv_v4/",  # stale pre-resolution CSVs
    "tables/fig09_latency.csv",
    "tables/fig10_bootstrap.csv",
    "tables/results_verification.csv",
    "archived_versions/",
)


def repo_root() -> Path:
    """Resolve HARP_Project root directory containing original_logs/."""
    here = Path(__file__).resolve().parent
    candidate = here.parent
    if (candidate / "original_logs").is_dir():
        return candidate
    raise FileNotFoundError(f"Cannot locate HARP_Project root from {here}")


def _check_no_symlink_components(path: Path, root: Path) -> None:
    """Reject if any path component between root and path is a symbolic link."""
    cur = root
    rel_parts = path.relative_to(root).parts
    for part in rel_parts:
        cur = cur / part
        if cur.is_symlink():
            raise PermissionError(f"Forbidden symlink component detected: {cur}")


def resolve_canonical_path(rel_path: str, root: Path | None = None) -> Path:
    """Resolve and strictly validate a relative canonical source path.

    Fail-closed rules:
      1. Reject empty paths, absolute paths, drive letters, backslashes escaping,
         or '..' traversal segments.
      2. Reject any path matching FORBIDDEN_SUBSTRINGS.
      3. Reject any path not in CANONICAL_ALLOWLIST.
      4. Reject symlinks and paths resolving outside *root*.
      5. Reject missing or non-regular files.
    """
    if root is None:
        root = repo_root()
    root_resolved = root.resolve()

    if not rel_path or not isinstance(rel_path, str):
        raise ValueError(f"Invalid empty/non-string path: {rel_path!r}")

    # Normalize separators cleanly for inspection without silently resolving '..'
    norm = rel_path.replace("\\", "/").strip()
    if norm.startswith("/") or (len(norm) >= 2 and norm[1] == ":"):
        raise PermissionError(f"Absolute path forbidden: {rel_path!r}")

    parts = norm.split("/")
    if any(p in ("..", ".", "") for p in parts):
        raise PermissionError(f"Traversal or malformed path segments forbidden: {rel_path!r}")

    norm_lower = norm.lower()
    # Explicitly block forbidden sources (exact prefix / substring match)
    if norm_lower.startswith("logs/") or "/logs/" in norm_lower:
        raise PermissionError(f"Forbidden non-canonical Logs/ path blocked: {rel_path!r}")
    for bad in FORBIDDEN_SUBSTRINGS[1:]:
        if bad in norm_lower:
            raise PermissionError(f"Forbidden stale/archived path blocked ({bad}): {rel_path!r}")

    if norm not in CANONICAL_ALLOWLIST:
        raise PermissionError(f"Path not in canonical allowlist: {rel_path!r}")

    candidate = root_resolved / norm
    resolved = candidate.resolve()
    try:
        resolved.relative_to(root_resolved)
    except ValueError as exc:
        raise PermissionError(f"Path escaped repository root: {rel_path!r}") from exc

    if not candidate.exists():
        raise FileNotFoundError(f"Canonical source missing: {candidate}")

    _check_no_symlink_components(candidate, root_resolved)
    if candidate.is_symlink() or not resolved.is_file():
        raise PermissionError(f"Canonical path must be a regular non-symlink file: {candidate}")

    return resolved


def load_canonical_json(rel_path: str, root: Path | None = None) -> Any:
    p = resolve_canonical_path(rel_path, root=root)
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_canonical_jsonl(rel_path: str, root: Path | None = None) -> list[dict[str, Any]]:
    p = resolve_canonical_path(rel_path, root=root)
    rows: list[dict[str, Any]] = []
    with p.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_canonical_csv(rel_path: str, root: Path | None = None) -> list[dict[str, str]]:
    p = resolve_canonical_path(rel_path, root=root)
    with p.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def compute_canonical_hashes(root: Path | None = None) -> dict[str, dict[str, Any]]:
    """Compute SHA-256 and byte sizes for all 13 canonical allowlist files."""
    if root is None:
        root = repo_root()
    out: dict[str, dict[str, Any]] = {}
    for rel in CANONICAL_ALLOWLIST:
        p = resolve_canonical_path(rel, root=root)
        out[rel] = {
            "sha256": sha256_file(p),
            "bytes": p.stat().st_size,
        }
    return out


# ---------------------------------------------------------------------------
#  Assertion Model & Helpers
# ---------------------------------------------------------------------------

@dataclass
class AssertionResult:
    id: str
    figure: str
    description: str
    status: str          # "PASS" | "FAIL" | "NOT VERIFIABLE"
    expected: str
    observed: str
    tolerance: str
    source_path: str


def _approx(a: float, b: float, tol: float) -> bool:
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= tol


def _add_float_check(
    results: list[AssertionResult],
    aid: str,
    figure: str,
    desc: str,
    expected: float,
    observed: float,
    tol: float,
    source_path: str,
) -> None:
    ok = _approx(observed, expected, tol)
    results.append(AssertionResult(
        id=aid,
        figure=figure,
        description=desc,
        status="PASS" if ok else "FAIL",
        expected=f"{expected:.6g}",
        observed=f"{observed:.6g}",
        tolerance=f"{tol:.1e}",
        source_path=source_path,
    ))


def _add_exact_check(
    results: list[AssertionResult],
    aid: str,
    figure: str,
    desc: str,
    expected: Any,
    observed: Any,
    source_path: str,
) -> None:
    ok = (expected == observed)
    results.append(AssertionResult(
        id=aid,
        figure=figure,
        description=desc,
        status="PASS" if ok else "FAIL",
        expected=repr(expected),
        observed=repr(observed),
        tolerance="exact",
        source_path=source_path,
    ))


def _exact_mcnemar_p(b: int, c: int) -> float:
    """Two-sided exact McNemar binomial test p-value for discordant counts (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) * (0.5 ** n)
    return min(1.0, 2.0 * tail)


def _route_boot(correct_seq: Iterable[int], n_boot: int = 2000, seed: int = 0) -> list[float]:
    rng = random.Random(seed)
    vals = [1 if c else 0 for c in correct_seq]
    n = len(vals)
    stats = [sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot)]
    stats.sort()
    return stats


def _paired_boot_route(diffs: Iterable[int], n_boot: int = 5000, seed: int = 0) -> tuple[float, float, float]:
    d = list(diffs)
    n = len(d)
    rng = random.Random(seed)
    stats = [100.0 * sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot)]
    stats.sort()
    mean = 100.0 * sum(d) / n
    return mean, stats[int(0.025 * n_boot)], stats[int(0.975 * n_boot)]


# ---------------------------------------------------------------------------
#  Validation Suite (Path Guards + Figures 1–9)
# ---------------------------------------------------------------------------

def run_all_validations(root: Path | None = None) -> tuple[list[AssertionResult], dict[str, dict[str, Any]]]:
    """Execute all canonical source guards and Figure 1–9 numerical assertions."""
    if root is None:
        root = repo_root()

    results: list[AssertionResult] = []

    # ---- Step 0: Canonical Allowlist Existence + Baseline Hashes ----
    hashes = compute_canonical_hashes(root)
    _add_exact_check(
        results, "GUARD-01", "Guard",
        "All 13 canonical allowlisted files exist as non-symlink regular files",
        13, len(hashes), ", ".join(CANONICAL_ALLOWLIST[:3]) + " (+10 more)",
    )

    # ---- Step 0b: Negative Path Guard Tests ----
    forbidden_probes = [
        ("GUARD-02", "Blocks visualization-recreation Logs/route_v3.json", "Logs/route_v3.json"),
        ("GUARD-03", "Blocks stale pre-resolution csv_v4/fig10_bootstrap.csv", "generated_outputs/csv_v4/fig10_bootstrap.csv"),
        ("GUARD-04", "Blocks stale manuscript TABLES/fig10_bootstrap.csv", "reports/final_manuscript/TABLES/fig10_bootstrap.csv"),
        ("GUARD-05", "Blocks archived_versions/ read attempt", "archived_versions/old/route_v3.json"),
        ("GUARD-06", "Blocks parent directory traversal '../original_logs/route_v3.json'", "../original_logs/route_v3.json"),
        ("GUARD-07", "Blocks non-allowlisted arbitrary file", "figure_scripts/make_figures.py"),
    ]
    for aid, desc, probe in forbidden_probes:
        blocked = False
        err_msg = "ALLOWED (unexpected)"
        try:
            resolve_canonical_path(probe, root=root)
        except (PermissionError, ValueError, FileNotFoundError) as exc:
            blocked = True
            err_msg = f"Blocked ({type(exc).__name__})"
        _add_exact_check(results, aid, "Guard", desc, True, blocked, probe)
        results[-1].observed = err_msg

    # GUARD-08: POSIX absolute paths
    posix_abs_probes = ["/etc/passwd", "/original_logs/route_v3.json"]
    posix_outcomes = []
    for p_probe in posix_abs_probes:
        try:
            resolve_canonical_path(p_probe, root=root)
            posix_outcomes.append((p_probe, "ALLOWED"))
        except PermissionError as exc:
            posix_outcomes.append((p_probe, f"Blocked ({type(exc).__name__})"))
    _add_exact_check(
        results, "GUARD-08", "Guard",
        "Blocks POSIX absolute paths (both non-repo and allowlist-shaped)",
        [("/etc/passwd", "Blocked (PermissionError)"), ("/original_logs/route_v3.json", "Blocked (PermissionError)")],
        posix_outcomes,
        ", ".join(posix_abs_probes),
    )

    # GUARD-09: Windows absolute paths (including real allowlisted file passed as absolute Windows path)
    win_real_canon = str((root.resolve() / "original_logs" / "route_v3.json"))
    win_abs_probes = [r"C:\Windows\System32\drivers\etc\hosts", win_real_canon]
    win_outcomes = []
    for w_probe in win_abs_probes:
        try:
            resolve_canonical_path(w_probe, root=root)
            win_outcomes.append((w_probe, "ALLOWED"))
        except PermissionError as exc:
            win_outcomes.append((w_probe, f"Blocked ({type(exc).__name__})"))
    _add_exact_check(
        results, "GUARD-09", "Guard",
        "Blocks Windows absolute paths (system path and real canonical absolute path)",
        [(win_abs_probes[0], "Blocked (PermissionError)"), (win_real_canon, "Blocked (PermissionError)")],
        win_outcomes,
        "C:\\Windows\\..., <repo>\\original_logs\\route_v3.json",
    )

    # GUARD-10: Mid-path parent traversal (both forward and backslash separators)
    mid_trav_probes = [
        "original_logs/../Logs/route_v3.json",
        "original_logs/../original_logs/route_v3.json",
        r"original_logs\..\original_logs\route_v3.json",
    ]
    mid_outcomes = []
    for m_probe in mid_trav_probes:
        try:
            resolve_canonical_path(m_probe, root=root)
            mid_outcomes.append((m_probe, "ALLOWED"))
        except PermissionError as exc:
            mid_outcomes.append((m_probe, f"Blocked ({type(exc).__name__})"))
    _add_exact_check(
        results, "GUARD-10", "Guard",
        "Blocks mid-path parent traversal ('..') with POSIX and Windows separators",
        [(p, "Blocked (PermissionError)") for p in mid_trav_probes],
        mid_outcomes,
        ", ".join(mid_trav_probes),
    )

    # GUARD-11: Symlinks inside temporary isolated repository fixture (file link + directory link)
    with tempfile.TemporaryDirectory(prefix="harp_guard_inrepo_") as tmp_dir:
        tmp_repo = Path(tmp_dir) / "repo"
        (tmp_repo / "original_logs").mkdir(parents=True)
        (tmp_repo / "generated_outputs" / "csv_v4_resolved").mkdir(parents=True)
        inrepo_target = tmp_repo / "original_logs" / "_dummy_target.json"
        inrepo_target.write_text("{}", encoding="utf-8")
        inrepo_link = tmp_repo / "original_logs" / "route_v3.json"

        dir_target = tmp_repo / "_real_analysis"
        dir_target.mkdir()
        (dir_target / "violations_offline.json").write_text("{}", encoding="utf-8")
        dir_link = tmp_repo / "generated_outputs" / "analysis"

        try:
            os.symlink(inrepo_target, inrepo_link)
            os.symlink(dir_target, dir_link, target_is_directory=True)
        except (OSError, NotImplementedError) as exc:
            results.append(AssertionResult(
                id="GUARD-11",
                figure="Guard",
                description="Blocks symlinks inside the repository (leaf file symlink and parent-dir symlink)",
                status="NOT VERIFIABLE",
                expected="PermissionError on leaf file symlink and directory component symlink",
                observed=f"Symlink creation blocked by host OS ({type(exc).__name__}: {exc})",
                tolerance="N/A",
                source_path="temp fixture (unprivileged OS symlink blocked)",
            ))
        else:
            symlink_outcomes = []
            for label, probe in [
                ("leaf_symlink", "original_logs/route_v3.json"),
                ("dir_symlink", "generated_outputs/analysis/violations_offline.json"),
            ]:
                try:
                    resolve_canonical_path(probe, root=tmp_repo)
                    symlink_outcomes.append((label, "ALLOWED"))
                except PermissionError as exc:
                    symlink_outcomes.append((label, f"Blocked ({type(exc).__name__})"))
            _add_exact_check(
                results, "GUARD-11", "Guard",
                "Blocks symlinks inside the repository (leaf file symlink and parent-dir symlink)",
                [("leaf_symlink", "Blocked (PermissionError)"), ("dir_symlink", "Blocked (PermissionError)")],
                symlink_outcomes,
                "temp fixture (in-repo symlinks)",
            )

    # GUARD-12: Symlink escaping repository boundary in isolated temporary fixtures
    with tempfile.TemporaryDirectory(prefix="harp_guard_escape_") as tmp_dir:
        base_tmp = Path(tmp_dir)
        tmp_repo = base_tmp / "repo"
        outside_dir = base_tmp / "outside"
        (tmp_repo / "original_logs").mkdir(parents=True)
        outside_dir.mkdir(parents=True)
        outside_secret = outside_dir / "external_route_v3.json"
        outside_secret.write_text("{}", encoding="utf-8")
        escape_link = tmp_repo / "original_logs" / "route_v3.json"
        try:
            os.symlink(outside_secret, escape_link)
        except (OSError, NotImplementedError) as exc:
            results.append(AssertionResult(
                id="GUARD-12",
                figure="Guard",
                description="Blocks symlink escaping the repository root",
                status="NOT VERIFIABLE",
                expected="PermissionError (Path escaped repository root)",
                observed=f"Symlink creation blocked by host OS ({type(exc).__name__}: {exc})",
                tolerance="N/A",
                source_path="temp fixture (unprivileged OS symlink blocked)",
            ))
        else:
            try:
                resolve_canonical_path("original_logs/route_v3.json", root=tmp_repo)
                esc_obs = "ALLOWED"
            except PermissionError as exc:
                esc_obs = f"Blocked ({type(exc).__name__})"
            _add_exact_check(
                results, "GUARD-12", "Guard",
                "Blocks symlink escaping the repository root",
                "Blocked (PermissionError)",
                esc_obs,
                "temp fixture (escaping symlink)",
            )

    # ---- Load Canonical Datasets Once (exclusively through allowlist loader) ----
    route_v3 = load_canonical_json("original_logs/route_v3.json", root)
    route_rows = load_canonical_jsonl("original_logs/route_v3_rows.jsonl", root)
    route_paired = load_canonical_json("original_logs/route_v3_paired.json", root)
    s1_sel = load_canonical_json("original_logs/s1_selection.json", root)
    manifest = load_canonical_json("original_logs/clean_split_manifest.json", root)
    held_table = load_canonical_csv("generated_outputs/csv_v4_resolved/heldout_item_table.csv", root)
    fig02_src_csv = load_canonical_csv("generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv", root)
    fig03_cost_csv = load_canonical_csv("generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv", root)
    fig10_boot_csv = load_canonical_csv("generated_outputs/csv_v4_resolved/fig10_bootstrap.csv", root)
    fig11_fail_csv = load_canonical_csv("generated_outputs/csv_v4_resolved/fig11_failure_counts.csv", root)
    fig12_abl_csv = load_canonical_csv("generated_outputs/csv_v4_resolved/fig12_ablation.csv", root)
    viol_offline = load_canonical_json("generated_outputs/analysis/violations_offline.json", root)
    prov_all = load_canonical_jsonl("datasets/bench_v02_items_provenance.jsonl", root)

    # ---- Step 0c: Style Module Canonical Key Compatibility (STYLE-01..02) ----
    canon_policy_keys = sorted(k for k in route_v3 if not k.startswith("_"))
    mapped_keys = sorted(fig_style_and_io.POLICY_NAME_MAP.keys())
    all_keys_in_json = all(k in route_v3 for k in mapped_keys)
    _add_exact_check(
        results, "STYLE-01", "Style",
        "Every POLICY_NAME_MAP key resolves in canonical route_v3.json (incl. R5, H1, H3) with exact 1-to-1 coverage",
        (True, canon_policy_keys),
        (all_keys_in_json, mapped_keys),
        "figure_scripts/fig_style_and_io.py + original_logs/route_v3.json",
    )
    mapped_short_codes = sorted(fig_style_and_io.POLICY_NAME_MAP.values())
    all_shorts_in_specs = all(s in fig_style_and_io.POLICY_SPECS for s in mapped_short_codes)
    _add_exact_check(
        results, "STYLE-02", "Style",
        "Every short policy code mapped by POLICY_NAME_MAP exists in POLICY_SPECS",
        (True, sorted(fig_style_and_io.POLICY_SPECS.keys())),
        (all_shorts_in_specs, mapped_short_codes),
        "figure_scripts/fig_style_and_io.py",
    )

    prov_by_id = {r["id"]: r for r in prov_all}
    held_by_id = {r["id"]: r for r in held_table}

    # Index route_v3_rows.jsonl preserving file order per policy
    pol_rows_ordered: dict[str, list[dict[str, Any]]] = defaultdict(list)
    pol_by_id: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for row in route_rows:
        pol_rows_ordered[row["policy"]].append(row)
        pol_by_id[row["policy"]][row["id"]] = row

    # =======================================================================
    #  FIGURE 1 — HARP Routing Architecture (Eq. 7 & Threshold Verification)
    # =======================================================================
    # Verify Eq. 7 coefficients (0.18, 0.20, 0.15, 0.10) reproduce stored `d` for all 243 held-out items
    eq7_mismatches = 0
    for r in held_table:
        p = prov_by_id[r["id"]]
        base = (
            0.18 * int(r["hops"])
            + 0.20 * (1 if r["ambiguity"] == "high" else 0)
            + 0.15 * (1 if r["knowledge"] == "external" else 0)
            + 0.10 * (1 if len(p["prompt"].split()) > 200 else 0)
        )
        d_calc = round(min(1.0, base), 3)
        if abs(d_calc - float(r["d"])) > 1e-6:
            eq7_mismatches += 1
    _add_exact_check(
        results, "F1-01", "Fig 1",
        "Eq. 7 formula (0.18*hops + 0.20*ambig + 0.15*ext + 0.10*(tokens>200)) matches stored `d` across all 243 items",
        0, eq7_mismatches,
        "csv_v4_resolved/heldout_item_table.csv + datasets/bench_v02_items_provenance.jsonl",
    )

    # Verify legacy thresholds tau_d = 0.45, tau_c = 0.65 exactly match H1 routing in route_v3_rows.jsonl
    h1_key = "H1 legacy HARP (d<=0.45 & conf>=0.65)"
    h1_thresh_mismatches = 0
    for r in held_table:
        expected_s1 = (float(r["d"]) <= 0.45) and (float(r["s1_conf"]) >= 0.65)
        actual_s1 = (pol_by_id[h1_key][r["id"]]["route"] == "S1")
        if expected_s1 != actual_s1:
            h1_thresh_mismatches += 1
    _add_exact_check(
        results, "F1-02", "Fig 1",
        "Thresholds tau_d=0.45 and tau_c=0.65 exactly reproduce H1 routes across all 243 items",
        0, h1_thresh_mismatches,
        "original_logs/route_v3_rows.jsonl + csv_v4_resolved/heldout_item_table.csv",
    )

    results.append(AssertionResult(
        id="F1-03",
        figure="Fig 1",
        description="Runtime execution of HYBRID branch (A=0, D=1, p_hat_1 >= tau_c and < tau_c) in original logs",
        status="NOT VERIFIABLE",
        expected="Empirical HYBRID execution trace (conceptual rule only in MS Sec. 4.3)",
        observed="0 HYBRID routes in route_v3_rows.jsonl (all 243 held-out items evaluated on label_only admissible view)",
        tolerance="N/A",
        source_path="original_logs/route_v3_rows.jsonl",
    ))

    # =======================================================================
    #  FIGURE 2 — System-1 Reliability and Calibration Diagram
    # =======================================================================
    _add_exact_check(
        results, "F2-01", "Fig 2",
        "Selected sentiment S1 model in canonical run is NB-count (NOT LR-tfidf-C3)",
        "NB-count", route_v3["_s1_selection"]["sentiment"],
        "original_logs/route_v3.json",
    )
    _add_exact_check(
        results, "F2-02", "Fig 2",
        "heldout_item_table.csv row count N == 243",
        243, len(held_table),
        "generated_outputs/csv_v4_resolved/heldout_item_table.csv",
    )

    confs = [float(r["s1_conf"]) for r in held_table]
    corrs = [int(r["s1_correct"]) for r in held_table]
    confs_valid = all(math.isfinite(c) and 0.0 <= c <= 1.0 for c in confs)
    corrs_binary = all(y in (0, 1) for y in corrs)
    _add_exact_check(
        results, "F2-03", "Fig 2",
        "All 243 s1_conf values finite in [0.0, 1.0] and s1_correct strictly in {0, 1}",
        (True, True), (confs_valid, corrs_binary),
        "generated_outputs/csv_v4_resolved/heldout_item_table.csv",
    )
    _add_exact_check(
        results, "F2-04", "Fig 2",
        "Exact sum(s1_correct) == 110 on 243 held-out items",
        110, sum(corrs),
        "generated_outputs/csv_v4_resolved/heldout_item_table.csv",
    )

    # Row-by-row match with route_v3_rows.jsonl R1 always-S1
    r1_key = "R1 always-S1"
    r1_mismatches = sum(
        1 for r in held_table
        if int(r["s1_correct"]) != (1 if pol_by_id[r1_key][r["id"]]["correct"] else 0)
    )
    _add_exact_check(
        results, "F2-05", "Fig 2",
        "All 243 (id, s1_correct) match original_logs/route_v3_rows.jsonl (R1 always-S1)",
        0, r1_mismatches,
        "heldout_item_table.csv + original_logs/route_v3_rows.jsonl",
    )

    # Recompute 10-bin ECE and Brier
    brier_recomp = sum((c - y) ** 2 for c, y in zip(confs, corrs)) / len(confs)
    ece_recomp = 0.0
    bins_recomp: list[tuple[int, float, float, int]] = []
    empty_bins: list[int] = []
    for b in range(10):
        lo, hi = b * 0.1, (b + 1) * 0.1
        if b < 9:
            idx = [i for i, c in enumerate(confs) if lo <= c < hi]
        else:
            idx = [i for i, c in enumerate(confs) if lo <= c <= hi]
        if idx:
            mc = sum(confs[i] for i in idx) / len(idx)
            ma = sum(corrs[i] for i in idx) / len(idx)
            ece_recomp += (len(idx) / len(confs)) * abs(ma - mc)
            bins_recomp.append((b, mc, ma, len(idx)))
        else:
            empty_bins.append(b)

    _add_float_check(
        results, "F2-06", "Fig 2",
        "Recomputed 10-bin ECE == 0.0484 (and matches route_v3.json _calibration.ece_10bin)",
        0.0484, ece_recomp, 1e-4,
        "heldout_item_table.csv vs original_logs/route_v3.json",
    )
    _add_float_check(
        results, "F2-07", "Fig 2",
        "Canonical route_v3.json _calibration.ece_10bin == 0.0484",
        0.0484, float(route_v3["_calibration"]["ece_10bin"]), 1e-4,
        "original_logs/route_v3.json",
    )
    _add_float_check(
        results, "F2-08", "Fig 2",
        "Recomputed Brier score == 0.1907 (and matches route_v3.json _calibration.brier)",
        0.1907, brier_recomp, 1e-4,
        "heldout_item_table.csv vs original_logs/route_v3.json",
    )
    _add_float_check(
        results, "F2-09", "Fig 2",
        "Canonical route_v3.json _calibration.brier == 0.1907",
        0.1907, float(route_v3["_calibration"]["brier"]), 1e-4,
        "original_logs/route_v3.json",
    )
    _add_exact_check(
        results, "F2-10", "Fig 2",
        "Only bin 2 ([0.2, 0.3)) is empty (n=0)",
        [2], empty_bins,
        "generated_outputs/csv_v4_resolved/heldout_item_table.csv",
    )

    spec_bins = [
        [0.020, 0.000, 35],
        [0.144, 0.200, 5],
        [0.356, 0.409, 44],
        [0.434, 0.286, 28],
        [0.553, 0.532, 77],
        [0.669, 0.703, 37],
        [0.759, 1.000, 3],
        [0.865, 1.000, 1],
        [0.973, 0.923, 13],
    ]
    recomp_bins_3dp = [[round(mc, 3), round(ma, 3), n] for _, mc, ma, n in bins_recomp]
    _add_exact_check(
        results, "F2-11", "Fig 2",
        "All 9 non-empty bin (mean_conf, emp_acc, n) triples match spec & route_v3.json",
        (spec_bins, route_v3["_calibration"]["bins_conf_acc_n"]),
        (recomp_bins_3dp, recomp_bins_3dp),
        "heldout_item_table.csv + original_logs/route_v3.json",
    )

    # =======================================================================
    #  FIGURE 3 — Routed Accuracy versus S2 Share
    # =======================================================================
    _add_exact_check(
        results, "F3-01", "Fig 3",
        "route_v3_rows.jsonl contains 1,701 rows (7 policies x 243 items)",
        1701, len(route_rows),
        "original_logs/route_v3_rows.jsonl",
    )

    spec_f3 = {
        "R0 always-S2": (1.0000, 0.8436, 0.7984, 0.8889),
        "R1 always-S1": (0.0000, 0.4527, 0.3909, 0.5144),
        "R5 global conf threshold (nested)": (0.9300, 0.8601, 0.8148, 0.9012),
        "H1 legacy HARP (d<=0.45 & conf>=0.65)": (0.8066, 0.8395, 0.7901, 0.8889),
        "H3 HARP-v3 per-family conf (nested)": (0.8807, 0.8477, 0.8025, 0.8930),
        "H3d HARP-v3 + difficulty gate (nested)": (0.8848, 0.8519, 0.8066, 0.8971),
        "ORC oracle (not a policy)": (0.5473, 0.9424, 0.9136, 0.9712),
    }
    for idx, (pkey, (exp_s2, exp_acc, exp_lo, exp_hi)) in enumerate(spec_f3.items(), start=2):
        rec = route_v3[pkey]
        short = pkey.split()[0]
        _add_float_check(
            results, f"F3-{idx:02d}a", "Fig 3",
            f"{short}: s2_share matches spec & JSON",
            exp_s2, float(rec["s2_share"]), 1e-4, "original_logs/route_v3.json",
        )
        _add_float_check(
            results, f"F3-{idx:02d}b", "Fig 3",
            f"{short}: accuracy matches spec & JSON",
            exp_acc, float(rec["accuracy"]), 1e-4, "original_logs/route_v3.json",
        )
        ci_lo, ci_hi = float(rec["accuracy_ci95"][0]), float(rec["accuracy_ci95"][1])
        nonneg_err = (exp_acc - ci_lo >= -1e-9) and (ci_hi - exp_acc >= -1e-9)
        _add_exact_check(
            results, f"F3-{idx:02d}c", "Fig 3",
            f"{short}: 95% CI matches spec [{exp_lo:.4f}, {exp_hi:.4f}] & non-negative errors",
            (round(exp_lo, 4), round(exp_hi, 4), True),
            (round(ci_lo, 4), round(ci_hi, 4), nonneg_err),
            "original_logs/route_v3.json",
        )
        # Verify against direct recomputation from route_v3_rows.jsonl
        rows_p = pol_rows_ordered[pkey]
        re_acc = sum(1 for x in rows_p if x["correct"]) / len(rows_p)
        re_s2 = sum(1 for x in rows_p if x["s2"]) / len(rows_p)
        b_stats = _route_boot((1 if x["correct"] else 0 for x in rows_p), n_boot=2000, seed=0)
        re_lo, re_hi = b_stats[int(0.025 * 2000)], b_stats[int(0.975 * 2000)]
        _add_exact_check(
            results, f"F3-{idx:02d}d", "Fig 3",
            f"{short}: route_v3_rows.jsonl recomputation matches acc/s2/boot CI (tol 1e-4)",
            (round(exp_s2, 4), round(exp_acc, 4), round(exp_lo, 4), round(exp_hi, 4)),
            (round(re_s2, 4), round(re_acc, 4), round(re_lo, 4), round(re_hi, 4)),
            "original_logs/route_v3_rows.jsonl",
        )

    # Paired stats vs R0
    spec_paired = {
        "R1 always-S1": (-39.09, -47.33, -30.86, 24, 119, 0.000),
        "R5 global conf threshold (nested)": (1.65, -0.41, 3.70, 5, 1, 0.219),
        "H3 HARP-v3 per-family conf (nested)": (0.41, -2.47, 3.29, 7, 6, 1.000),
        "H3d HARP-v3 + difficulty gate (nested)": (0.82, -2.06, 3.70, 7, 5, 0.774),
        "H1 legacy HARP (d<=0.45 & conf>=0.65)": (-0.41, -4.12, 3.29, 9, 10, 1.000),
    }
    r0_key = "R0 always-S2"
    sorted_ids = sorted(pol_by_id[r0_key].keys())
    for idx, (pkey, (ediff, elo, ehi, eb, ec, ep)) in enumerate(spec_paired.items(), start=10):
        short = pkey.split()[0]
        got_json = route_paired[pkey]
        _add_exact_check(
            results, f"F3-{idx:02d}a", "Fig 3",
            f"Paired {short} vs R0 matches route_v3_paired.json",
            [ediff, elo, ehi, eb, ec], got_json,
            "original_logs/route_v3_paired.json",
        )
        # Direct recomputation from rows in sorted-id order
        diffs = [
            (1 if pol_by_id[pkey][i]["correct"] else 0) - (1 if pol_by_id[r0_key][i]["correct"] else 0)
            for i in sorted_ids
        ]
        b_cnt = sum(1 for d in diffs if d == 1)
        c_cnt = sum(1 for d in diffs if d == -1)
        rmean, rlo, rhi = _paired_boot_route(diffs, n_boot=5000, seed=0)
        rp = _exact_mcnemar_p(b_cnt, c_cnt)
        _add_exact_check(
            results, f"F3-{idx:02d}b", "Fig 3",
            f"Paired {short} vs R0 recomputed from rows + exact McNemar p",
            (ediff, elo, ehi, eb, ec, round(ep, 3)),
            (round(rmean, 2), round(rlo, 2), round(rhi, 2), b_cnt, c_cnt, round(rp, 3)),
            "original_logs/route_v3_rows.jsonl",
        )

    # =======================================================================
    #  FIGURE 4 — Per-Family Policy Accuracy
    # =======================================================================
    expected_fam_counts = {"intent": 31, "sentiment": 32, "nli": 41, "multihop": 63, "factoid": 40, "math": 36}
    _add_exact_check(
        results, "F4-01", "Fig 4",
        "Held-out family counts match {31,32,41,63,40,36} (sum=243) in s1_selection & manifest",
        (expected_fam_counts, expected_fam_counts, 243),
        (
            s1_sel["_audit"]["held_family_counts"],
            manifest["held_family_counts"],
            sum(expected_fam_counts.values()),
        ),
        "original_logs/s1_selection.json + original_logs/clean_split_manifest.json",
    )

    spec_f4 = {
        "intent": {"R1": 0.6774, "H1": 0.8710, "H3": 0.9032, "H3d": 0.9032, "R5": 0.9032, "R0": 0.7742, "ORC": 1.0000},
        "sentiment": {"R1": 0.6875, "H1": 0.6875, "H3": 0.8125, "H3d": 0.8125, "R5": 0.8125, "R0": 0.8125, "ORC": 0.9688},
        "nli": {"R1": 0.4634, "H1": 0.8780, "H3": 0.8293, "H3d": 0.8293, "R5": 0.8780, "R0": 0.8780, "ORC": 0.9268},
        "multihop": {"R1": 0.5079, "H1": 0.8889, "H3": 0.8730, "H3d": 0.8889, "R5": 0.8889, "R0": 0.8889, "ORC": 0.9524},
        "factoid": {"R1": 0.0250, "H1": 0.8750, "H3": 0.8750, "H3d": 0.8750, "R5": 0.8750, "R0": 0.8750, "ORC": 0.8750},
        "math": {"R1": 0.4167, "H1": 0.7778, "H3": 0.7778, "H3d": 0.7778, "R5": 0.7778, "R0": 0.7778, "ORC": 0.9444},
    }
    short_to_full = {k.split()[0]: k for k in spec_f3}
    f4_row_mismatches = 0
    f4_json_mismatches = 0
    for fam, pdict in spec_f4.items():
        for short, exp_val in pdict.items():
            full = short_to_full[short]
            fam_rows = [x for x in pol_rows_ordered[full] if x["family"] == fam]
            re_acc = sum(1 for x in fam_rows if x["correct"]) / len(fam_rows)
            if not _approx(re_acc, exp_val, 1e-4):
                f4_row_mismatches += 1
            json_val = float(route_v3[full]["per_family_accuracy"][fam])
            if not _approx(json_val, round(exp_val, 3), 5e-4):
                f4_json_mismatches += 1
    _add_exact_check(
        results, "F4-02", "Fig 4",
        "All 42 (7 policies x 6 families) accuracies recomputed from route_v3_rows.jsonl match spec (tol 1e-4)",
        0, f4_row_mismatches,
        "original_logs/route_v3_rows.jsonl",
    )
    _add_exact_check(
        results, "F4-03", "Fig 4",
        "All 42 per-family entries in route_v3.json match spec 3-d.p. values",
        0, f4_json_mismatches,
        "original_logs/route_v3.json",
    )

    # =======================================================================
    #  FIGURE 5 — Held-Out Accuracy by Source Dataset & Provenance
    # =======================================================================
    _add_exact_check(
        results, "F5-01", "Fig 5",
        "fig02_accuracy_by_source.csv contains 24 rows (3 systems x 8 datasets)",
        24, len(fig02_src_csv),
        "generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv",
    )

    spec_f5_counts = {
        # source: (n, cat, s1_k, s2_k, h3d_k)
        "banking77": (19, "A", 16, 12, 17),
        "clinc150": (12, "A", 5, 12, 11),
        "sst2": (32, "A", 22, 26, 26),
        "snli": (41, "A", 19, 36, 34),
        "boolq": (25, "A", 13, 25, 25),
        "strategyqa": (38, "A", 19, 31, 31),
        "triviaqa": (40, "D", 1, 35, 35),
        "gsm8k": (36, "D", 15, 28, 28),
    }
    csv_src_map = {(r["system"], r["source"]): r for r in fig02_src_csv}
    h3d_key = "H3d HARP-v3 + difficulty gate (nested)"
    src_mismatch_cnt = 0
    for src, (exp_n, exp_cat, s1_k, s2_k, h3d_k) in spec_f5_counts.items():
        sub = [r for r in held_table if r["src"] == src]
        got_s1 = sum(int(r["s1_correct"]) for r in sub)
        got_s2 = sum(1 for r in sub if pol_by_id[r0_key][r["id"]]["correct"])
        got_h3d = sum(1 for r in sub if pol_by_id[h3d_key][r["id"]]["correct"])
        got_cats = {r["category"] for r in sub}
        if (len(sub), got_cats, got_s1, got_s2, got_h3d) != (exp_n, {exp_cat}, s1_k, s2_k, h3d_k):
            src_mismatch_cnt += 1
        # Check CSV values
        for sys_name, exp_k in [("System-1 (R1)", s1_k), ("System-2 (R0)", s2_k), ("HARP (H3d)", h3d_k)]:
            row_csv = csv_src_map[(sys_name, src)]
            if int(row_csv["n"]) != exp_n or not _approx(float(row_csv["accuracy"]), exp_k / exp_n, 1e-4):
                src_mismatch_cnt += 1
    _add_exact_check(
        results, "F5-02", "Fig 5",
        "All 8 source datasets x 3 systems match exact item counts, categories, and fig02_accuracy_by_source.csv",
        0, src_mismatch_cnt,
        "csv_v4_resolved/fig02_accuracy_by_source.csv + heldout_item_table.csv + route_v3_rows.jsonl",
    )

    # Provenance counts across 1,135 all items & 243 held-out items
    all_cat_cnt = Counter(r["provenance_category"] for r in prov_all)
    held_cat_cnt = Counter(prov_by_id[r["id"]]["provenance_category"] for r in held_table)
    cat_table_mismatches = sum(
        1 for r in held_table
        if r["category"] != prov_by_id[r["id"]]["provenance_category"]
    )
    _add_exact_check(
        results, "F5-03", "Fig 5",
        "Provenance Cat A/D counts: all 1,135 (A=755, D=380), held-out 243 (A=167, D=76), 0 table mismatches",
        (1135, 755, 380, 243, 167, 76, 0),
        (len(prov_all), all_cat_cnt["A"], all_cat_cnt["D"], len(held_table), held_cat_cnt["A"], held_cat_cnt["D"], cat_table_mismatches),
        "datasets/bench_v02_items_provenance.jsonl + heldout_item_table.csv",
    )

    # =======================================================================
    #  FIGURE 6 — Cost versus Accuracy & Pareto Frontier
    # =======================================================================
    _add_exact_check(
        results, "F6-01", "Fig 6",
        "fig03_cost_accuracy.csv has exactly 7 policy rows",
        7, len(fig03_cost_csv),
        "generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv",
    )
    spec_f6_costs = {
        "R1 always-S1": 0.0,
        "H1 legacy HARP (d<=0.45 & conf>=0.65)": 0.01745,
        "H3 HARP-v3 per-family conf (nested)": 0.01800,
        "H3d HARP-v3 + difficulty gate (nested)": 0.01805,
        "R5 global conf threshold (nested)": 0.01932,
        "R0 always-S2": 0.02150,
        "ORC oracle (not a policy)": 0.01138,
    }
    cost_csv_by_short = {r["policy"].split()[0]: r for r in fig03_cost_csv}
    cost_mismatches = 0
    for full_name, exp_cost in spec_f6_costs.items():
        short = full_name.split()[0]
        rj_rec = route_v3[full_name]
        csv_rec = cost_csv_by_short[short]
        if not (
            _approx(float(rj_rec["cost_per_1k_usd"]), exp_cost, 1e-6)
            and _approx(float(csv_rec["cost_per_1k_usd"]), exp_cost, 1e-6)
            and _approx(float(csv_rec["accuracy"]), float(rj_rec["accuracy"]), 1e-4)
            and _approx(float(csv_rec["s2_share"]), float(rj_rec["s2_share"]), 1e-4)
        ):
            cost_mismatches += 1
    _add_exact_check(
        results, "F6-02", "Fig 6",
        "All 7 policy costs, accuracies, and s2_shares match between fig03_cost_accuracy.csv, route_v3.json, and spec",
        0, cost_mismatches,
        "csv_v4_resolved/fig03_cost_accuracy.csv + original_logs/route_v3.json",
    )

    # Recompute deployable Pareto frontier (excluding ORC)
    deployable = [
        (short, float(cost_csv_by_short[short]["cost_per_1k_usd"]), float(cost_csv_by_short[short]["accuracy"]))
        for short in ("R1", "H1", "H3", "H3d", "R5", "R0")
    ]
    deployable.sort(key=lambda t: (t[1], -t[2]))
    pareto_set: list[str] = []
    best_acc = -1.0
    for short, _cost, acc in deployable:
        if acc > best_acc:
            pareto_set.append(short)
            best_acc = acc
    _add_exact_check(
        results, "F6-03", "Fig 6",
        "Deployable Pareto frontier sequence is [R1, H1, H3, H3d, R5] (R0 strictly dominated; ORC excluded)",
        ["R1", "H1", "H3", "H3d", "R5"], pareto_set,
        "generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv",
    )

    # =======================================================================
    #  FIGURE 7 — Bootstrap Uncertainty & Paired Differences (Resolved Only)
    # =======================================================================
    expected_f7_rows = [
        ("bootstrap accuracy", "always-S2", 0.8436, 0.7984, 0.8889),
        ("bootstrap accuracy", "HARP full (H3d)", 0.8519, 0.8066, 0.8971),
        ("bootstrap accuracy", "R5 global", 0.8601, 0.8148, 0.9012),
        ("paired difference (points)", "HARP full (H3d) - always-S2", 0.82, -2.06, 3.70),
        ("paired difference (points)", "H3 - always-S2", 0.41, -2.47, 3.29),
        ("paired difference (points)", "R5 - always-S2", 1.65, -0.41, 3.70),
    ]
    _add_exact_check(
        results, "F7-01", "Fig 7",
        "csv_v4_resolved/fig10_bootstrap.csv has 6 rows matching resolved Tables 5 & 6 exact bounds (R5 lower=-0.41, NOT 0.0)",
        expected_f7_rows,
        [
            (r["quantity"], r["policy"], float(r["estimate"]), float(r["ci_lo"]), float(r["ci_hi"]))
            for r in fig10_boot_csv
        ],
        "generated_outputs/csv_v4_resolved/fig10_bootstrap.csv",
    )

    # Guard explicitly against stale R5 CI=0.0, R0 CI_lo=0.7942, H3d CI_hi=0.893
    r5_pair_row = [r for r in fig10_boot_csv if r["policy"] == "R5 - always-S2"][0]
    _add_float_check(
        results, "F7-02", "Fig 7",
        "Resolved R5 - R0 paired CI lower bound == -0.41 pp (anti-stale guard)",
        -0.41, float(r5_pair_row["ci_lo"]), 1e-4,
        "generated_outputs/csv_v4_resolved/fig10_bootstrap.csv",
    )

    # Recompute all 6 rows directly from route_v3_rows.jsonl (2,000 / 5,000 resamples)
    recomp_f7_rows = []
    for name, pkey in [("always-S2", r0_key), ("HARP full (H3d)", h3d_key), ("R5 global", "R5 global conf threshold (nested)")]:
        vals = [1 if x["correct"] else 0 for x in pol_rows_ordered[pkey]]
        bstats = _route_boot(vals, n_boot=2000, seed=0)
        recomp_f7_rows.append((
            "bootstrap accuracy",
            name,
            round(sum(vals) / len(vals), 4),
            round(bstats[int(0.025 * 2000)], 4),
            round(bstats[int(0.975 * 2000)], 4),
        ))
    for name, pkey in [
        ("HARP full (H3d) - always-S2", h3d_key),
        ("H3 - always-S2", "H3 HARP-v3 per-family conf (nested)"),
        ("R5 - always-S2", "R5 global conf threshold (nested)"),
    ]:
        diffs = [
            (1 if pol_by_id[pkey][i]["correct"] else 0) - (1 if pol_by_id[r0_key][i]["correct"] else 0)
            for i in sorted_ids
        ]
        rmean, rlo, rhi = _paired_boot_route(diffs, n_boot=5000, seed=0)
        recomp_f7_rows.append(("paired difference (points)", name, round(rmean, 2), round(rlo, 2), round(rhi, 2)))
    _add_exact_check(
        results, "F7-03", "Fig 7",
        "All 6 rows of fig10_bootstrap.csv reproduced identically from route_v3_rows.jsonl (2,000 / 5,000 resamples)",
        expected_f7_rows, recomp_f7_rows,
        "original_logs/route_v3_rows.jsonl",
    )

    # =======================================================================
    #  FIGURE 8 — Failure Counts and Unmeasured Error Categories
    # =======================================================================
    s1_wrong = sum(1 for r in held_table if int(r["s1_correct"]) == 0)
    s2_wrong = sum(1 for r in held_table if int(r["s2_correct"]) == 0)
    s2_503 = sum(1 for r in held_table if int(r["s2_error"]) == 1)
    h3d_missed = sum(
        1 for r in held_table
        if pol_by_id[h3d_key][r["id"]]["route"] == "S1" and not pol_by_id[h3d_key][r["id"]]["correct"]
    )
    h3d_unnec = sum(
        1 for r in held_table
        if pol_by_id[h3d_key][r["id"]]["route"] == "S2" and int(r["s1_correct"]) == 1
    )
    h3d_s2_wrong = sum(
        1 for r in held_table
        if pol_by_id[h3d_key][r["id"]]["route"] == "S2" and not pol_by_id[h3d_key][r["id"]]["correct"]
    )
    h3d_s1_routes = sum(1 for r in held_table if pol_by_id[h3d_key][r["id"]]["route"] == "S1")
    h3d_no_gate_viol_rows = 2 * h3d_s1_routes

    expected_f8 = [
        ("wrong System-1 answers (all items)", "133", s1_wrong),
        ("wrong System-2 answers (all items)", "38", s2_wrong),
        ("System-2 HTTP 503 failures", "12", s2_503),
        ("HARP full: missed escalations", "5", h3d_missed),
        ("HARP full: unnecessary escalations", "87", h3d_unnec),
        ("HARP full: S2 wrong on routed-S2 items", "31", h3d_s2_wrong),
        ("feasibility violations, no admissibility gate (rows)", "56", h3d_no_gate_viol_rows),
        ("out-of-domain errors", "", None),
        ("hybrid seam errors", "", None),
    ]
    csv_f8_pairs = [(r["category"], r["count"]) for r in fig11_fail_csv]
    _add_exact_check(
        results, "F8-01", "Fig 8",
        "fig11_failure_counts.csv all 9 rows match spec & exact recomputed counts",
        [(c, cnt) for c, cnt, _ in expected_f8],
        csv_f8_pairs,
        "csv_v4_resolved/fig11_failure_counts.csv",
    )
    recomp_f8 = [cnt for _, _, cnt in expected_f8[:7]]
    _add_exact_check(
        results, "F8-02", "Fig 8",
        "Direct recomputation of the 7 measured failure counts matches [133, 38, 12, 5, 87, 31, 56]",
        [133, 38, 12, 5, 87, 31, 56],
        recomp_f8,
        "heldout_item_table.csv + original_logs/route_v3_rows.jsonl",
    )
    _add_exact_check(
        results, "F8-03", "Fig 8",
        "H3d total errors consistency: missed (5) + S2-wrong-on-routed (31) == 36 == 243 - 207",
        (36, 207),
        (h3d_missed + h3d_s2_wrong, 243 - (h3d_missed + h3d_s2_wrong)),
        "original_logs/route_v3_rows.jsonl",
    )
    _add_exact_check(
        results, "F8-04", "Fig 8",
        "violations_offline.json matches 729 contract rows and policy counts R0=0, R1=486, R5=94, HARP=0",
        (729, 0, 486, 94, 0),
        (
            viol_offline["rows"],
            viol_offline["policies"]["R0 always-S2"]["violations"],
            viol_offline["policies"]["R1 always-S1"]["violations"],
            viol_offline["policies"]["R5 confidence-only (fixed 0.65)"]["violations"],
            viol_offline["policies"]["HARP"]["violations"],
        ),
        "generated_outputs/analysis/violations_offline.json",
    )
    results.append(AssertionResult(
        id="F8-05",
        figure="Fig 8",
        description="Unmeasured failure categories (out-of-domain errors, hybrid seam errors)",
        status="NOT VERIFIABLE",
        expected="Empty/not measured (explicit placeholder rows in fig11_failure_counts.csv)",
        observed="0 observations recorded in canonical logs (empty strings in fig11_failure_counts.csv)",
        tolerance="N/A",
        source_path="generated_outputs/csv_v4_resolved/fig11_failure_counts.csv",
    ))

    # =======================================================================
    #  FIGURE 9 — HARP Component Ablation
    # =======================================================================
    _add_exact_check(
        results, "F9-01", "Fig 9",
        "fig12_ablation.csv contains 6 rows",
        6, len(fig12_abl_csv),
        "generated_outputs/csv_v4_resolved/fig12_ablation.csv",
    )

    # Recompute difficulty-only + admissibility counterfactual on heldout_item_table.csv
    dd_s1 = [1 if float(r["d"]) <= 0.45 else 0 for r in held_table]
    acc_diff_only = sum(int(r["s1_correct"]) if x else int(r["s2_correct"]) for r, x in zip(held_table, dd_s1)) / len(held_table)
    s2_diff_only = 1.0 - sum(dd_s1) / len(held_table)

    expected_f9 = [
        ("Full HARP (conf + difficulty + admissibility, per-family)", 0.8519, 0.8848, 0.0),
        ("Without difficulty gate", 0.8477, 0.8807, 0.0),
        ("Global threshold instead of per-family (R5)", 0.8601, 0.9300, 0.129),
        ("Legacy HARP rule (fixed d and conf thresholds)", 0.8395, 0.8066, 0.0),
        ("Without confidence gate (difficulty only + admissibility)", 0.4897, 0.1934, 0.0),
        ("Without admissibility gate (label-only accuracy unchanged)", 0.8519, 0.8848, 0.077),
    ]
    abl_mismatches = 0
    for row_csv, (exp_v, exp_acc, exp_s2, exp_viol) in zip(fig12_abl_csv, expected_f9):
        v_rate_str = row_csv["feasibility_violations"].split()[0]
        v_rate = float(v_rate_str)
        if (
            row_csv["variant"] != exp_v
            or not _approx(float(row_csv["routed_accuracy"]), exp_acc, 1e-4)
            or not _approx(float(row_csv["s2_share"]), exp_s2, 1e-4)
            or not _approx(v_rate, exp_viol, 1e-3)
        ):
            abl_mismatches += 1
    _add_exact_check(
        results, "F9-02", "Fig 9",
        "All 6 ablation variants in fig12_ablation.csv match spec accuracy, S2 share, and violation rate",
        0, abl_mismatches,
        "generated_outputs/csv_v4_resolved/fig12_ablation.csv",
    )
    _add_exact_check(
        results, "F9-03", "Fig 9",
        "Counterfactual difficulty-only (d<=0.45) recomputed on heldout_item_table.csv gives 119/243=0.4897 acc, 47/243=0.1934 S2",
        (0.4897, 0.1934),
        (round(acc_diff_only, 4), round(s2_diff_only, 4)),
        "generated_outputs/csv_v4_resolved/heldout_item_table.csv",
    )
    _add_float_check(
        results, "F9-04", "Fig 9",
        "Counterfactual no-admissibility violation rate: 56/729 == 0.0768 (~0.077)",
        56 / 729, h3d_no_gate_viol_rows / 729, 1e-4,
        "original_logs/route_v3_rows.jsonl",
    )

    return results, hashes


def _format_human_table(results: list[AssertionResult], hashes: dict[str, dict[str, Any]]) -> str:
    lines: list[str] = []
    lines.append("HARP Canonical Figure Foundation Validation")
    lines.append("=" * 80)
    lines.append(f"{'ID':<9} {'Figure':<7} {'Status':<15} {'Source Path'}")
    lines.append("-" * 80)
    counts = Counter(r.status for r in results)
    for r in results:
        lines.append(f"{r.id:<9} {r.figure:<7} {r.status:<15} {r.source_path}")
        if r.status != "PASS":
            lines.append(f"          Desc: {r.description}")
            lines.append(f"          Exp : {r.expected} | Obs: {r.observed}")
    lines.append("-" * 80)
    lines.append(
        f"Summary: total={len(results)} | PASS={counts['PASS']} | "
        f"FAIL={counts['FAIL']} | NOT VERIFIABLE={counts['NOT VERIFIABLE']}"
    )
    lines.append("")
    lines.append("Canonical Source SHA-256 Digests:")
    for rel, info in hashes.items():
        lines.append(f"  {info['sha256']}  ({info['bytes']:>7d} B)  {rel}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate canonical data for HARP Figures 1–9.")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON instead of text table.")
    args = parser.parse_args(argv)

    root = repo_root()
    results, hashes = run_all_validations(root)
    counts = Counter(r.status for r in results)

    if args.json:
        payload = {
            "repo_root": str(root),
            "summary": dict(counts),
            "total_assertions": len(results),
            "canonical_hashes": hashes,
            "assertions": [asdict(r) for r in results],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(_format_human_table(results, hashes))

    return 1 if counts["FAIL"] > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
