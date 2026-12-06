#!/usr/bin/env bash
set -euo pipefail

# Rebuild the QEMU firmware in a new directory without changing the checkout
# used for development. Supply a RISC-V cross compiler prefix if necessary.
if [[ $# -ne 1 ]]; then
    echo "Usage: $0 NEW_WORK_DIRECTORY" >&2
    exit 2
fi
recipe_dir=$(cd -- "$(dirname -- "$0")" && pwd)
work_dir=$1
cross_compile=${CROSS_COMPILE:-riscv64-unknown-linux-gnu-}
jobs=${JOBS:-4}
source_repo=${OPENSBI_SOURCE_REPO:-https://github.com/spacemit-com/opensbi.git}
source_commit=fe3b1fbb9a216d23a70988ee516ee60771417a7e

if [[ -e "$work_dir" ]]; then
    echo "Work directory already exists: $work_dir" >&2
    exit 1
fi
mkdir -p -- "$work_dir"
work_dir=$(cd -- "$work_dir" && pwd)
git clone "$source_repo" "$work_dir/opensbi"
git -C "$work_dir/opensbi" checkout --detach "$source_commit"
test "$(git -C "$work_dir/opensbi" rev-parse HEAD)" = "$source_commit"
git -C "$work_dir/opensbi" apply "$recipe_dir/opensbi-qemu-guards.patch"
git -C "$work_dir/opensbi" apply "$recipe_dir/opensbi-qemu-trap-fix.patch"
cp -- "$recipe_dir/k1-qemu_defconfig" \
    "$work_dir/opensbi/platform/generic/configs/k1-qemu_defconfig"
make -C "$work_dir/opensbi" PLATFORM=generic \
    PLATFORM_DEFCONFIG=k1-qemu_defconfig O="$work_dir/build" \
    CROSS_COMPILE="$cross_compile" \
    OPENSBI_VERSION_GIT=k1-qemu-fe3b1fbb9a21 \
    'platform-cflags-y=-std=gnu11' \
    -j"$jobs"
sha256sum "$work_dir/build/platform/generic/firmware/fw_dynamic.bin"
