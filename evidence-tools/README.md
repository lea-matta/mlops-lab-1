# Additional Lab 4 alias-change verification

The original lab explicitly asks to switch the registry alias to another version and test before and after restarting the inference service. The main training workflow tests serving and persistence, but its restart alone is not sufficient to establish a version change.

After a successful evidence workflow produces the mlflow-registry-snapshot artifact, commit its run ID (digits only) to evidence-tools/registry-run.txt on the mlops-labs-2-5 branch to trigger the separate alias-reload-evidence workflow. It restores a disposable copy of the registry; compares API predictions against separately loaded reference model versions; changes the champion alias; confirms the old version stays loaded until restart; confirms the new version after restart; restores the original champion; and records Compose and frontend health evidence. This deliberately avoids modifying the original registry snapshot and avoids retraining.

No measured results for this demonstration are claimed until the workflow completes.

Verified run: https://github.com/lea-matta/mlops-lab-1/actions/runs/48810979823 completed successfully. Alias changed from v1 to v3, predictions remained unchanged before restart and matched v3 after restart. Standalone writable-layer loss, named-volume preservation, deletion and frontend health were also verified.
