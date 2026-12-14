taf-drep 4.0.7-r1

Purpose:
  Compare microbial genomes and select non-redundant representatives.

Usage:
  taf-drep dRep compare out-compare -g genomes/*.fa -p 8
  taf-drep dRep dereplicate out-derep -g genomes/*.fa -p 8 \
    --genomeInfo genome_quality.csv
  taf-drep -- -h

Inputs:
  One FASTA file per genome, with unique filenames; avoid spaces in paths.
  Quality CSV/TSV: genome, completeness, contamination (percent, 0-100).
  Raw CheckM1 --tab_table and CheckM2 quality_report.tsv are also accepted.
  Provide a quality row for EVERY genome; partial tables try to invoke CheckM.
  CheckM and its database are not included. Prepare quality separately.
  Missing CheckM may exit 0 after an error: check logs AND representative output.
  Unreadable skani inputs can log an error yet continue in their own cluster.
  Repair bad inputs before interpreting clusters; an exit of 0 is not enough.
  Use a fresh writable output directory to avoid reusing upstream cached results.

Common tasks:
  taf-drep dRep compare out-animf -g genomes/*.fa --S_algorithm ANImf -p 8
  taf-drep dRep dereplicate out-plasmid -g plasmids/*.fa -l 1000 -p 8 \
    --ignoreGenomeQuality --primary_skani_min_af_both --skani_extra=--small-genomes
  taf-drep parse_stb.py --reverse -f genomes/*.fa -o genomes.stb

Common options:
  -p threads; -l minimum length; -pa primary ANI; -sa secondary ANI.
  -comp minimum completeness; -con maximum contamination.
  -con 0 requires zero contamination; -comp 0 still rejects blank completeness.
  --primary_algorithm skani or MASH; --S_algorithm skani, ANImf, ANIn, fastANI.
  --primary_skani_min_af_both requires coverage in BOTH directions at primary.
  --ignoreGenomeQuality disables quality filtering/scoring; use deliberately.
  It does not estimate quality or reproduce quality-selected representatives.

Key outputs:
  data_tables/Cdb.csv: cluster assignments; Wdb.csv: selected representatives.
  data_tables/Widb.csv: representative quality and within-cluster ANI summary.
  dereplicated_genomes/: representative FASTAs; figures/: PDF plots.
  log/ and data/: logs, intermediates and reusable work-directory caches.

Backend use:
  Inputs under the current directory need no extra mount:
  Docker:    TAFFISH_CONTAINER_BACKEND=docker taf-drep dRep compare out-d \
               -g genomes/*.fa -p 1
  Podman:    TAFFISH_CONTAINER_BACKEND=podman taf-drep dRep compare out-p \
               -g genomes/*.fa -p 1
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer taf-drep dRep compare out-a \
               -g genomes/*.fa -p 1
  Apptainer requires Linux and a matching-architecture image.

Read-only shared inputs (optional; use the line for your backend):
  export TAFFISH_DOCKER_RUN_ARGS='-v /srv/drep/project-v1:/inputs:ro'
  export TAFFISH_PODMAN_RUN_ARGS='-v /srv/drep/project-v1:/inputs:ro'
  export TAFFISH_APPTAINER_RUN_ARGS='--bind /srv/drep/project-v1:/inputs:ro'
  taf-drep dRep dereplicate out-shared -g /inputs/a.fa /inputs/b.fa \
    --genomeInfo /inputs/quality.csv -p 1
  A data owner can prepare these project inputs once; users need read access.
  Output remains in your writable current directory, not the shared input tree.

Immediate warnings:
  ScaffoldLevel_dRep.py is retained UNMODIFIED but has a known upstream bug:
  it drops each FASTA record's first sequence line when calculating length.
  This can cause division by zero or incorrect coverage. Do not use it for
  scaffold analysis; use a separately validated tool/version for that task.
  The main dRep compare/dereplicate workflows use a different length routine.
  v4 defaults to skani and sparse Mdb tables; results can differ from v3.
  gANI/goANI dependencies are not bundled; choose one of the methods above.
  Use explicit "taf-drep dRep SUBCOMMAND", not "taf-drep SUBCOMMAND".
  Command mode joins shell text. For spaces use nested quotes: "'bin two.fa'".
  Shell-special genome names: use -g genomes.txt, one container path per line.
  Do not put shell syntax into CLI names/globs; inner quotes alone are unsafe.

More help:
  taf-drep dRep dereplicate -h
  taf-drep dRep check_dependencies
  https://github.com/taffish/drep
  https://drep.readthedocs.io/

Wrapper options:
  taf-drep --help       Show this help.
  taf-drep --version    Show wrapper version (upstream version is in dRep -h).
  taf-drep --compile    Print generated shell.
