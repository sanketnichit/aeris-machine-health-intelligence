# Research workflow maintenance

The Paderborn intake, cohort, document, timebase and conditional-transfer workflows share a local [setup action](../.github/actions/paderborn-setup/action.yml). It retains Python 3.12, the existing requirements installation and the original archive-tool packages. Document and conditional-transfer jobs additionally install Poppler, as before.

Each workflow retains its original name, timeout, test selection, experiment command, protocol, thread settings and artifact name. Changes to the shared action trigger all five workflows. This reduces duplicated setup without replacing the separate experiment gates or merging their evidence records.

Other research workflows remain separate. Many acquire different datasets, use different resource limits or preserve experiment-specific preprocessing. Consolidate those only after comparing their commands and verifying equivalent outputs. Published experiment run links and registered evidence are not rewritten when a maintenance workflow runs.

The current branch includes dependency security updates. Reproducing an archived experiment exactly requires the recorded source revision and archived environment rather than assuming that a current workflow uses the historical dependency versions.

## MFPT acquisition

All ten MFPT workflows use the same pinned source inventory, download destination and curl limits. The [shared acquisition action](../.github/actions/mfpt-acquire/action.yml) retains those commands verbatim. Each caller still creates its own evidence directory and retains its own test selection, optional evidence verification, experiment command, environment capture, revision capture, timeout and artifact name. The shared action triggers the ten workflows when changed. Existing evidence and publication records remain unchanged.

## Closed research scope

The DIRG, MFPT and other historical workflows remain available for reproducibility. The DIRG workflow retains its manual experiment selector and the narrow workflow-file push trigger used for the completed condition run. Avoid editing that workflow merely to disable the trigger, as the previous configuration could initiate another large acquisition. Do not rerun historical experiments or publish another release solely to mark closeout. Keep archived run links intact; see [project closeout](project_closeout.md).
