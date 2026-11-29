"""Renders REFERENCE_VERIFICATION.md from reference_checks/claim_level_status.csv (editorial pass v7)."""
import csv
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "claim_level_status.csv")
OUT = "/home/user/FINAL_SUBMISSION/REFERENCE_VERIFICATION.md"


def esc(s):
    return (s or "").replace("|", "/").replace("\n", " ").strip()


def main():
    rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
    st = Counter(r["status_v7"] for r in rows)
    cat = Counter(r["category_v6"] for r in rows)
    removed = [r["key"] for r in rows if r["sentence_v7"].startswith("(removed")]
    L = []
    L.append("# REFERENCE_VERIFICATION.md")
    L.append("")
    L.append("Editorial pass v7, 4 November 2026. Supersedes the cleanup v6 version (kept in `previous_versions/v6_before_editorial_pass/`). Machine-generated from `reference_checks/claim_level_status.csv` by `reference_checks/render_verification_md.py`.")
    L.append("")
    L.append("## Scope and counts")
    L.append("")
    L.append(f"- Keys cited in the v6 manuscript: {len(rows)}. In the v7 manuscript: {len(rows) - len(removed)} (removed: {', '.join('`'+k+'`' for k in removed)}).")
    L.append(f"- Cleanup v6 categories: A {cat['A']} (carried forward, not re-read in v7); B {cat['B']}; C {cat['C']}. The 57 B and C keys were audited in v7.")
    L.append("- v7 status for all 70 keys:")
    for k in ["Verified", "Partially verified", "Metadata issue", "Unsupported", "Inaccessible"]:
        L.append(f"  - {k}: {st.get(k, 0)}")
    L.append("")
    L.append("## What the statuses mean")
    L.append("")
    L.append("- **Verified**: the cited sentence was matched to the source. For most ML papers this is the full PDF text; for dataset papers it is the title and abstract only, and the table says so. It is not a reading of the whole paper.")
    L.append("- **Partially verified**: the source supports part of the sentence, or only the title, abstract or metadata was accessible. The wording was reduced to what is supported.")
    L.append("- **Metadata issue**: the claim is supported, but the reference details (venue, title or year) were out of date. The reference was updated.")
    L.append("- **Unsupported**: the source does not support the sentence as cited. The claim was removed or moved to a source that supports it.")
    L.append("- **Inaccessible**: the full text could not be read, so the claim could not be checked. The sentence was reduced to the metadata-supported part.")
    L.append("")
    L.append("Statuses for the 13 cleanup-v6 A entries are carried forward. Metadata-only statuses are labelled as such in the `source_level` column.")
    L.append("")
    L.append("## Limits")
    L.append("")
    L.append("- No paid API, Jev or cloud calls were used. Web and publisher pages were read for free.")
    L.append("- Publisher pages for Science, APA, Nature and IEEE returned abstracts, metadata or errors rather than full text. Those entries are labelled with their source level.")
    L.append("- Full-text PDFs were fetched to a temporary folder and are not stored in the workspace. Evidence statements in the table summarise what was matched.")
    L.append("- arXiv identifiers are used as the link for preprints. arXiv DOIs (10.48550/arXiv.<id>) were not individually resolved, except that the arXiv record for 2505.19435 lists one.")
    L.append("- Author lists were not re-verified for every entry. Where an author list is shortened to 'et al.', it is taken from the record used in cleanup v6.")
    L.append("")
    L.append("## Per-key results")
    L.append("")
    L.append("| No. | Key | v6 cat. | v7 status | Source level | Evidence | Issue | Recommended correction | Applied in v7 | Open action |")
    L.append("|---:|---|:---:|---|---|---|---|---|---|---|")
    for r in rows:
        L.append("| {} | `{}` | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["no_v6"], r["key"], r["category_v6"], r["status_v7"], esc(r["source_level"]),
            esc(r["evidence"]), esc(r["issue"]) or "—", esc(r["recommended_correction"]) or "—",
            esc(r["applied_in_manuscript_v7"]), esc(r["open_action"]) or "—"))
    L.append("")
    L.append("## Open items for the authors")
    L.append("")
    L.append("1. Stanovich and West: obtain full text to verify the System 1 / System 2 labels claim, or keep the reworded sentence.")
    L.append("2. Chow (1970): verify the calibrated-confidence condition from full text or a citing source.")
    L.append("3. Kahneman (2011) and Sloman (1996): check the book or full text if the framing wording is to be stronger than the current sentences.")
    L.append("4. Confirm venues recorded as 'not re-verified in this pass' (Wei, Yao, Aggarwal, tu2025autothink).")
    L.append("5. Pan et al.: confirm the author list against the ACM record.")
    L.append("6. Silver et al.: the Nature record author list should be completed from the DOI page; the entry currently uses 'Silver D, et al.'.")
    L.append("")
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("wrote", OUT, "rows", len(rows), dict(st))


if __name__ == "__main__":
    main()
