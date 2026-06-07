taf-drep 3.4.2-r1

TAFFISH wrapper for dRep, a tool for comparing and de-replicating microbial
genomes and metagenome-assembled genomes.

Common use:
  taf-drep -- --help
  taf-drep dRep -h
  taf-drep dRep compare -h
  taf-drep dRep dereplicate -h
  taf-drep dRep check_dependencies

Compare genomes:
  taf-drep dRep compare drep-compare -g genome1.fa genome2.fa -p 8

De-replicate genomes:
  taf-drep dRep dereplicate drep-derep -g genomes/*.fa -p 8 \
    --genomeInfo genome_quality.csv

If you do not want dRep to use genome quality scoring:
  taf-drep dRep dereplicate drep-derep -g genomes/*.fa -p 8 \
    --ignoreGenomeQuality

TAF app options:
  -h, --help       Show this help text
  -v, --version    Show package and command version
  --compile        Print generated shell code instead of running it
  --               Stop parsing TAFFISH wrapper options

Command-mode notes:
  dRep has subcommands such as compare and dereplicate. Because this is a
  TAFFISH tool app with command mode enabled, run the upstream command name
  explicitly:
    taf-drep dRep compare ...
    taf-drep dRep dereplicate ...

Included runtime tools:
  - dRep 3.4.2
  - Mash for primary clustering
  - MUMmer nucmer/delta-filter/show-coords for default ANIm/ANImf comparisons
  - fastANI for optional fastANI secondary comparisons
  - Prodigal for ORF-calling paths used by some optional workflows

Boundaries:
  - CheckM is not bundled. It requires its own database and is often better run
    as a separate quality-control step; pass the resulting quality table with
    --genomeInfo, or use --ignoreGenomeQuality when appropriate.
  - ANIcalculator/gANI and NSimScan/goANI are not bundled. Use the default
    ANImf/ANIn paths or fastANI in this app.
  - dRep can process many genomes, but smoke tests use tiny synthetic genomes
    only to verify the container, dependencies, and minimal workflow paths.
  - Production genome files and quality tables should be supplied by the user.

Container:
  image: ghcr.io/taffish/drep:3.4.2-r1
  supported backends: apptainer, podman, docker
  supported native platforms: linux/amd64, linux/arm64

Upstream:
  project: dRep
  homepage: https://drep.readthedocs.io/
  source:   https://github.com/MrOlm/drep
  version:  v3.4.2
  package:  pypi://drep==3.4.2
  license: MIT
  citation: Olm et al. 2017, ISME Journal
  doi: 10.1038/ismej.2017.126
