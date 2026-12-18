# Genomic Foundation Launcher

A research-only, Drive-first foundation for examining user-authorized personal genomic data with reproducible, reviewable methods.

**Development preview.** This initial scaffold implements input discovery, optional streaming SHA-256 fingerprints, and a private inventory report. It does not perform sequence alignment, variant calling, annotation, clinical interpretation, or BAM coverage QC yet.

## Design

- GitHub contains public source code, documentation, and synthetic tests only.
- Google Drive holds private input files and generated inventories; the notebook mounts the user's Drive only after authorization.
- Original genomic files are opened read-only, never copied to the repository.
- SHA-256 fingerprints establish local file identity, not provider authenticity or clinical validity.
- Reports may contain sensitive paths, filenames, and fingerprints. Keep them private.

## Getting started

1. Review the code and [privacy guidance](PRIVACY.md).
2. Open `notebooks/Genomic_Foundation_Launcher.ipynb` in Google Colab from a reviewed Git commit.
3. Follow the cells to authorize Google Drive, choose a private data directory, and select the exact reviewed source commit.
4. Run discovery. Enable full hashing only when you can allow enough time for a complete sequential read of each input.

The notebook can inspect files directly through the mounted Drive filesystem. Colab still runs on a cloud runtime, and access is subject to Google Drive and Colab permissions and resource limits. No raw-read analysis has been implemented, and mounted Drive is not a substitute for compute resources.

### Local developer quick start

Python 3.10 or later; the initial core has no third-party Python dependencies.

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m genomic_foundation.inventory --help
```

For a private directory outside the checkout:

```bash
PYTHONPATH=src python -m genomic_foundation.inventory \
  --input-dir /path/to/private/inputs --output-dir /path/to/private/reports
```

Add `--hash` to read and fingerprint the contents of discovered files. No hashing is done by default.

## Development roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md). The next milestone is a provider-independent BAM/BAI QC module, ported from prior prototypes and validated with synthetic and public benchmark data.

## License and status

License selection is pending the maintainer's decision. This preview does not grant an open-source redistribution license. It is not a medical device or clinical diagnostic service. Research outputs need appropriate validation; medical decisions require qualified clinical review.
