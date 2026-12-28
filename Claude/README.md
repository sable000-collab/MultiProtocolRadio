# Claude — Independent hardware audits

This root-level directory is reserved for independent audit reports produced by Claude. It is separate from the project development history and records reviewer conclusions, not approved design changes or purchase authorization.

## Audit index

| Report | Reviewed baseline | Verdict | Project response |
|---|---|---|---|
| [SABLE_TriLink_A03_audit.md](SABLE_TriLink_A03_audit.md) | Hardware 5b5c380fca373a9179cfc232dd0cf3c0be953b09; manufacturing export 7574833c580281c853616027481f06cf6d9dcb62 | CONDITIONAL; 0 P0/P1, 9 P2, 6 P3 | [Step 38](../docs/design/Step38.md) |

## Audit format

Use Markdown (UTF-8, readable by humans and AI); use CSV or JSON for supplementary machine-readable check results when useful. Keep each new report as a distinct dated file rather than overwriting an earlier report. Preserve received originals, including their original language. New project documentation should be in English.

Each new audit should identify:

- Audit date, reviewer, scope, exact commit(s), and relevant tool versions.
- Verdict and the evidence inspected, distinguishing direct observations, calculations, engineering estimates, and unknowns.
- Stable finding IDs, severity, affected references/files/nets, evidence, failure mode, recommended correction, and verification criteria.
- Limitations, untested assumptions, release blockers, and remaining physical validation.
- Relevant references and reproducible checks.

Suggested severity: P0 = critical defect, P1 = likely major failure or respin, P2 = material risk requiring review or verification, P3 = lower-priority improvement or documentation item. Preserve the original reviewer's severity definitions if they differ.

Project decisions, remediation and acceptance evidence are maintained separately in the project design history; link to the audit and its finding IDs. An audit report does not authorize design changes, procurement, or manufacturing. Blind audits should not be given earlier reviewer conclusions unless a follow-up comparison is specifically requested.

Repository access permissions are managed by the owner; this folder does not grant or alter access.
