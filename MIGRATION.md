# Technical package: migration record

Source: https://github.com/MirafzalBRO/research
Source commit: c4071f0de17ae53907cbe1a5cc9452e379260d3c

This folder is a technical distribution of the existing study, not a new experiment or a claim of new authorship. The original local repository, including its Git history, remains in `C:\Users\Mirafzal\Documents\research-backup`.

## Changes in this package

- Replaced the landing README with technical navigation and reproduction instructions.
- Adapted the two Colab notebook setup cells for a configurable repository URL and full commit SHA; new outputs use separate runtime folders.
- Left experiment Python code, analysis and original outputs unchanged. Repeated contribution sections were moved out of manuscript sources; PDFs were rebuilt for the technical submission.
- Omitted administrative publication checklists: `docs/PUBLICATION_READINESS.md`, `docs/RELEASE_NOTES_v2.0.0.md`, `docs/qa_report.md`.
- Contribution disclosure, confirmation and licensing-audit records are supplied separately with the submission. Historical references still refer to the source repository.

## Before publishing or running

1. Create the new repository and upload this folder. This package has not been published.
2. In Colab set REPOSITORY_URL and CODE_REVISION to the new repository and an existing full commit SHA. The notebooks intentionally stop if these are blank.
3. Update live repository links and citation metadata once the destination is known. Keep historical source references and original run commit IDs intact.
4. Keep the original repository or a complete Git backup: historical commit IDs are not present in a fresh repository created from this folder.
5. Treat every new model execution as a new run. Do not replace historical raw outputs or claim that a rerun used the old commit.

The technical scripts and GPU experiments were not executed while assembling this package. Validation covers copied-file integrity and notebook JSON structure only.