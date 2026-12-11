# Lab 1 supplementary reproducibility experiment

This separate cloud workflow repeats the instructor's permitted local-remote alternative with 33 real raw Food-11 images (one image per class per split). It does not modify the original DVC pointers or imply that the student's earlier DagsHub upload was reproduced. It runs in an isolated disposable Git repository, pushes raw and processed versions to a local DVC remote, clones the repository without the data, pulls the processed version, checks out the raw-only commit, and restores the processed version. Logs and a genuine Food-11 Bread test fixture will be saved as artifacts.

Actual observations are pending execution. The existing original Lab 1 repository uses the reduced-data approach (990 files in the current DVC pointer); access to its original remote has not been verified.
