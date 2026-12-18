# Roadmap and acceptance gates

| Milestone | Scope | Acceptance |
|---|---|---|
| Foundation (current preview) | Drive-side file discovery, input inventory, streaming hashing and private reports | Synthetic unit tests, clean notebook outputs, privacy review |
| BAM QC | Read-only BAM/index validation and coverage summaries with explicit quality policies | Synthetic BAM edge cases, reference/contig tests, checkpoint regression |
| VCF and reference integrity | Assembly and sequence identity, normalization, index checks | Positive and negative cases, verified independent fixtures |
| FASTQ support | Pair identity, record validation, integrity and quality summaries | Synthetic pairs, truncation/mismatch tests, resource preflight |
| Reproducible variant analysis | Versioned annotation, locus evidence and uncertainty | Benchmark concordance and evidence traceability |
| Advanced reanalysis | Optional alignment and variant calling | Explicit reference, compute and storage requirements, benchmark results |

No milestone implies clinical certification. Benchmark data must have documented provenance, licensing, reference build, and version. Family analysis remains private and must not shape general-purpose validation criteria.

Architecture: a thin Colab launcher loads a reviewed source revision; analysis modules are independently testable, and user inputs and output manifests live outside the checkout.
