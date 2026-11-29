# Research workflow maintenance

The Paderborn intake, cohort, document, timebase and conditional-transfer workflows share a local [setup action](../.github/actions/paderborn-setup/action.yml). It retains Python 3.12, the existing requirements installation and the original archive-tool packages. Document and conditional-transfer jobs additionally install Poppler, as before.

Each workflow retains its original name, timeout, test selection, experiment command, protocol, thread settings and artifact name. Changes to the shared action trigger all five workflows. This reduces duplicated setup without replacing the separate experiment gates or merging their evidence records.

Other research workflows remain separate. Many acquire different datasets, use different resource limits or preserve experiment-specific preprocessing. Consolidate those only after comparing their commands and verifying equivalent outputs. Published experiment run links and registered evidence are not rewritten when a maintenance workflow runs.

The current branch includes dependency security updates. Reproducing an archived experiment exactly requires the recorded source revision and archived environment rather than assuming that a current workflow uses the historical dependency versions.
