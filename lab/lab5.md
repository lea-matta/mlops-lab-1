# Lab 5 — CI/CD and quality gates
1. A real model makes unit tests dependent on server availability, credentials, aliases, artifacts and dependencies unrelated to serving logic.
2. Fake model tests prove decoding, tensor shape, category mapping, softmax and JSON, not actual recognition accuracy.
3. Cross-split duplicate hashes catch leakage; leakage may inflate measured generalization without visible errors. Synthetic duplicate test covers failure and recovery.
4. Validate after preparing data and before training/registration, or on a data-accessible runner after DVC pull.
5. needs: test skips smoke if test fails; without it smoke may execute independently.
6. Compare actual first and second CI durations and cached dependency sync times; pending run results.
7. SHA tags tie images to code commits. latest is mutable: two machines pulling at different times may get different code under the same tag. Digest is strongest immutable reference.
8. Least privilege: publishing job alone needs package write access; a compromised overprivileged step could alter source or packages.
9. A failed required check blocks merge after protection is configured. Actual protection and deliberate-failure PR demonstration pending.
10. SE = sqrt(p(1-p)/n); accept if candidate >= champion + 2SE. With p=.80 and n=1000, 2SE=.025298 (2.53 points), illustrative only. Real candidate metrics, decisions and n are recorded by the evidence workflow.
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

Code version is decided by Git SHA; model version independently by the MLflow alias and promotion gate. Actual Actions runs, package pull, protected-main demonstration and model promotions remain to be verified.
