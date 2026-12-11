# Lab 5 — CI/CD and quality gates
1. A real model makes unit tests dependent on server availability, credentials, aliases, artifacts and dependencies unrelated to serving logic.
2. Fake model tests prove decoding, tensor shape, category mapping, softmax and JSON, not actual recognition accuracy.
3. Cross-split duplicate hashes catch leakage; leakage may inflate measured generalization without visible errors. Synthetic duplicate test covers failure and recovery. More importantly, actual cloud run [48804229381](https://github.com/lea-matta/mlops-lab-1/actions/runs/48804229381) downloaded Food-11 and prepared 3,292 mini images (1,100 training, 1,096 validation, 1,096 evaluation). Four checks passed; the cross-split MD5 check failed, correctly blocking training. The opt-in deduplication pass retains held-out images first and refills each mini class from its own original split without moving images across splits. The corrected cloud run [48804880450](https://github.com/lea-matta/mlops-lab-1/actions/runs/48804880450) excluded 44 cross-split duplicate candidates (39 validation, 5 training) and refilled the mini splits to 1,100/1,096/1,096 images. All five checks passed. Copying one training Bread image to evaluation increased evaluation to 1,097 and failed only the duplicate check. Removing it restored 1,096 and all checks passed. This is direct measured evidence of failure and recovery.
4. Validate after preparing data and before training/registration, or on a data-accessible runner after DVC pull.
5. needs: test skips smoke if test fails; without it smoke may execute independently.
6. Initial run [48804040259](https://github.com/lea-matta/mlops-lab-1/actions/runs/48804040259) resolved 170 packages in 1.59 s and installed 159 in 0.500 s; corrected run [48804229431](https://github.com/lea-matta/mlops-lab-1/actions/runs/48804229431) resolved 170 in 1.92 s and installed 159 in 0.608 s. Both were cache misses; the corrected run saved the cache and passed Ruff and all 12 tests in 1.38 s. A subsequent run [48804880449](https://github.com/lea-matta/mlops-lab-1/actions/runs/48804880449) reported a cache hit, resolved 170 packages in 0.479 s and installed 159 in 1.66 s; Ruff and 13 tests passed (1.23 s), then the image built and the API returned {"status":"ok"}. Comparing the two successful CI runs, elapsed time from first test job log to last smoke job log was approximately 131.9 s (cold) versus 116.2 s (warm), excluding initial queue time, a reduction of about 12%. Dependency resolution improved by about 75% (1.92 s to 0.479 s); installation time did not improve (0.608 s to 1.66 s), so a cache hit is not proof that every step speeds up. Docker build and health smoke also completed sooner; runner variability may contribute.
7. SHA tags tie images to code commits. latest is mutable: two machines pulling at different times may get different code under the same tag. Digest is strongest immutable reference.
8. Least privilege: publishing job alone needs package write access; a compromised overprivileged step could alter source or packages.
9. A failed required check blocks merge after protection is configured. The active main ruleset (https://github.com/lea-matta/mlops-lab-1/rules/29289411) requires pull requests and successful test and smoke checks, blocks force pushes/deletion and has no bypass actors. In isolated PR #2 (https://github.com/lea-matta/mlops-lab-1/pull/2), the deliberate assertion expected Soup for a Bread filename. Run 48808103596 passed Ruff, then pytest reported 13 passed and one deliberate failure; smoke and publishing were skipped. GitHub API reported mergeable_state=blocked. The PR was closed without merging, preserving the evidence and main branch. https://github.com/lea-matta/mlops-lab-1/actions/runs/48808103596
10. SE = sqrt(p(1-p)/n); accept if candidate >= champion + 2SE. Measured in [run 48807037259](https://github.com/lea-matta/mlops-lab-1/actions/runs/48807037259): n=1096, champion v1 p=0.753650; 2SE=0.026031 (2.6031 percentage points), threshold=0.779681. Candidate v2 (LR 0.000001, run fe72b51f445c4b6391febe5d463a92c7) scored 0.125000: rejected, challenger. Candidate v3 (LR 0.0001, run 1592fcd5b1724691ac1ab8479350509f) scored 0.756387: rejected, challenger. Its improvement of 0.2737 points is below the threshold. Champion remains v1; the challenger alias is reassigned to v3. The script logs the decision, both accuracies, two-SE and test size as version tags. See [evidence](https://github.com/lea-matta/mlops-lab-1/actions/runs/48807037259/artifacts/16535234808).
11. Run promotion as a post-training script in the same environment, or use hosted MLflow (e.g. DagsHub) and an authorized runner with protected credentials.
12. Pipeline:

```mermaid
flowchart TD
  A[Git push or PR] --> B[Automatic lint and tests]
  B --> C[Automatic Docker build and health smoke]
  C --> D[Human review and protected main merge]
  D --> E[Automatic main CI and GHCR publish by SHA]
  E --> F[Human deployment or docker pull]
  G[Data preparation and validation] --> H[Train and log MLflow metrics]
  H --> I[Register candidate version]
  I --> J[Promotion gate chooses alias]
  J --> K[Human restart inference]
  F --> K
  K --> L[Running API loads champion]
```

Code version is decided by Git SHA; model version independently by the MLflow alias and promotion gate. Actual Actions and model promotion decisions are verified. GHCR publication and package pull remain to be verified. Protected-main demonstration is verified above.
