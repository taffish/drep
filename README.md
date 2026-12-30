# dRep

dRep compares microbial genomes and selects representatives to produce a nonredundant genome set.

> If you use TAFFISH in your research, please [cite the TAFFISH paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `drep` · `4.0.7-r1` · [Upstream](https://drep.readthedocs.io/) · [TAFFISH Hub](https://taffish.github.io/en/apps/drep/4.0.7-r1/)

**[Installation](#installation) · [Data and Databases](#data-and-databases) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

dRep 4.0.7 defaults to `dRep` for genome comparison and dereplication.

- `parse_stb.py` handles scaffold-to-bin assignments. Bundled comparison tools include `skani`, `mash` and `fastANI`. The gANI and goANI methods need additional software.
- Quality-based selection needs complete external quality tables. Incomplete tables can trigger a call to CheckM. CheckM and its database are absent, and this failure can still produce a zero exit status.
- **Do not use** `ScaffoldLevel_dRep.py`. This bundled script skips the first sequence line of each record when counting bases, which can invalidate coverage estimates.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install drep 4.0.7-r1
```

## Data and Databases

<details>
<summary>Resources, Databases, and Platform</summary>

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

#### Backend Usage and Capability Matrix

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

</details>

## Quick Start

Put one genome per `.fa` file in `genomes/`, with unique names and no spaces. Use a new `out-compare/` path to avoid cached comparisons.

```sh
taf-drep-v4.0.7-r1 dRep compare out-compare -g genomes/*.fa -p 8
```

Inspect `out-compare/data_tables/Cdb.csv` for cluster assignments and `out-compare/data_tables/Ndb.csv` for secondary comparisons.

## Usage

### Known Upstream Defect: Scaffold Helper

**Do not use the bundled `ScaffoldLevel_dRep.py` for scaffold analysis.** The
original 4.0.7 script skips each FASTA record's first sequence line when counting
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

#### Command Mode and Help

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

### TAFFISH help

```sh
taf-drep-v4.0.7-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/drep/4.0.7-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

### Inputs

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

#### Bad inputs and filename handling

Since 4.0.4, a genome that skani cannot read is reported as missing from the
primary or secondary results. Upstream can **continue** and give it its own
cluster; this is not evidence of a genuine distinct genome. Inspect error logs
and repair input FASTA before interpreting clusters or representatives. An
all-unreadable multi-genome primary input set fails without a cluster table.
A singleton skips comparison upstream, so it cannot validate FASTA readability.
Leading comments
are ignored by the main length/N50 parser, but are not a guarantee that every
external comparison tool accepts a given FASTA.

Version 4.0.5 passes external commands as argument lists and supplies neutral
hardlinks/copies to ANImf's MUMmer invocation. This fixes upstream shell handling
of genome filenames; it does not promise every legacy helper accepts arbitrary
working-directory names. Prefer simple paths. TAFFISH command mode joins shell
text. For a simple filename containing only spaces, pass literal shell quoting
through the wrapper, for example:

```sh
taf-drep dRep compare out-names -g a.fa "'bin two.fa'" \
  --primary_algorithm MASH --S_algorithm ANImf -p 1
```

For names containing shell syntax (dollar signs, backticks, semicolons or quotes),
use upstream's path-list input instead. A plain UTF-8 `genomes.txt` contains one
container-visible genome path per line, with no shell quotes. Keep the list's
own name and work/output directories simple:

```sh
taf-drep dRep compare out-list -g genomes.txt \
  --primary_algorithm MASH --S_algorithm ANImf -p 1
```

TAFFISH 0.12 command mode can emit an unquoted heredoc for complex commands;
inner single quotes do not prevent host-side command substitution in that form.
Do not interpolate untrusted names or shell syntax into CLI command strings,
including through host wildcard expansion. The path-list route keeps names as
data and is tested through the real wrapper. Paths containing newlines or
leading/trailing whitespace cannot be represented by upstream's line/strip
parser; use ordinary filenames instead. Use a fresh output directory; inputs
and shared quality tables must remain read-only.

### Output Notes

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
For legible plot labels, use short ASCII filenames. The bundled plotting font
can render Chinese characters as empty boxes even when the file list is read
correctly. Check `data_tables/Cdb.csv` for the original genome names.

Reusing an output directory can reuse old databases/parameters. Choose a new
directory when changing the analysis; archive inputs, options and quality
provenance with your results. This is upstream work-directory behavior, not a
TAFFISH resume contract.

## Technical Details

Release: [v4.0.7-r1](https://github.com/taffish/drep/tree/v4.0.7-r1) · [Package manifest](https://github.com/taffish/drep/blob/43fcf802a62e01987658fdf19155474f3d7e03e2/taffish.toml) · Image: `ghcr.io/taffish/drep:4.0.7-r1`

<details>
<summary>Package overview</summary>

`drep` packages dRep **4.0.7-r1** for TAFFISH, for comparing and de-replicating microbial genomes and metagenome-assembled genomes (MAGs).

</details>

<details>
<summary>Package Identity</summary>

- Command: `taf-drep`; kind: tool; packaging license: Apache-2.0.
- Image: `ghcr.io/taffish/drep:4.0.7-r1`.
- Native platforms: `linux/amd64`, `linux/arm64`.
- Upstream: [dRep v4.0.7](https://github.com/MrOlm/drep/releases/tag/v4.0.7), MIT;
  tag commit `0313a8f6a097ade6873206f19cc41c6e2ff570c7`.

</details>

<details>
<summary>What This App Packages</summary>

The wrapper is deliberately two lines: the standard container tag and upstream
`dRep` with unchanged arguments. No replacement algorithm or upstream patches
are applied. Automatic command mode also exposes the upstream scripts
`parse_stb.py` and `ScaffoldLevel_dRep.py`.

The image includes skani 0.3.2 (the v4 default), Mash, MUMmer 3
(`nucmer`, `delta-filter`, `show-coords`), fastANI and Prodigal.
It includes Python's numerical, statistical and PDF-plotting dependencies.
Rust and compiler caches are confined to the skani builder stage.

</details>

<details>
<summary>Scope</summary>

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

</details>

<details>
<summary>Version 4 Migration and Boundaries</summary>

Version 4.0.7 optimizes generation of the representative summary table
`data_tables/Widb.csv` without changing its output contract. This packaging
does not claim a production performance benchmark.

Since 4.0.6, zero-valued quality thresholds are honored: `-con 0` keeps only genomes
with zero contamination; `-comp 0` applies the threshold and excludes blank
completeness values. Neither flag means "disable quality filtering"; only use
`--ignoreGenomeQuality` when you deliberately want to bypass quality filtering
and scoring. Re-run into a fresh output directory to avoid old cached results.

Read the [fixed-tag changelog](https://github.com/MrOlm/drep/blob/v4.0.7/CHANGELOG.md)
before comparing results against older analyses:

- Both clustering stages now default to skani; primary linkage defaults to
  single, while secondary linkage remains average.
- Under skani, Mdb is sparse, with self-comparison rows since 4.0.4. Missing
  pairwise rows are not zero-ANI measurements. Use Bdb/Cdb as the input inventory.
- skani aligned coverage now uses 0–1 fractions. This corrects a results-affecting
  upstream bug, so older skani results can differ.
- `--low_ram_primary_clustering` was removed; union-find handles single linkage.
- `--primary_algorithm MASH --primary_clusterAlg average --S_algorithm fastANI`
  selects the earlier defaults, but is not a guarantee of old-version equality.
- `cov_thresh` filters pairs, not every pair within a final cluster. Average
  linkage can still connect a low-coverage pair through mutual neighbours.
  Upstream documents this long-standing limitation; this package does not
  silently modify the scientific algorithm.

</details>

<details>
<summary>Reproducibility and Container Size</summary>

The official wheel SHA256 is
`2f27c40ea40a212cda0a4079ffe74b58334df967042a667561c26f9e1d19085a`.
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

Final native image sizes are 594,913,306 bytes on ARM64 and 581,728,768 bytes
on amd64 (uncompressed engine sizes); the amd64 SIF is 171,274,240 bytes.
Each native image is 10,107 bytes larger than the measured 4.0.6-r1 image;
there is no material size regression. Installed-package and layer profiles
were checked. Required numerical libraries, PDF fonts and license notices
are retained; no runtime dependency was removed merely to reduce size.

</details>

<details>
<summary>Testing</summary>

Build-time gates check exact identity, imports/tiny native calculations, help
and packaged dependencies. Complete clustering and PDFs are runtime-only.
The manifest covers skani, Mash+ANImf/ANIn/fastANI, supplied native/CheckM1/CheckM2
quality tables, explicit bypass, representative identity, gzip/STB, bidirectional
coverage, missing quality, literal filenames, unreadable-input diagnostics and
zero-valued quality thresholds (including blank completeness and explicit bypass),
and representative summaries with sparse/blank comparisons and optional metadata.
The retained scaffold defect has a separate expected-failure reproduction,
never counted as successful scaffold functionality.

Native ARM64 Docker/Podman and xjp amd64 Docker/Podman/Apptainer validation
passed for this candidate: 315 exact checks and 100 real-wrapper checks,
including ordinary-user read-only runs, input integrity, output ownership,
representative summaries and permission-tree checks. The five summary fixtures
also produce byte-identical CSV output under the old and new implementations.
Seven final-wrapper PDFs (13 pages) were rendered and visually checked.
The wrapper checks include five expected-failure reproductions of the retained
scaffold defect; these are boundary checks, not scaffold functionality acceptance.
Synthetic fixtures are packaging tests, not production scientific validation.
Publication remains manual; inspect Action/Index after publication and use a
new immutable successor for any app regression.

</details>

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

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: MIT.

TAFFISH packaging is Apache-2.0; upstream dRep is MIT. skani retains its upstream
MIT license, also declaring MIT OR Apache-2.0 in Cargo metadata. Debian tools
and Python dependencies retain their own licenses/notices in the image; MUMmer,
Mash, fastANI and Prodigal are not relicensed by this wrapper.

The dRep 4.0.7 source and wheel declare MIT but do not include a separate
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

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
