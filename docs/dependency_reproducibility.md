# Dependency versions

The Linux/Python 3.12 constraints file starts from the resolved dependencies in the v0.2.0 release's environment.txt, with security updates for the current branch. The archived environment.txt remains the record of the original experiment environment. CI and Docker install the direct requirements under these constraints and run pip check. The archived software and experiment workflows remain unchanged.

For a Linux environment:

```bash
python -m pip install -r requirements.txt -c constraints-linux-py312.txt
python -m pip check
```

The ordinary requirements file remains available for platform-specific installations. The constraints specify versions. A separate workflow generates a hash lock for Linux x86_64 with CPython 3.12 and verifies an offline installation. The lock is not portable to other platforms. These measures do not establish bit-for-bit reproducibility. Changes to dependency versions should be reviewed and tested before updating the constraints.

The separate [dependency audit](../.github/workflows/dependency-audit.yml) checks the pinned versions against known vulnerability reports. An unavailable advisory service is not a successful audit, and a clean audit does not prove the absence of vulnerabilities. The audit tool is not part of the application environment.

## Security update (29 November 2026)

[Dependency audit 46265475502](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46265475502) reported 42 advisories affecting Pillow 12.3.0 and listed Pillow 13.0.0 as the fixed version. The maintenance constraints now request 13.0.0. Compatibility and the repeat audit must pass before treating the update as validated. The published release remains unchanged.

The first Pillow update passed the advisory scan but failed dependency resolution because Streamlit 1.64.0 requires Pillow below 13. Streamlit 1.67.0 declares Pillow >=9.2.0 and <14 in its [versioned package configuration](https://github.com/streamlit/streamlit/blob/1.67.0/lib/pyproject.toml). Both current dependency files now request Streamlit 1.67.0. Integration tests must confirm the upgrade; the original archived environment is unchanged.

## Container base and wheel lock

The Dockerfile pins the Python 3.12 slim image digest recorded in [successful container run 46266721112](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46266721112). Update this digest deliberately after testing security updates.

The [dependency lock workflow](../.github/workflows/dependency-lock.yml) resolves the current constraints, downloads wheels, records SHA-256 hashes, and checks a fresh offline installation using pip --require-hashes. It publishes the candidate lock as a workflow artifact. Until the generated file has been reviewed and committed, CI and Docker continue using version constraints rather than enforcing wheel hashes. The original archive and environment record are preserved.
