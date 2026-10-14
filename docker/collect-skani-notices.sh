#!/bin/sh
# crate 遗漏的原始许可：固定提交下载；源码版权头、同项目 license 原字节保留。
set -eu
mkdir -p /src/notice-supplement
cd /src/notice-supplement
curl -fsSL --retry 5 -o enum-map-1.1.1-LICENSE-MIT 'https://gitlab.com/KonradBorowski/enum-map/-/raw/3061f1349a2ae9cb2e60cc60d4808f0dac267a55/LICENSE-MIT'
curl -fsSL --retry 5 -o enum-map-derive-0.6.0-LICENSE-MIT 'https://gitlab.com/KonradBorowski/enum-map/-/raw/ff28a0a3bdfdf2e7cf618d3705d8bbc5ac6e5326/LICENSE-MIT'
curl -fsSL --retry 5 -o nalgebra-macros-0.1.0-LICENSE 'https://raw.githubusercontent.com/dimforge/nalgebra/de705a80726d7c1514cb060d4053c1f3b941e5aa/LICENSE'
echo 'd03649de7910309010def9db0a2909fa4d7903f2be16e3123a520e7fc2b25131  enum-map-1.1.1-LICENSE-MIT' | sha256sum -c -
echo 'd03649de7910309010def9db0a2909fa4d7903f2be16e3123a520e7fc2b25131  enum-map-derive-0.6.0-LICENSE-MIT' | sha256sum -c -
echo 'ceacfa4d7fa67df64ab09a56fe248c50a3bfc9bc00374d69bd74ad763b14b89c  nalgebra-macros-0.1.0-LICENSE' | sha256sum -c -
for name in enum-map-1.1.1 enum-map-derive-0.6.0 fxhash-0.2.1 nalgebra-macros-0.1.0 newtype_derive-0.1.6; do
    for path in /usr/local/cargo/registry/src/*/"$name"; do
        test -d "$path"
        mkdir "$name"
        for file in Cargo.toml Cargo.toml.orig .cargo_vcs_info.json README.md lib.rs src/lib.rs; do
            if test -f "$path/$file"; then
                mkdir -p "$name/$(dirname "$file")"
                cp "$path/$file" "$name/$file"
            fi
        done
    done
done
# newtype_derive 与 custom_derive 来自同一个 rust-custom-derive 项目。
# fxhash 原始源码头允许 Apache-2.0；完整 Apache 条款使用上方原始 nalgebra LICENSE，
# 保留 fxhash/lib.rs 中 Rust Project Developers 版权声明，不杜撰 MIT 版权文件。
cp /usr/local/cargo/registry/src/*/custom_derive-0.1.7/LICENSE newtype_derive-0.1.6/PROJECT-LICENSE
find . -type f -exec sha256sum '{}' + > /src/notice-supplement.sha256
cd /src
cargo tree --locked --offline --edges normal --prefix none > normal-dependencies.txt
