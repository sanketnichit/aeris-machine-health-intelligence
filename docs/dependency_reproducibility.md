# Dependency versions

The Linux/Python 3.12 constraints file starts from the resolved dependencies in the v0.2.0 release's environment.txt, with security updates for the current branch. The archived environment.txt remains the record of the original experiment environment. CI and Docker install the direct requirements under these constraints and run pip check. The archived software and experiment workflows remain unchanged.

For a Linux environment:

```bash
python -m pip install -r requirements.txt -c constraints-linux-py312.txt
python -m pip check
```

The ordinary requirements file remains available for platform-specific installations. These constraints do not pin wheel hashes or the Docker base image digest and do not establish bit-for-bit reproducibility. Changes to dependency versions should be reviewed and tested before updating the constraints.

The separate [dependency audit](../.github/workflows/dependency-audit.yml) checks the pinned versions against known vulnerability reports. An unavailable advisory service is not a successful audit, and a clean audit does not prove the absence of vulnerabilities. The audit tool is not part of the application environment.

## Security update (29 November 2026)

[Dependency audit 46265475502](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46265475502) reported 42 advisories affecting Pillow 12.3.0 and listed Pillow 13.0.0 as the fixed version. The maintenance constraints now request 13.0.0. Compatibility and the repeat audit must pass before treating the update as validated. The published release remains unchanged.
