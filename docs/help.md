taf-drep 4.0.9-r1   Compare microbial genomes and select representatives.

Usage:
  taf-drep dRep compare out-compare -g genomes/*.fa -p 8
  taf-drep dRep dereplicate out-derep -g genomes/*.fa -p 8 \
    --genomeInfo genome_quality.csv
  taf-drep -- -h

Protect your files
  Keep inputs and backups outside each fresh, writable work directory.
  To save representatives, dRep dereplicate deletes and recreates the whole
  dereplicated_genomes/ tree. Unrelated nested files and inputs can vanish.
  Losing a selected input can break copying (exit 1). Losing an unselected
  input can go unnoticed (exit 0). Restore backups and use a new directory.
  Verify inputs and representative contents even if Wdb.csv exists.
Inputs and checks
  Use one FASTA per genome with unique filenames. Avoid spaces in paths.
  Quality CSV/TSV columns are genome, completeness and contamination (0-100%).
  Also accepted are CheckM1 --tab_table and CheckM2 quality_report.tsv.
  Cover every genome. Gaps can trigger CheckM (tool and database absent).
  Check logs and files even on exit 0. There may be no representatives.
  With --genomeInfo and default centrality weight 1, dereplicate can exit 1
  with tables but no winners. One genome after filtering (even one input)
  gave KeyError 'reference'. Zero gave IndexError. Check filters and Bdb/Cdb
  counts before a fresh run. Changing --centrality_weight changes scoring.
  Fix unreadable skani inputs even if they get their own cluster on exit 0.
  Reused work directories can give stale results or block compare -g.

Common tasks:
  taf-drep dRep compare out-animf -g genomes/*.fa --S_algorithm ANImf -p 8
  taf-drep dRep dereplicate out-plasmid -g plasmids/*.fa -l 1000 -p 8 \
    --ignoreGenomeQuality --primary_skani_min_af_both --skani_extra=--small-genomes
  taf-drep parse_stb.py --reverse -f genomes/*.fa -o genomes.stb
  taf-drep ScaffoldLevel_dRep.py -f a.fa b.fa -o out-scaffolds -p 1

Options and outputs
  -p threads, -l minimum length, -pa primary ANI, -sa secondary ANI.
  -comp minimum completeness, -con maximum contamination. At zero, -comp
  still rejects blank completeness and -con requires zero contamination.
  --primary_algorithm skani or MASH. --S_algorithm skani, ANImf, ANIn, fastANI.
  --primary_skani_min_af_both requires primary coverage in BOTH directions.
  --ignoreGenomeQuality skips quality filtering and quality-based scoring.
  It gives no quality estimate and can change selection.
  data_tables/ includes Cdb.csv clusters, Wdb.csv winners and Widb.csv winner
  quality and within-cluster ANI. Find FASTAs in dereplicated_genomes/.
  For old PDF labels or missing glyphs in figures/, check log/ and Cdb.csv.
  Cache files live in data/. v4 defaults to skani and sparse Mdb. Results
  can differ from v3. gANI/goANI tools are absent. Use the methods above.
Helper warnings
  ScaffoldLevel_dRep.py 4.0.9 fixes skipped first lines and inflated coverage.
  Use a fresh directory for -o/--outdir. The script can overwrite an input
  at <outdir>/dereplicated_scaffolds.fasta and exit 0 with no size change.
  Compare input hashes before and after. Restore changed files from backup.
  Use distinct FASTAs with unique IDs. A single file can duplicate records
  on exit 0. Without a final newline, the next retained header can join the
  preceding line on exit 0. Add missing newlines to copies and rerun in a
  new directory. Check line-start headers, IDs, counts and content in
  dereplicated_scaffolds.fasta against removals in DereplicationInfo.csv.
  parse_stb.py --reverse overwrites -o. A matching input can become a table
  or be emptied when no headers are found, even on exit 0. Extraction appends
  to bin files and can duplicate records in an input on exit 0. First check
  that -o and all <prefix>_<bin>.fa paths are new and separate from inputs.
  Use simple bin names and one FASTA for extraction. Multiple files can give
  no bins on exit 0. Missing -o can fail. Verify inputs and output counts.
Backends for files under the current directory
  Docker:    TAFFISH_CONTAINER_BACKEND=docker taf-drep dRep compare out-d \
               -g genomes/*.fa -p 1
  Podman:    TAFFISH_CONTAINER_BACKEND=podman taf-drep dRep compare out-p \
               -g genomes/*.fa -p 1
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer taf-drep dRep compare out-a \
               -g genomes/*.fa -p 1
  Apptainer requires Linux and a matching-architecture image.
Shared read-only inputs (choose the export for your backend)
  export TAFFISH_DOCKER_RUN_ARGS='-v /srv/drep/project-v1:/inputs:ro'
  export TAFFISH_PODMAN_RUN_ARGS='-v /srv/drep/project-v1:/inputs:ro'
  export TAFFISH_APPTAINER_RUN_ARGS='--bind /srv/drep/project-v1:/inputs:ro'
  taf-drep dRep dereplicate out-shared -g /inputs/a.fa /inputs/b.fa \
    --genomeInfo /inputs/quality.csv -p 1
  Ask the owner for read access. Outputs stay in your writable directory.
Command mode and help
  Name dRep before subcommands. Shell text is joined. Quote spaces as
  "'bin two.fa'". Keep shell syntax out of CLI names and globs even if quoted.
  Use -g genomes.txt with one container path per line for such names.
  taf-drep dRep dereplicate -h
  taf-drep dRep check_dependencies
  https://github.com/taffish/drep
  https://drep.readthedocs.io/
  taf-drep --help       Show this help.
  taf-drep --version    Show wrapper version (upstream version is in dRep -h).
  taf-drep --compile    Print generated shell.
