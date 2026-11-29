# Environment provenance (HARP)

**Status: reconstructed/current. This is not a record of the environment that produced the experiments.**

No `pip freeze`, lockfile, conda file or Dockerfile from the original runs exists (RECOVERY_REPORT.md, section 0).
The file `requirements-reconstructed-current.txt` lists only versions that can be traced to a project file, and
records what was measured in the audit sandbox. The full current listing is in
`pip_freeze_CURRENT_audit_sandbox_not_historical.txt`. It was produced from the current sandbox and says nothing about the 2026 runs.

| Package | Declared in `requirements.txt` | Declared in archived `requirements.txt.bak` | Installed in audit sandbox | Used by | Status |
|---|---|---|---|---|---|
| Python | "tested with Python 3.13" (comment) | same comment | 3.13.18 | all | declared (comment) + measured (current) |
| numpy | 2.3.5 | 2.3.5 | 2.3.5 | s1_v3, route_v3, analysis_v4 | declared; matches current |
| scikit-learn | 1.6.1 | 1.6.1 | 1.6.1 | s1_v3, s1_baselines_dev | declared; matches current |
| scipy | 1.17.1 | 1.17.1 | 1.17.1 | dev_sentiment_paired_check.py (added this pass) | declared; matches current |
| matplotlib | 3.11.2 | 3.11.2 | 3.11.2 | analysis_v4, real_figures | declared; matches current |
| pandas | 2.2.3 | 2.2.3 | 2.2.3 | none found in scanned scripts | declared only |
| python-docx | 1.1.2 | 1.1.2 | 1.1.2 | paper/build_docx.py | declared; matches current |
| pillow | 13.0.0 | not listed | 13.0.0 | paper/build_pdf.py | declared (audit v5 addition) |
| reportlab | 5.1.0 | not listed | not installed at first check; installed 5.1.0 for PDF rebuild | paper/build_pdf.py | declared; installed later |
| pypdf | 6.21.4 | not listed | not installed at first check; installed 6.21.4 for checks | verify step, PDF text check | declared; installed later |

What this establishes: the versions above were declared in project files, and the first seven packages are
installed at the declared versions in the current sandbox.

What this does **not** establish: that these versions were used for the original experiments. The archived
`requirements.txt.bak` (pre-audit-v5) is missing the audit-v5 additions, so the declared set changed over time.
Experiment results that depend on library numerics (for example the `LinearSVC` candidates, which have no fixed
`random_state`) may differ across library versions.
