# Dependency versions

The Linux/Python 3.12 constraints file starts from the resolved dependencies in the v0.2.0 release's environment.txt, with security updates for the current branch. The archived environment.txt remains the record of the original experiment environment. Linux x86_64 CI and AMD64 Docker install from the verified wheel lock and run pip check. Other Docker architectures use version constraints. The archived software and experiment workflows remain unchanged.

For a Linux environment:

```bash
python -m pip install -r requirements.txt -c constraints-linux-py312.txt
python -m pip check
```

The ordinary requirements file remains available for platform-specific installations. The constraints specify versions. A separate workflow generates a hash lock for Linux x86_64 with CPython 3.12 and verifies an offline installation. The lock is not portable to other platforms. These measures do not establish bit-for-bit reproducibility. Changes to dependency versions should be reviewed and tested before updating the constraints.

The separate [dependency audit](../.github/workflows/dependency-audit.yml) checks the pinned versions against known vulnerability reports. An unavailable advisory service is not a successful audit, and a clean audit does not prove the absence of vulnerabilities. The audit tool is not part of the application environment.

## Security update (29 November 2026)

[Dependency audit 46265475502](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46265475502) reported 42 advisories affecting Pillow 12.3.0 and listed Pillow 13.0.0 as the fixed version. The maintenance constraints now request 13.0.0. The repeat audit passed after the Streamlit compatibility update. The published release remains unchanged.

The first Pillow update passed the advisory scan but failed dependency resolution because Streamlit 1.64.0 requires Pillow below 13. Streamlit 1.67.0 declares Pillow >=9.2.0 and <14 in its [versioned package configuration](https://github.com/streamlit/streamlit/blob/1.67.0/lib/pyproject.toml). Both current dependency files now request Streamlit 1.67.0. CI, container, fleet browser and reliability checks passed at revision 15a3823329446710e74f81e1db229fb3569d347a. The original archived environment is unchanged.

## Container base and wheel lock

The Dockerfile pins the Python 3.12 slim image digest recorded in [successful container run 46266721112](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46266721112). Update this digest deliberately after testing security updates.

The [dependency lock workflow](../.github/workflows/dependency-lock.yml) resolves the current constraints, downloads wheels, records SHA-256 hashes, and checks a fresh offline installation using pip --require-hashes. It publishes the candidate lock as a workflow artifact. The generated lock was verified in [run 46267121872](https://github.com/sanketnichit/aeris-machine-health-intelligence/actions/runs/46267121872): offline installation, pip check, evidence verification and 449 tests passed. The committed lock records all 55 resolved wheels. Linux x86_64 CI and amd64 Docker enforce those hashes; other Docker architectures use version constraints only and are not covered by this hash-lock verification. The lock verification workflow checks that the generated and committed locks agree. Update requirements, constraints and the lock together. For platforms other than Linux x86_64 CPython 3.12, retain the ordinary installation instructions. The original archive and environment record are preserved.
