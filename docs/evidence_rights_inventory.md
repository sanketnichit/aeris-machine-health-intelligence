# MFPT and Paderborn evidence inventory

Reviewed: 29 November 2026. Scope: the local AERIS v0.2.0 release package at source revision `5e6aba8f01f0a35347698c4c45661b09db7a92ca`. All four files listed in its SHA256SUMS matched. The inner source archive SHA-256 is `f4666973cd6753e1550fad6304802e5c2711ce378de68676f71a7d38eee83036`.

The inner ZIP contains 406 entries, including 15 MFPT/Paderborn evidence JSON files. Its member inventory contains no MAT, CSV, RAR, PDF, WAV, NPY, NPZ, HDF5 or model-cache files. This is an archive inventory and inspection of JSON structure, not a complete legal review of every embedded value or a verification of the currently hosted Zenodo bytes.

## Source terms

- MFPT: Eric Bechhoefer, Condition Based Maintenance Fault Database for Testing Diagnostics and Prognostic Algorithms (2013). The [pinned MathWorks redistribution](https://github.com/mathworks/RollingElementBearingFaultDiagnosis-Data/tree/d3efefb6ce84fa1ee6c0311f80f7c89cf903ad1d) identifies CC BY-NC-SA 4.0.
- Paderborn: Christian Lessmeier et al., KAt-DataCenter, Paderborn University. The [original publisher](https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter) identifies CC BY-NC 4.0 in the existing project documentation.

All 15 records contain source attribution. Files below are under research/evidence/ in the archived source tree. MFPT summaries contain diagnostic scores and scenario aggregates; the transfer summary also contains 17 record-level entries. Paderborn includes specimen inventories, document-derived geometry candidates, channel and timing metadata and conditional diagnostic results. The conditional summary's existing attribution describes structural metadata only, although its contents also include diagnostic results.

| File | Content requiring review |
|---|---|
| mfpt_bias_budget_summary.json | Derived bias-budget scenario metrics |
| mfpt_breakpoint_summary.json | Derived refinement metrics |
| mfpt_common_mode_summary.json | 120 scenario summaries |
| mfpt_counterexample_summary.json | Derived point evaluations and counts |
| mfpt_measurement_fusion_summary.json | Two-channel fusion scenario summaries |
| mfpt_measurement_width_summary.json | Width grid and scenario metrics |
| mfpt_order_uncertainty_summary.json | Interval scenario results |
| mfpt_possibility_summary.json | Diagnostic possibility sets and counts |
| mfpt_robustness_summary.json | Perturbation scenario results |
| mfpt_transfer_summary.json | Record identifiers, source metadata and derived spectral fractions |
| paderborn_cohort_summary.json | Specimen and archive inventory |
| paderborn_conditional_summary.json | Geometry candidates, orders and conditional results |
| paderborn_documents_summary.json | Document-derived specimen metadata |
| paderborn_intake_summary.json | Source and selected-record inventory |
| paderborn_timebase_summary.json | Time axes and channel metadata |

## Redistribution status

The code license does not override third-party rights. Numerical facts and aggregate results are not automatically adaptations, but protected source expression, database rights and applicable license terms must be assessed for the particular material. Until that review is complete, treat all listed material as subject to the relevant source restrictions where applicable; do not assume commercial reuse or further redistribution is cleared.

Review priority: record-level spectral fractions, specimen document-derived values and timing metadata. Obtain clarification from the dataset custodians about publication of derived numerical summaries and metadata. Review the remaining datasets, reports and workflow artifacts separately. No specific derived-material redistribution clarification has been received for the listed files, and the existing Zenodo release has not been changed.


## Owner clarification — 14 December 2026

On 13 December 2026 the Paderborn dataset creator and owner confirmed the general permission for noncommercial academic use with attribution and the CC BY-NC 4.0 license. Commercial or intended commercial use requires a separate agreement and fee. This confirms the general academic-use terms; it is not additional authorization covering each of the five Paderborn-derived JSON files above. The author reports sending a follow-up on 14 December requesting clarification for derived numerical results, figures and research findings on GitHub, Zenodo and in academic publications.

| Question | Current status |
|---|---|
| Paderborn noncommercial academic use | Confirmed by dataset owner, subject to attribution and license terms |
| Paderborn source attribution | Author, institution, dataset link and paper recorded in DATA_LICENSE.md and manuscript reference 14 |
| Paderborn specific derived-material distribution | Clarification requested; response pending |
| Paderborn commercial or intended commercial product use | Separate paid agreement required; none obtained |
| MFPT specific derived-material distribution | Outstanding; no new clarification verified in this review |

The five Paderborn files and ten MFPT files remain in the review inventory. The historical checksummed files are not rewritten. No private message, contact address or screenshot is reproduced in the repository. See [dataset attribution](../DATA_LICENSE.md) for the public source links. The scope of this note is the correspondence supplied by the author, not an independent legal determination or a review of the live Zenodo archive.
