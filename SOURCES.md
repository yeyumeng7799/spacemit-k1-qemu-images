# Sources and reproducibility

The QEMU functional test downloads the files listed in `SHA256SUMS` from the
GitHub Release `k1-musepi-pro-v1`. The test pins each file's SHA256. The release
assets are QEMU test fixtures; they are not firmware for a physical board.

## OpenSBI firmware

`fw_dynamic.bin` comes from the SpacemiT OpenSBI fork at commit
`fe3b1fbb9a216d23a70988ee516ee60771417a7e`. It uses `PLATFORM=generic` and the
QEMU config in `recipe/k1-qemu_defconfig`. The patches in `recipe/` guard
vendor-specific CSR and HSM cache operations in this build; a separate patch
fixes a trap load/store emulation path. The binary was built three times with
GCC 16.1.0 and binutils 2.46, producing the same hash. Other toolchains may
produce different bytes.

Build it from a fresh checkout with:

```sh
CROSS_COMPILE=riscv64-unknown-linux-gnu- JOBS=8 \
  recipe/build-qemu-firmware.sh /tmp/k1-opensbi-build
```

Source: <https://github.com/spacemit-com/opensbi>

## Linux kernel and DTB

`Image` and `k1-musepi-pro.dtb` were built from Linux 7.3.7 using
`recipe/linux.config`, `ARCH=riscv`, GCC 16.1.0 and binutils 2.46. The source
archive SHA256 is
`c4cbb90c12f90d59e49320b9ab0b5e7b7de0c15dd56ede5bc0c81ba16b30e59d`.
The kernel artifacts have not been independently rebuilt byte-for-byte.

Source: <https://cdn.kernel.org/pub/linux/kernel/v7.x/linux-7.3.7.tar.xz>

## BusyBox initramfs

`k1-busybox-initramfs.cpio` contains statically linked BusyBox 1.38.0 and
`recipe/init`. `recipe/busybox.config` records the BusyBox configuration;
`recipe/make-newc.py` creates the archive. Repacking the existing root tree
reproduced the initramfs hash. A clean BusyBox source-to-binary rebuild has not
been verified.

BusyBox source archive SHA256:
`34f9ea6ff8636f2c9241153b9114eefa9e65674a45318ae1ef95bb5f31c53bb2`.
Source: <https://busybox.net/downloads/busybox-1.38.0.tar.bz2>
