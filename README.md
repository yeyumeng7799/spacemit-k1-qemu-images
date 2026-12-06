# SpacemiT K1 MusePi Pro QEMU boot assets

This repository hosts the pinned boot assets for the QEMU `musepi-pro`
functional test. Release `k1-musepi-pro-v1` is intended to provide OpenSBI,
Linux Image, the MusePi Pro DTB and a BusyBox initramfs. These files are for
QEMU and are not physical-board firmware. The test pins every download by
SHA256; `SHA256SUMS` lists the expected values.

## OpenSBI

The firmware uses the [SpacemiT OpenSBI fork](https://github.com/spacemit-com/opensbi)
at `fe3b1fbb9a216d23a70988ee516ee60771417a7e`. The `recipe` directory
contains a generic platform configuration, guards for vendor-specific CSR and
cache operations, a trap fix, and a build script. For example:

```sh
CROSS_COMPILE=riscv64-unknown-linux-gnu- JOBS=8 \
  recipe/build-qemu-firmware.sh /tmp/k1-opensbi-build
```

Three independent builds using GCC 16.1.0 and binutils 2.46 produced the
firmware hash in `SHA256SUMS`. Different toolchains may produce different
bytes. See `SOURCES.md` for the source revisions and limits of reproducibility.

## Linux and DTB

The Image and DTB were built from [Linux 7.3.7](https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.3.7.tar.xz)
(source SHA256 `c4cbb90c12f90d59e49320b9ab0b5e7b7de0c15dd56ede5bc0c81ba16b30e59d`)
using `recipe/linux.config`, GCC 16.1.0 and binutils 2.46. Exact-byte
reproducibility has not been verified.

```sh
mkdir -p OUTPUT
cp recipe/linux.config OUTPUT/.config
make -C LINUX_SOURCE O=OUTPUT ARCH=riscv CROSS_COMPILE=riscv64-unknown-linux-gnu- olddefconfig
make -C LINUX_SOURCE O=OUTPUT ARCH=riscv CROSS_COMPILE=riscv64-unknown-linux-gnu- -j8 Image dtbs
```

Use absolute paths for `OUTPUT` and `LINUX_SOURCE` in these commands.

## Initramfs

The initramfs contains statically linked [BusyBox 1.38.0](https://busybox.net/downloads/busybox-1.38.0.tar.bz2)
(source SHA256 `34f9ea6ff8636f2c9241153b9114eefa9e65674a45318ae1ef95bb5f31c53bb2`)
and `recipe/init`. The BusyBox configuration and archive generator are also
included. The existing root tree was repacked to the same hash, but a clean
source-to-binary BusyBox rebuild has not yet been verified.

## Functional test download

QEMU's `tests/functional/riscv64/test_spacemit_k1.py` names this repository's
`k1-musepi-pro-v1` Release URLs and checks the four hashes before booting.
GitHub CI can therefore fetch the images directly from this repository when
the release is published and the QEMU test is run.

## QEMU-specific K1 device tree

The source `dts/k1-musepi-pro-qemu.dts` describes the modeled K1 subset.
Build it with `dtc -I dts -O dtb -o k1-musepi-pro-qemu.dtb dts/k1-musepi-pro-qemu.dts`.
The expected SHA256 is `3dc806916fc89b94ff4ed8e286fc2bc46a329253f177dfdc48248c2d15b4f293`.
This fixture is intended for the QEMU model, not a physical board.
