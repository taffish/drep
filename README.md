# taf-drep

`drep` packages dRep **4.0.3-r1** for TAFFISH, for comparing and de-replicating microbial genomes and metagenome-assembled genomes (MAGs).

## Package Identity

- Command: `taf-drep`; kind: tool; packaging license: Apache-2.0.
- Image: `ghcr.io/taffish/drep:4.0.3-r1`.
- Native platforms: `linux/amd64`, `linux/arm64`.
- Upstream: [dRep v4.0.3](https://github.com/MrOlm/drep/releases/tag/v4.0.3), MIT;
  tag commit `d2f68b9c961c96785fccc64b975462d4e4d562e5`.

## What This App Packages

The wrapper is deliberately two lines: the standard container tag and upstream
`dRep` with unchanged arguments. No replacement algorithm or upstream patches
are applied. Automatic command mode also exposes the upstream scripts
`parse_stb.py` and `ScaffoldLevel_dRep.py`.

The image includes skani 0.3.2 (the v4 default), Mash, MUMmer 3
(`nucmer`, `delta-filter`, `show-coords`), fastANI and Prodigal.
It includes Python's numerical, statistical and PDF-plotting dependencies.
Rust and compiler caches are confined to the skani builder stage.

## Scope

Supported paths are genome comparison; dereplication using a complete supplied
quality table or an explicit quality bypass; skani/Mash primary clustering;
skani/ANImf/ANIn/fastANI secondary comparisons; and parse_stb.py. The retained scaffold helper has the known defect below.

CheckM, its database, ANIcalculator/gANI, NSimScan/goANI and Centrifuge are not bundled.
`dRep check_dependencies` lists all upstream optional tools, so ERROR next to
one of these unbundled programs is expected. It is not permission to ignore an
error for a packaged tool. The retained legacy taxonomy Python API also needs
an external Centrifuge environment/database; it is not a supported CLI route
in this package. Choose a packaged ANI method and supply a complete
quality table, or perform the omitted workflow in its own environment.

The official tag's installation instructions, setup scripts, dependencies,
entry points and documentation were inspected. No optional desktop GUI, browser
service, GUI extra or recommended companion GUI is provided by dRep. Its
Matplotlib PDFs are static outputs, not a GUI/server. No GPU is required.

## Known Upstream Defect: Scaffold Helper

**Do not use the bundled `ScaffoldLevel_dRep.py` for scaffold analysis.** The
original 4.0.3 script skips each FASTA record's first sequence line when counting
length. A single-line record is counted as zero and can cause division by zero;
multiline/gzip records are undercounted, and coverage can exceed its correct
value. Rewrapping FASTA is not a reliable fix.

The maintainer explicitly selected original-upstream packaging for this release.
The script is retained, not patched, deleted, replaced by an older version or
wrapped to hide its failure. A separate expected-failure reproduction records
the defect; it is **not** a successful scaffold functional test. This known
auxiliary limitation does not mean the main `dRep compare` and `dereplicate`
paths use the defective parser: they use a separate length routine and are
validated independently. Use a separately validated tool/version for scaffold
analysis. This app is not a claim that every upstream operation is bug-free.

## Usage

Install the published app with `taf install drep`, then:

```sh
taf-drep dRep compare out-compare -g genomes/*.fa -p 8
taf-drep dRep dereplicate out-derep -g genomes/*.fa -p 8 \
  --genomeInfo genome_quality.csv
taf-drep dRep compare out-mummer -g genomes/*.fa -p 8 --S_algorithm ANImf
taf-drep parse_stb.py --reverse -f genomes/*.fa -o genomes.stb
```

Only bypass quality when justified for your scientific use case:

```sh
taf-drep dRep dereplicate out-no-quality -g genomes/*.fa -p 8 \
  --ignoreGenomeQuality
```

This disables quality filtering and quality-based scoring; it does not estimate
completeness/contamination or reproduce CheckM-selected representatives.

### Command Mode and Help

Use the explicit `taf-drep dRep subcommand ...` form. A bare
`taf-drep compare ...` can be interpreted as an executable named compare,
not the dRep subcommand. Wrapper and upstream help are separate:

```sh
taf-drep --help
taf-drep --version
taf-drep -- -h
taf-drep dRep dereplicate -h
taf-drep dRep check_dependencies
```

The upstream top-level help includes the runtime version. Do not assume dRep
implements the wrapper's `--version` option.

For plasmids, upstream 4.0.3 adds the opt-in bidirectional coverage gate:

```sh
taf-drep dRep dereplicate out-plasmid -g plasmids/*.fa -l 1000 -p 8 \
  --ignoreGenomeQuality --primary_skani_min_af_both --skani_extra=--small-genomes
```

Choose length, coverage and quality policy for your data. The primary coverage
value is a **percentage**; `--cov_thresh` is a **fraction**. Upstream recommends
the primary threshold be at most 100 × secondary coverage threshold when final
secondary clusters should be preserved. The new flag changes primary grouping;
it is not a blanket guarantee that arbitrary parameter combinations give
identical results.

## Inputs

| Input | Contract |
| --- | --- |
| Genome FASTA | One file per genome, unique basenames; use simple paths without whitespace. |
| Native quality CSV/TSV | `genome,completeness,contamination`; percentages are 0–100, not fractions. |
| Raw CheckM1 table | Tab-delimited `--tab_table` output, including Bin Id, Completeness, Contamination. |
| Raw CheckM2 table | `quality_report.tsv` with Name, Completeness, Contamination; General/Specific completeness fallback is also supported by upstream. |
| Output directory | Writable, preferably new for each input/parameter set. dRep can reuse cached work-directory results. |

The quality table must include **every** input genome. dRep restores a missing
filename extension only if the match is unique; ambiguous names need correction.
Missing quality rows can trigger upstream CheckM execution, which stops here
because CheckM is not installed. Upstream can exit **0** after reporting
`Cannot locate the program checkm`; require actual representative outputs and
review the log, not just the process status. This behavior is also unchanged.
Supplying a partial table is not an offline
quality-estimation strategy. CheckM2 is accepted as an input format, not invoked
as a substitute for CheckM1.

Common defaults: minimum length 50,000 bp; minimum completeness 75%; maximum
contamination 25%; primary ANI 0.9; secondary ANI 0.95. These are upstream
defaults, not universal biological recommendations. Set `-p` for available CPUs.

## Output Notes

- `data_tables/Bdb.csv`: retained input genomes and locations.
- `data_tables/Mdb.csv`: primary comparisons; sparse skani ANI/coverage in v4.
- `data_tables/Ndb.csv`: secondary comparisons; ANI and coverage fractions.
- `data_tables/Cdb.csv`: primary/secondary cluster assignment per genome.
- `data_tables/Wdb.csv`, `Widb.csv`: representatives and associated quality.
- `dereplicated_genomes/`: representative FASTAs for dereplicate runs.
- `figures/*.pdf`: static plots. Small/degenerate inputs may not yield all plots.
- `log/`, `data/`: diagnostics, intermediate files and clustering caches.

The unmodified upstream plotting code still uses legacy `MASH`/`ANIn` labels
in some primary/scatter plots, including runs using skani. Determine the actual
method from your command, logs and data tables, not those labels. Small synthetic
fixtures yield sparse plots; normalized score bars are not raw percentages.
The original plot layout/legends are retained, not redesigned by TAFFISH.

Reusing an output directory can reuse old databases/parameters. Choose a new
directory when changing the analysis; archive inputs, options and quality
provenance with your results. This is upstream work-directory behavior, not a
TAFFISH resume contract.

## Version 4 Migration and Boundaries

Read the [fixed-tag changelog](https://github.com/MrOlm/drep/blob/v4.0.3/CHANGELOG.md)
before comparing results against older analyses:

- Both clustering stages now default to skani; primary linkage defaults to
  single, while secondary linkage remains average.
- Under skani, Mdb is sparse: genomes without an above-screen comparison need
  not appear there. Use Bdb/Cdb, not Mdb, as the genome inventory.
- skani aligned coverage now uses 0–1 fractions. This corrects a results-affecting
  upstream bug, so older skani results can differ.
- `--low_ram_primary_clustering` was removed; union-find handles single linkage.
- `--primary_algorithm MASH --primary_clusterAlg average --S_algorithm fastANI`
  selects the earlier defaults, but is not a guarantee of old-version equality.
- `cov_thresh` filters pairs, not every pair within a final cluster. Average
  linkage can still connect a low-coverage pair through mutual neighbours.
  Upstream documents this long-standing limitation; this package does not
  silently modify the scientific algorithm.

## Resources, Databases, and Platform

The required runtime assets are packaged executables/libraries and small
Matplotlib font data. Genomes and completeness/contamination tables are explicit
project-specific inputs, not a universal downloadable database/model. Their
license, sensitivity, scientific meaning and provenance belong to the provider.

This candidate retains the separate-quality-assessment scope: no CheckM program
or reusable CheckM database is installed or automatically discovered/downloaded.
The smallest CheckM database release is a separate reusable external resource,
not a project table; integrating that path would require its own pinned resource
identity, validated downloader and personal/site-wide sharing contract. It is
not claimed as implemented here. For the currently packaged complete-table
route, resource auto-install, catalog selection and discovery/disable controls
are N/A because there is no remote resource to resolve; explicit paths are the
interface. Do not confuse this boundary with lack of a test runner.

A data owner can prepare a versioned shared project input tree once, for example
`/srv/drep/project-v1`, including genomes, a complete quality table and checksums.
Ordinary users need directory traversal and file read permission, not write
permission. Preserve provider access controls; do not make sensitive data public.
No root setup is performed by this app. A personal input directory works the
same way. There is no automatic mount/discovery of arbitrary host data.

### Backend Usage and Capability Matrix

For inputs/output under the current directory, the commands above are
backend-neutral. Select `TAFFISH_CONTAINER_BACKEND=docker`, `podman` or `apptainer`.
The optional shared-input bind is backend-specific:

| Capability | Docker | Podman | Apptainer |
| --- | --- | --- | --- |
| Shared input, read-only | `TAFFISH_DOCKER_RUN_ARGS='-v /srv/drep/project-v1:/inputs:ro'` | `TAFFISH_PODMAN_RUN_ARGS='-v /srv/drep/project-v1:/inputs:ro'` | `TAFFISH_APPTAINER_RUN_ARGS='--bind /srv/drep/project-v1:/inputs:ro'` |
| Output | Wrapper's writable current-directory bind | Same | Same |
| Platform | Native amd64/arm64 Linux container | Native amd64/arm64 Linux container | Linux, matching-architecture SIF |
| Network for analysis | Not required with complete inputs | Same | Same |
| GPU / GUI service | N/A: CPU command-line tool | Same | Same |

For example, after setting the relevant site bind:

```sh
TAFFISH_CONTAINER_BACKEND=apptainer taf-drep dRep dereplicate out-shared \
  -g /inputs/a.fa /inputs/b.fa --genomeInfo /inputs/quality.csv -p 1
```

Replace the backend name to use Docker or Podman. These are optional site/input
policies, not missing app-intrinsic options. Shared inputs remain read-only;
intermediates, logs and outputs must go to the user's writable work directory.
Matplotlib uses its ordinary writable cache or a private temporary fallback;
the smoke helper explicitly uses a unique per-test temporary config directory.
The installation tree is immutable and Python bytecode writes are disabled.

## Troubleshooting

- Missing CheckM: complete the quality table for every genome or choose the
  explicit bypass only when scientifically appropriate.
- No genomes after filtering: inspect length/quality units and thresholds.
- Reused/stale results: choose a fresh work directory and preserve old results.
- Absent optional ANI tool: choose skani, ANImf/ANIn or fastANI.
- Space/permission errors: check writable output and temporary space; never
  grant write access to an installed SIF or shared input tree.
- Small skani/fastANI inputs: use sufficiently long realistic genomes. The
  packaging smoke uses synthetic 200-kbp fixtures, not a performance benchmark.

## Reproducibility and Container Size

The official wheel SHA256 is
`963c60f844a6a0e57096342ec31c1c7f885ed3067a7aa8794f8f0b154124a90f`.
All installed dRep modules, package metadata and script bodies are checked
against that wheel. Only pip's standard shebang normalization is allowed.
`/usr/share/drep/upstream.json` records those hashes. No upstream source is
patched, including the defective scaffold helper.

skani 0.3.2 is compiled from its fixed official source SHA256
`5cae2fc3b8c57881fd9d3494c372eb8c8703eb69900513bfaef01f8892c55ae0`.
Native compilation does not use `target-cpu=native`. Compiler/source/cache
stay in a separate builder stage; the skani license, Cargo lock, dependency
metadata and original third-party notices remain in the final image.
For crates that omit a standalone license, fixed upstream repository texts and
original source copyright notices are retained in `skani-notice-supplement`.
The image records normal dependency coverage and per-file checksums; the
collection script identifies the exact sources and shared-project providers.
Python direct/transitive requirements are pinned; installed Python and Debian
inventories are retained under `/usr/share/drep`. Pip/apt caches, Python build
headers and generated bytecode are removed in the installation layer, while
runtime libraries, fonts, metadata and notices are retained.

Final native image profiles (uncompressed `docker image inspect` size):

| Platform | Image ID prefix | Size |
| --- | --- | --- |
| linux/amd64 | `b05129973168` | 580,399,287 bytes (553.5 MiB) |
| linux/arm64 | `d8fcd79f96c0` | 593,583,833 bytes (566.1 MiB) |

Most remaining space is the Python scientific/PDF runtime (394/382 MiB for
amd64/arm64), native runtime libraries and fonts. No compiler, Rust source,
pip cache or Python development headers remain in the final stage. Notices
cover 28 Python distributions, 131 Debian packages and 147 normal Rust
dependencies on each platform, including 23 supplement files.

## Testing

Build-time checks cover exact identity, imports/tiny native calculations, core
help and dependency visibility. Complete clustering and PDF rendering are
runtime-only. Each manifest command runs in a fresh offline container:
default skani, Mash+ANImf/ANIn/fastANI, complete CSV/raw CheckM1/raw CheckM2
quality input, explicit bypass, representative FASTA identity, PDFs, gzip/STB,
the 4.0.3 bidirectional primary-coverage flag and missing-quality failure.

The scaffold expected-failure test is deliberately separate from the manifest's
supported main-path tests. Original-byte verification includes that script, so
a silent fix or replacement cannot be mistaken for unmodified upstream.

Both native builds use the canonical Action's app-root context and
`docker/Dockerfile`. Current-candidate runtime evidence:

| Native platform | Backend | Exact probes | Real generated wrapper |
| --- | --- | --- | --- |
| amd64 | Docker | 31 normal + 31 read-only | 15 checks passed |
| amd64 | Podman | 31 normal + 31 read-only | 15 checks passed |
| amd64 | Apptainer | 31 on the actual read-only SIF | 15 checks passed |
| arm64 | Docker | 31 normal + 31 read-only | Not separately validated to completion; host service failure |
| arm64 | Podman | 31 normal + 31 read-only | 15 checks passed |
| arm64 | Apptainer | Not separately validated | Not separately validated |

The totals are 279 exact probes and 60 completed wrapper checks, including
expected negative cases. Nine separate scaffold-defect reproductions are not
functional passes. Wrapper tests cover actual read-only shared inputs, input
hash preservation, ordinary-user persistent output, command mode, pipe and
quoted helper output paths. Additional tests cover the main workflow's FASTA
length/N50 routines, real Prodigal execution, documented plasmid options,
dynamic libraries, diagnostic propagation and corrupt identity manifests.

The arm64 Docker wrapper attempt was interrupted twice by Docker Desktop's
filesystem event service (`injecting event blocked for 60s` / engine EOF),
including after an authorized restart. It is not counted as a successful
combination. Use the validated arm64 Podman path or native amd64 Docker as an
alternative. Native-platform and backend gates are independently covered;
this thin CLI has no architecture-specific mount/device/service coupling.
No backend exception is requested or implied. Observe the canonical native
Action and Index after manual publication; actual app regressions require a
new immutable release, not replacement of this release.

Synthetic fixtures verify packaging/runtime functionality, not production MAG
catalog accuracy, full CheckM resource compatibility, performance or a new
scientific result.

## License and Citation

TAFFISH packaging is Apache-2.0; upstream dRep is MIT. skani retains its upstream
MIT license, also declaring MIT OR Apache-2.0 in Cargo metadata. Debian tools
and Python dependencies retain their own licenses/notices in the image; MUMmer,
Mash, fastANI and Prodigal are not relicensed by this wrapper.

The dRep 4.0.3 source and wheel declare MIT but do not include a separate
LICENSE/COPYING file. The original setup.py license declaration is retained at
`/usr/share/drep/upstream-setup.py`, with the untouched installed METADATA and
upstream source notices. No invented copyright attribution or replacement
"upstream license" text is supplied. Python wheel notices and Debian copyright
files retain their upstream terms.

Cite Olm et al. (2017), *dRep: a tool for fast and accurate genomic comparisons
that enables improved genome recovery from metagenomes through de-replication*,
ISME Journal 11:2864–2868. [DOI](https://doi.org/10.1038/ismej.2017.126),
PMID 28742071. Cite the ANI tools and quality-estimation tools used in your
analysis separately.
