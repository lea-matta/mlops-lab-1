# Lab 1 — Git/DVC and data preparation
Existing repository evidence: original six commits, including 951fc50 (raw pointer), 552d9ea (processed pointer) and 326822d (original answers document). The existing data.dvc pointer records 990 files, 23,401,399 bytes.

1. uv init creates project metadata, README, Python version marker and starter source depending on project type. uv.lock records resolved dependencies.
2. .dvc/config holds shared settings; .dvc/.gitignore excludes local settings/cache; .dvcignore controls DVC traversal. Commit shared files, not private settings or cache.
3. --global writes user-level config; project config is default; --local writes ignored .dvc/config.local; --system is machine-wide. Never commit credentials.
4. dvc add data adds /data to Git ignore so Git tracks only its pointer.
5. data.dvc stores path, hash, size and file count; its directory hash refers to DVC content-addressed objects.
6. GitHub holds source and pointer; DagsHub holds uploaded DVC objects if push succeeded. Remote availability remains unverified.
7. Fresh clone lacks data; configure/authenticate the remote and run dvc pull.
8. Checkout the raw-only Git commit and run dvc checkout to remove processed directories; return to main and run dvc checkout to restore them when objects are cached. Actual checkout not repeated here.

The committed remote name is origin, but its URL is absent. Restore the original remote configuration before reproducing the original DVC checkout.

Cloud reproduction: Food-11 was downloaded and preprocessing ran successfully in [run 48804229381](https://github.com/lea-matta/mlops-lab-1/actions/runs/48804229381): 9,866 training, 3,430 validation, 3,347 evaluation images; 3,292 mini images before deduplication. Lab 5 detected duplicate content across splits. The optional --deduplicate pass preserves raw and full processed data while producing a leakage-checked mini dataset.

Corrected cloud run 48804880450: clean mini dataset retained 3,292 images; 44 cross-split duplicate candidates were excluded and replaced from their original splits. All five contracts passed. Raw and full processed datasets were preserved.

Supplementary DVC questions 6–8: [cloud run 48807037394](https://github.com/lea-matta/mlops-lab-1/actions/runs/48807037394) demonstrated push, a fresh clone without data, pull (99 files restored), raw-only checkout (33 files, processed directories absent) and processed checkout (99 files restored) with a local remote. See dvc-cloud-demo.md for exact pointer hashes. The original DagsHub remote is still unverified.
