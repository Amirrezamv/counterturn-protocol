# Independent review (L jobs)
The builder never issues the final PASS. Start separate agents or fresh sessions. Give each only the client request, the numbered checklist and the final files, not the builder's reasoning.

1. **Requirements reviewer:** each checklist line: PASS/FAIL + evidence. Lists anything asked but missing or added unasked.
2. **Domain reviewer:** tries to break it (run code, recompute numbers, proofread, inspect pixels) using playbooks.md.
3. **Client reviewer:** reads cold; what would trigger a revision request?

Rules: a finding needs location + evidence + severity (blocker/major/minor). Any blocker or major = FAIL. Minors are fixed too unless the fix adds risk. No majority vote: one proven defect wins. After fixes, rerun all three on the new files.

If no separate reviewer is available, do a second cold pass from the rendered file and write "reader: builder (not independent)" in the verdict. Never claim an independent review that did not happen.

Real client deliverables are scored per criterion out of 10 by the blind reviewer. Below 10 means named defects, fix and re-review while progress is real. A ceiling is reported to the owner before the final delivery gate, never rounded up.
