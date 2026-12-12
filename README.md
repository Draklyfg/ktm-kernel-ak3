# ktm-kernel-ak3

Self-built kernel for OnePlus Ace 6 (ktm / PLQ110) running LineageOS 24.0,
packaged as an AnyKernel3 zip.

## Why

Terminal `su` (interactive or `su -c`) kernel-panics on exit with
KernelSU-Next in LKM mode on this device (SELinux inode list corruption
in `close()` path, confirmed via pstore). This build moves KernelSU-Next
into the kernel image itself to bypass the LKM loading path.

## What is built

- Kernel: LineageOS `android_kernel_oneplus_sm8750`, pinned commit,
  LOS config recipe (`gki_defconfig` + `vendor/sun_perf.config` +
  `vendor/oplus/sun_perf.config` + `CONFIG_OPLUS_DEVICE_DTBS=y` +
  `CONFIG_KTM_DTB=y`)
- KernelSU-Next built-in (pershoot `dev-susfs` fork, pinned) with SUSFS
  v2.4.0 (`gki-android15-6.6` patch set, pinned)
- Nothing else. No scheduler, network or hiding extras in v1, so the
  panic variable stays isolated.

All sources are pinned by full SHA in `.github/workflows/build.yml`.
The workflow verifies the built `Module.symvers` against the in-tree
GKI ABI symbol list and publishes the report with the artifact.

## Flashing notes

- Restore stock `init_boot` first (remove the LKM patch) to avoid
  double KernelSU.
- The AK3 script checks the device, backs up current `boot` and
  `init_boot` to Download before writing, and only replaces the kernel
  Image inside `boot`.
- Test first with `fastboot boot` when a PC is available.
- Keep the backup boot image; flashing it back is the rollback.

Kernel source is GPL-2.0; this repo only contains build scripts,
config fragments and the AK3 installer script.
