# Privacy and data boundaries

The repository must contain source code, documentation, and synthetic or explicitly redistributable public benchmark fixtures only. Never commit a private genome, family pedigree, patient report, real sample identifier, Drive path, private configuration, notebook output, or genomic fingerprint.

The Colab runtime mounts Google Drive with permissions granted by the user. Data processed there is processed in Google's cloud environment, not entirely on the user's device. Review the notebook and selected source revision before mounting or executing. Do not share the notebook copy containing personal paths or outputs. Do not mount a Drive containing files you are not authorized to access.

The initial inventory reads files locally through the mounted filesystem. Reports are written to a user-selected private output directory separate from the inputs and repository; no code in the inventory submits genetic information to external annotation services. Relative filenames and file hashes in reports can be sensitive. Keep reports private and obtain appropriate consent before processing another person's data or sharing results.

A .gitignore is only a secondary safeguard: already-tracked data, unusual file extensions, notebooks, and reports may still expose sensitive information. Review all staged changes and strip notebook execution outputs before any public push. Never use a real genome as a CI test fixture.
