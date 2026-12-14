# Dataset Attribution

AERIS uses the **AI4I 2020 Predictive Maintenance Dataset** from the UCI Machine Learning Repository, dataset ID 601.

Source:
https://doi.org/10.24432/C5HS5C

UCI lists the dataset under **CC BY 4.0**. The dataset is synthetic and is used here as a benchmark for a portfolio/research project.

The project code is licensed separately under MIT. The code license does not change the dataset's own license or attribution requirements.

## Expanded research datasets

- NASA C-MAPSS: simulated turbofan degradation benchmark; [NASA source archive](https://data.nasa.gov/docs/legacy/CMAPSSData.zip).
- CWRU: [Bearing Data Center](https://engineering.case.edu/bearingdatacenter); XJTU-SY and PRONOSTIA: source details and attribution in the corresponding frozen research protocols and reports. Consult the original dataset terms before acquiring or redistributing source files; this notice does not grant additional rights.
- MFPT: Eric Bechhoefer, Condition Based Maintenance Fault Database for Testing Diagnostics and Prognostic Algorithms (2013); the pinned [MathWorks redistribution](https://github.com/mathworks/RollingElementBearingFaultDiagnosis-Data/tree/d3efefb6ce84fa1ee6c0311f80f7c89cf903ad1d) states CC BY-NC-SA 4.0.
- Paderborn: Christian Lessmeier et al., KAt-DataCenter, Chair of Design and Drive Technology, Paderborn University, [Lessmeier et al. (2016), PHM Europe](https://doi.org/10.36001/phme.2016.v3i1.1577); [original publisher](https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter), CC BY-NC 4.0; [versioned archive mirror](https://doi.org/10.5281/zenodo.15845309). The registered evidence includes structural metadata and derived diagnostic summaries, not raw signals or PDFs.

The MIT license applies to AERIS code and original documentation, not third-party datasets. The archive contains numerical research summaries and structural metadata with source attribution; third-party rights in any derived material remain subject to the applicable terms. This is a noncommercial research release, not a grant of commercial dataset rights. The release owner must review derived-evidence redistribution permissions before publication. The archived v0.1.0 terms are unchanged.

## Redistribution review status

The existing archive includes derived evidence. Whether particular derived files are subject to the original dataset restrictions must be assessed before further redistribution. No permission is inferred from a public download, and an additional notice cannot replace permission. Until the file-level review is complete, do not treat MFPT- or Paderborn-derived evidence as covered by MIT or as cleared for commercial reuse. The published archive and its historical notices are unchanged.

The [v0.2.0 evidence rights inventory](docs/evidence_rights_inventory.md) lists the 15 affected JSON files and records the scope and limits of the local archive inspection.

## Paderborn source clarification — 14 December 2026

The dataset creator and owner confirmed on 13 December 2026 that noncommercial academic use is allowed with the required source citation and attribution. The dataset remains under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Commercial activity, intended commercial products and customer-specific product development require a separate licensing agreement and fee. The research use here is noncommercial; no commercial rights or additional permission are asserted.

Required attribution: Christian Lessmeier et al., KAt-DataCenter, Chair of Design and Drive Technology, Paderborn University; [KAt-DataCenter](https://mb.uni-paderborn.de/kat/forschung/bearing-datacenter#c374353); [benchmark publication](https://doi.org/10.36001/phme.2016.v3i1.1577). Specific clarification regarding distribution of derived numerical results, metadata and figures through GitHub, Zenodo and academic publications has been requested by the author and remains outstanding. See the [evidence inventory](docs/evidence_rights_inventory.md). Private correspondence is not included.

## DIRG exploratory benchmark (post-v0.2.0)

Garibaldi, Fasana, Marchesiello and Daga, [Politecnico di Torino rolling bearing test rig, Zenodo v1](https://doi.org/10.5281/zenodo.3559553), CC BY 4.0. Cite Daga et al. (2019), [MSSP 120, 252–273](https://doi.org/10.1016/j.ymssp.2018.10.010). The accepted manuscript has separate terms. Raw archives and source PDFs are not committed. See [DIRG protocol](research/DIRG_STATIONARY_PROTOCOL.md) for provenance and scope. This is a new development study, not part of the published v0.2.0 archive.

The [DIRG retained decision table](research/dirg_closeout/README.md) is a post-release derived output provided with CC BY 4.0 source attribution. It does not alter terms on MFPT, Paderborn or other materials. The [closeout](docs/project_closeout.md) is not a further dataset or software redistribution grant.
