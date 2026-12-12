### AnyKernel3 Ramdisk Mod Script
## ktm (OnePlus Ace 6 / PLQ110) LineageOS kernel with KernelSU-Next + SUSFS
## Based on osm0sis AnyKernel3

### AnyKernel setup
properties() { '
kernel.string=ktm LOS kernel + KernelSU-Next + SUSFS (self-built)
do.devicecheck=1
do.modules=0
do.systemless=0
do.cleanup=1
do.check_boot_version=0
do.cleanuponabort=1
device.name1=ktm
device.name2=PLQ110
device.name3=OP6113L1
device.name4=
device.name5=
supported.versions=
supported.patchlevels=
supported.vendorpatchlevels=
'; } # end properties

### AnyKernel install
block=boot
is_slot_device=auto
ramdisk_compression=auto
patch_vbmeta_flag=auto
no_magisk_check=1

. tools/ak3-core.sh

# Refuse to flash over a Magisk-patched ramdisk; this kernel carries
# KernelSU built-in and expects a stock init_boot.
if [ -d /data/adb/magisk ]; then
  abort "Magisk detected. Restore stock boot/init_boot first, then flash."
fi

# Back up current boot + init_boot before touching anything.
ui_print "Backing up current boot and init_boot..."
slot=$(getprop ro.boot.slot_suffix)
ts=$(date +%Y%m%d-%H%M%S)
for dir in /sdcard/Download /storage/emulated/0/Download /data/local/tmp; do
  if [ -d "$dir" ] && touch "$dir/.ktm-ak3-test" 2>/dev/null; then
    rm -f "$dir/.ktm-ak3-test"
    backup_dir="$dir/ktm-ak3-backup-$ts"
    break
  fi
done
if [ -n "$backup_dir" ]; then
  mkdir -p "$backup_dir"
  dd if=/dev/block/by-name/boot$slot of="$backup_dir/boot$slot.img" bs=4M 2>/dev/null
  dd if=/dev/block/by-name/init_boot$slot of="$backup_dir/init_boot$slot.img" bs=4M 2>/dev/null
  if [ -s "$backup_dir/boot$slot.img" ]; then
    ui_print "Backup saved to $backup_dir"
  else
    abort "Backup failed, aborting before any write."
  fi
else
  abort "No writable storage for backup, aborting before any write."
fi

ui_print "Installing kernel..."
split_boot
if [ -f "split_img/ramdisk.cpio" ]; then
  unpack_ramdisk
  write_boot
else
  flash_boot
fi

# Read back the boot partition header as a sanity check.
magic=$(dd if=/dev/block/by-name/boot$slot bs=8 count=1 2>/dev/null)
case "$magic" in
  ANDROID!*) ui_print "Boot partition header OK." ;;
  *) ui_print "WARNING: boot header check failed ($magic). Restore $backup_dir/boot$slot.img before rebooting!" ;;
esac

ui_print "Done. If it does not boot, restore the backup boot image."
