# ADR-002: Scope from the supervisor

Status: accepted, 2026-12-09

## Context

The supervisor sent four comments. They set the scope of the platform and the study.

## The comments

1. Focus on a couple of datasets, not only CT-RATE.
2. Start with a small sample of cases. Build a platform where radiologists log in and choose from a list of findings what is positive, negative or uncertain. Use two radiologists per scan.
3. Keep a list of important and non-important findings, to see whether under-reporting happens only in the non-important ones.
4. Propose an indication-aware accuracy: a simple accuracy metric that takes the indication into account.

## Decisions that follow

| Comment | What we build |
|---|---|
| 1 | Every scan carries its dataset and licence. Importers per dataset. The second dataset is still to be chosen |
| 2 | Roles `admin` and `radiologist`. Invite-only accounts. Each scan is assigned to exactly two different radiologists, who cannot see each other's reads. The reader form asks for every finding in the catalogue, with no default answer |
| 3 | `catalogue/findings_v1.yaml` tags each finding `important` or `non_important`. The list is frozen before reads start. Analysis splits under-reporting by this tag |
| 4 | `docs/metric.md` defines the metric first, with worked examples. Code follows only after the supervisor agrees |

## Still open

- Which second dataset.
- Who tags the findings, and how many findings.
- How two disagreeing readers are combined (consensus rule).
- The exact definition of indication-aware accuracy.
- The number of scans and the names of the two radiologists.
