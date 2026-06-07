# taf-drep

TAFFISH wrapper for dRep 3.4.2, a Python tool for comparing and
de-replicating microbial genomes and metagenome-assembled genomes (MAGs).

## Package Identity

- Package: `drep`
- Version: `3.4.2-r1`
- Command: `taf-drep`
- Image: `ghcr.io/taffish/drep:3.4.2-r1`
- Kind: `tool`
- Native platforms: `linux/amd64`, `linux/arm64`
- Upstream: [MrOlm/drep](https://github.com/MrOlm/drep)
- Upstream license: MIT

## Installation

```bash
taf install drep
```

You can also run the versioned wrapper produced by `taf publish` directly:

```bash
taf-drep --help
```

## Usage

dRep provides subcommands under the upstream `dRep` executable. In TAFFISH
command mode, call that executable explicitly:

```bash
taf-drep dRep -h
taf-drep dRep compare -h
taf-drep dRep dereplicate -h
taf-drep dRep check_dependencies
```

Compare a small genome set:

```bash
taf-drep dRep compare drep-compare -g genome1.fa genome2.fa -p 8
```

De-replicate genomes with a precomputed quality table:

```bash
taf-drep dRep dereplicate drep-derep -g genomes/*.fa -p 8 \
  --genomeInfo genome_quality.csv
```

If quality scoring is not part of the current run, use dRep's explicit bypass:

```bash
taf-drep dRep dereplicate drep-derep -g genomes/*.fa -p 8 \
  --ignoreGenomeQuality
```

## Included Dependencies

The image includes dRep 3.4.2 plus the common command-line tools needed for
its main comparison paths:

- Mash for primary clustering.
- MUMmer, including `nucmer`, `delta-filter`, and `show-coords`, for default
  ANIm/ANImf comparisons.
- fastANI for optional fastANI secondary comparisons.
- Prodigal for ORF-calling paths used by some optional workflows.

The image also exposes the upstream helper scripts installed by dRep, including
`parse_stb.py` and `ScaffoldLevel_dRep.py`, through normal TAFFISH command
mode.

## Boundaries

CheckM is not bundled. CheckM requires a separate database and can be expensive
to maintain inside a general dRep image. For reproducible TAFFISH workflows,
run genome quality assessment separately and pass the resulting table with
`--genomeInfo`, or use `--ignoreGenomeQuality` when that is scientifically
appropriate.

ANIcalculator/gANI and NSimScan/goANI are not bundled. The packaged paths are
the default MUMmer ANIm/ANImf workflow and the optional fastANI workflow.

Production dRep runs can be large. The TAFFISH smoke tests intentionally use
tiny synthetic genomes to verify version binding, dependency visibility,
default comparison, and quality-bypassed dereplication; they do not benchmark
large MAG catalogs or validate external quality assessment.

## Reproducibility Notes

- dRep is installed from PyPI as `drep==3.4.2`.
- Python dependencies are pinned to versions known to work with dRep 3.4.2.
- External tools are installed from Debian bookworm packages and checked during
  image build and smoke.
- The smoke suite checks the dRep runtime version, core help, dependency
  detection, a minimal `dRep compare` run, and a minimal `dRep dereplicate`
  run with `--ignoreGenomeQuality`.

## Upstream

- Homepage: <https://drep.readthedocs.io/>
- Source: <https://github.com/MrOlm/drep>
- Version page: <https://github.com/MrOlm/drep/releases/tag/v3.4.2>
- PyPI: <https://pypi.org/project/drep/3.4.2/>
- License: MIT
- Citation: Olm MR, Brown CT, Brooks B, Firek B, Baker R, Burstein D,
  Soenjoyo K, Thomas BC, Morowitz MJ, Banfield JF. 2017. dRep: a tool for
  fast and accurate genomic comparisons that enables improved genome recovery
  from metagenomes through de-replication. ISME Journal 11:2864-2868.
- DOI: <https://doi.org/10.1038/ismej.2017.126>
- PMID: 28742071
