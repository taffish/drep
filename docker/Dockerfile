FROM python:3.11-slim-bookworm

ARG DREP_VERSION=3.4.2
ENV DEBIAN_FRONTEND=noninteractive
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PIP_NO_CACHE_DIR=1
ENV PYTHONNOUSERSITE=1
ENV MPLCONFIGDIR=/tmp/matplotlib

RUN set -eux; \
    for attempt in 1 2 3 4 5 6; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            bash \
            ca-certificates \
            curl \
            fastani \
            mash \
            mummer \
            prodigal; then \
        break; \
      fi; \
      if [ "$attempt" = "6" ]; then exit 1; fi; \
      apt-get clean; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    python -m pip install --upgrade pip setuptools wheel; \
    python -m pip install --only-binary=:all: \
      "numpy==1.26.4" \
      "pandas==1.5.3" \
      "scipy==1.11.4" \
      "scikit-learn==1.3.2" \
      "matplotlib==3.8.4" \
      "seaborn==0.13.2" \
      "biopython==1.85" \
      "networkx==3.2.1" \
      "tqdm==4.66.4" \
      "pytest==8.2.2"; \
    python -m pip install "drep==${DREP_VERSION}"; \
    python -m pip check

RUN set -eux; \
    test "$(python -c 'import importlib.metadata; print(importlib.metadata.version("drep"))')" = "${DREP_VERSION}"; \
    test "$(python -c 'from pathlib import Path; import drep; print((Path(drep.__file__).parent / "VERSION").read_text().strip())')" = "${DREP_VERSION}"; \
    dRep -h 2>&1 | grep -F "dRep v${DREP_VERSION}" >/dev/null; \
    dRep compare -h 2>&1 | grep -F "usage: dRep compare" >/dev/null; \
    dRep dereplicate -h 2>&1 | grep -F "usage: dRep dereplicate" >/dev/null; \
    command -v dRep >/dev/null; \
    command -v parse_stb.py >/dev/null; \
    command -v ScaffoldLevel_dRep.py >/dev/null; \
    command -v mash >/dev/null; \
    command -v nucmer >/dev/null; \
    command -v delta-filter >/dev/null; \
    command -v show-coords >/dev/null; \
    command -v fastANI >/dev/null; \
    command -v prodigal >/dev/null; \
    dRep check_dependencies >/tmp/drep-dependencies.log 2>&1 || true; \
    grep -E 'mash.*all good' /tmp/drep-dependencies.log >/dev/null; \
    grep -E 'nucmer.*all good' /tmp/drep-dependencies.log >/dev/null; \
    grep -E 'fastANI.*all good' /tmp/drep-dependencies.log >/dev/null; \
    grep -E 'prodigal.*all good' /tmp/drep-dependencies.log >/dev/null; \
    rm -f /tmp/drep-dependencies.log

RUN set -eux; \
    mkdir -p /tmp/drep-check; \
    cd /tmp/drep-check; \
    python -c 'from pathlib import Path; import random; random.seed(1); dna="ACGT"; seq="".join(random.choice(dna) for _ in range(60000)); seq2=list(seq); [seq2.__setitem__(i, dna[(dna.index(seq2[i])+1)%4]) for i in range(0, 60000, 1000)]; Path("genome_a.fa").write_text(">genome_a\n"+seq+"\n"); Path("genome_b.fa").write_text(">genome_b\n"+"".join(seq2)+"\n")'; \
    if ! dRep compare compare_out -g genome_a.fa genome_b.fa -p 1 --S_algorithm ANImf >/tmp/drep-compare.log 2>&1; then \
      cat /tmp/drep-compare.log; \
      exit 1; \
    fi; \
    test -s compare_out/data_tables/Bdb.csv; \
    test -s compare_out/data_tables/Mdb.csv; \
    test -s compare_out/data_tables/Ndb.csv; \
    if ! dRep dereplicate derep_out -g genome_a.fa genome_b.fa -p 1 --ignoreGenomeQuality >/tmp/drep-dereplicate.log 2>&1; then \
      cat /tmp/drep-dereplicate.log; \
      exit 1; \
    fi; \
    test -s derep_out/data_tables/Wdb.csv; \
    test -d derep_out/dereplicated_genomes; \
    rm -rf /tmp/drep-check /tmp/drep-compare.log /tmp/drep-dereplicate.log

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=drep
