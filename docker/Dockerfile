FROM rust:1.87.0-slim-bookworm@sha256:437507c3e719e4f968033b88d851ffa9f5aceeb2dcc2482cc6cb7647811a55eb AS skani-builder
# 构建来源维护：两个 FROM 的 digest 固定各自镜像身份，不保证远端长期保留；拉取失败勿改用浮动 tag。
# 以下恢复说明不提供材料备份；实际材料变更须在候选中重验，已发布身份通过后继 release 修复。

ARG SKANI_VERSION=0.3.2
ARG SKANI_SHA256=5cae2fc3b8c57881fd9d3494c372eb8c8703eb69900513bfaef01f8892c55ae0
# APT 包仍取自活动 Debian 仓库；digest 不锁定安装闭包，404/缺包先核对索引、分支与包身份。
# skani 的 tag 归档由 SHA256 检查字节；失败先排除网络/错误页/截断，再核对官方 tag 对应源码。
# 恢复旧材料须匹配原哈希；换源或采用新材料前核实身份与兼容性，不能直接重算哈希来放行。
RUN set -eux; \
    apt-get -o Acquire::Retries=3 update; \
    apt-get -o Acquire::Retries=3 install -y --no-install-recommends ca-certificates curl git build-essential; \
    curl -fL --retry 5 -o /tmp/skani.tar.gz "https://github.com/bluenote-1577/skani/archive/refs/tags/v${SKANI_VERSION}.tar.gz"; \
    echo "${SKANI_SHA256}  /tmp/skani.tar.gz" | sha256sum -c -; \
    mkdir /src; tar -xzf /tmp/skani.tar.gz --strip-components=1 -C /src
WORKDIR /src
# 原生编译但不启用 target-cpu=native，避免把 runner 特有指令写进镜像。
# Cargo.lock 与 --locked 固定依赖解析，但仍依赖 registry/git 下载，不等于离线材料已齐备。
# 缺依赖时先按 lock 中的版本、来源及已有 checksum 查找可信材料，不删除 --locked 或盲目重生 lock。
RUN cargo build --locked --release --bin skani && strip target/release/skani
RUN set -eux; \
    cargo metadata --locked --format-version 1 > /src/dependencies.json; \
    mkdir -p /src/notices /usr/local/cargo/registry/src /usr/local/cargo/git/checkouts; \
    find /usr/local/cargo/registry/src /usr/local/cargo/git/checkouts -type f \
      \( -iname '*license*' -o -iname '*copying*' -o -iname '*notice*' -o -iname '*copyright*' \) \
      -exec cp --parents '{}' /src/notices/ \;
COPY docker/collect-skani-notices.sh /src/collect-skani-notices.sh
# 此本地 helper 还联网获取三份固定 commit + SHA256 的许可原文；失败须核对对应 crate/来源，不能跳过 notice。
RUN sh /src/collect-skani-notices.sh

FROM python:3.11-slim-bookworm@sha256:2333bd330d12de02514770b3585cad313644316047cdee24a7acfdece6de6efb

ARG DREP_VERSION=4.0.5
ARG DREP_SHA256=6ab8fee0aeed3ff9c9c01c1097cd624b75971d6115520c3ed9456f64f17d8b63
ENV DEBIAN_FRONTEND=noninteractive \
    PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_CACHE_DIR=1 \
    PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg \
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
    TAFFISH_ENV=TAFFISH TAFFISH_NAME=drep
# 此处 fastani/mash/mummer/prodigal 等按活动 APT 仓库解析；新安装结果可能不同于旧镜像。
# debian-packages.txt 是事后清单而非锁文件；若需更换依赖，复核工具接口和真实聚类/绘图路径。
RUN set -eux; \
    apt-get -o Acquire::Retries=3 update; \
    apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
        bash ca-certificates curl fastani mash mummer prodigal; \
    apt-get clean; rm -rf /var/lib/apt/lists/*
COPY --from=skani-builder /src/target/release/skani /usr/local/bin/skani
COPY --from=skani-builder /src/LICENSE /usr/share/drep/skani-LICENSE
COPY --from=skani-builder /src/Cargo.lock /usr/share/drep/skani-Cargo.lock
COPY --from=skani-builder /src/dependencies.json /usr/share/drep/skani-dependencies.json
COPY --from=skani-builder /src/notices/ /usr/share/drep/skani-third-party-notices/
COPY --from=skani-builder /src/notice-supplement/ /usr/share/drep/skani-notice-supplement/
COPY --from=skani-builder /src/notice-supplement.sha256 /usr/share/drep/skani-notice-supplement.sha256
COPY --from=skani-builder /src/normal-dependencies.txt /usr/share/drep/skani-normal-dependencies.txt
COPY docker/collect-skani-notices.sh /usr/share/drep/collect-skani-notices.sh
COPY docker/requirements.txt /usr/share/drep/requirements.txt
COPY docker/upstream-setup.py /usr/share/drep/upstream-setup.py
COPY docker/upstream-verify.py /usr/share/drep/upstream-verify.py
# requirements.txt 固定 Python 包版本，但未锁定各平台 wheel 的哈希；--only-binary 仍依赖兼容 wheel 可获得。
# 安装失败先核对 Python 3.11、目标架构、索引和 wheel 身份，不静默放宽版本或改为未经验证的源码构建。
# dRep 官方 wheel 另受 DREP_SHA256 及 upstream-verify.py 校验；错误页、截断或内容变化均不应绕过校验。
# 恢复旧 wheel 须匹配原哈希；采用新 wheel/依赖后重验源码身份、许可、pip check 和逐平台/后端功能。
RUN set -eux; \
    python -m pip install --no-compile --only-binary=:all: -r /usr/share/drep/requirements.txt; \
    curl -fL --retry 5 -o "/tmp/drep-${DREP_VERSION}-py3-none-any.whl" \
      "https://github.com/MrOlm/drep/releases/download/v${DREP_VERSION}/drep-${DREP_VERSION}-py3-none-any.whl"; \
    echo "${DREP_SHA256}  /tmp/drep-${DREP_VERSION}-py3-none-any.whl" | sha256sum -c -; \
    python -m pip install --no-deps --no-compile "/tmp/drep-${DREP_VERSION}-py3-none-any.whl"; \
    python /usr/share/drep/upstream-verify.py /usr/share/drep/upstream.json --record-wheel "/tmp/drep-${DREP_VERSION}-py3-none-any.whl"; \
    rm "/tmp/drep-${DREP_VERSION}-py3-none-any.whl"; \
    python -m pip check; \
    python -m pip list --format=json > /usr/share/drep/python-packages.json; \
    dpkg-query -W > /usr/share/drep/debian-packages.txt; \
    find /usr/local/lib/python3.11 -type d -name __pycache__ -prune -exec rm -rf '{}' +; \
    rm -rf /usr/local/include/python3.11
COPY docker/drep-smoke.py /usr/local/bin/drep-smoke
# Cargo archives can retain group-only notice permissions. Runtime users must
# be able to traverse and read packaged notices; do not grant write permission.
RUN set -eu; chmod 755 /usr/local/bin/drep-smoke; \
    find /usr/share/drep -type d -exec chmod a+rx '{}' +; \
    find /usr/share/drep -type f -exec chmod a+r '{}' +; \
    drep-smoke identity; drep-smoke interface; drep-smoke dependencies
# 完整聚类、绘图及外部输入路径只在运行期验证，不作为架构脆弱的 build gate。
WORKDIR /tmp
