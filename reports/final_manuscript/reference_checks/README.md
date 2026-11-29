# reference_checks/

Claim-level verification of the cited references (editorial pass v7, 4 November 2026).

- `claim_level_status.csv`: one row per cited key (70 keys from cleanup v6; 69 remain in the v7 manuscript). Columns: status, source level, evidence, issue, recommended correction, whether applied in v7, open action, and the citing sentence before and after v7.
- `build_reference_checks.py`: builds the CSV from the manuscript before and after v7 and from the cleanup-v6 category table kept in `../previous_versions/v6_before_editorial_pass/REFERENCE_VERIFICATION.md`.
- `render_verification_md.py`: renders `../REFERENCE_VERIFICATION.md` from the CSV.

Status meanings, limits, and open items are described in `../REFERENCE_VERIFICATION.md`. No paid calls were used. Full-text PDFs were read from a temporary folder and are not stored; the source-level column records what was accessible for each key.

Re-run:
    python3 build_reference_checks.py && python3 render_verification_md.py
(The first script reads `/home/user/paper/paper_src_pre_editorial_v7.md` and `/home/user/paper/paper_src.md`.)
