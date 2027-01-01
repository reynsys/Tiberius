#!/bin/bash
# tries the animation installer in pretend systems; nothing real is touched
SP=$(dirname "$(readlink -f "$0")"); P=$SP/ply; B=$SP/fakeply; rm -rf $B; mkdir -p $B; ok=0; bad=0
t(){ if eval "$2"; then ok=$((ok+1)); else bad=$((bad+1)); echo "FAIL $n: $1"; fi; }
cat > $B/plymouth-set-default-theme <<'C'
#!/bin/bash
F=$TIBERIUS_TEST_ROOT/current; if [ -n "${1:-}" ]; then [ -d $TIBERIUS_TEST_ROOT/usr/share/plymouth/themes/$1 ] || exit 1; echo $1 > $F; else cat $F; fi
C
cat > $B/dracut <<'C'
#!/bin/bash
[ -n "$FAILMK" ] && exit 1; echo "usr/share/plymouth/themes/$(cat $TIBERIUS_TEST_ROOT/current)/x $3" > "$2"; ls $TIBERIUS_TEST_ROOT/usr/lib64/plymouth/script.so >/dev/null 2>&1 && [ -z "$NOSCRIPTINIMAGE" ] && echo usr/lib64/plymouth/script.so >> "$2"; true
C
cat > $B/dnf <<'C'
#!/bin/bash
echo "$*" >> $TIBERIUS_TEST_ROOT/dnf-calls; [ -n "$NONET" ] && exit 1; touch $TIBERIUS_TEST_ROOT/usr/lib64/plymouth/script.so
C
printf '#!/bin/bash\ncat "$1"\n' > $B/lsinitrd; chmod +x $B/*
mk(){ export TIBERIUS_TEST_ROOT=$SP/fakep-$n; R=$TIBERIUS_TEST_ROOT; rm -rf $R; mkdir -p $R/usr/share/plymouth/themes/{bgrt,spinner} $R/usr/lib64/plymouth $R/tmp $R/boot $R/var/lib
 [ -n "${NOPLUGIN:-}" ] || touch $R/usr/lib64/plymouth/script.so; mkdir -p $R/sys/class/drm/card1-HDMI-A-1 $R/sys/class/drm/card1-DP-1; echo disconnected > $R/sys/class/drm/card1-DP-1/status; echo connected > $R/sys/class/drm/card1-HDMI-A-1/status; echo ${SCREEN:-1920x1080} > $R/sys/class/drm/card1-HDMI-A-1/modes; echo bgrt > $R/current; for k in 7.3.9-1 7.3.10-1 7.3.11-1; do mkdir -p $R/lib/modules/$k; touch $R/boot/vmlinuz-$k; echo old > $R/boot/initramfs-$k.img; chmod 600 $R/boot/initramfs-$k.img; done; }
export FAILMK= NONET= NOSCRIPTINIMAGE=; run(){ PATH=$B:$PATH bash $P/install.sh "$@" > $R/out 2>&1; }
n=normal; mk; run --yes; t newest "grep -q 'Tiberius/x 7.3.11-1' $R/boot/initramfs-7.3.11-1.img"; t older "[ \$(cat $R/boot/initramfs-7.3.10-1.img) = old ]"; t chosen "[ \$(cat $R/current) = Tiberius ]"; t private "[ \$(stat -c %a $R/boot/initramfs-7.3.11-1.img) = 600 ]"
run --yes; t twice "[ \$(cat $R/var/lib/tiberius-old-plymouth-theme) = bgrt ]"; run --uninstall; t undo "[ \$(cat $R/current) = bgrt ] && grep -q bgrt/x $R/boot/initramfs-7.3.11-1.img && [ ! -e $R/usr/share/plymouth/themes/Tiberius ]"
n=broken; mk; FAILMK=1 run --yes; export -n FAILMK; t restored "[ \$(cat $R/current) = bgrt ]"; t image "[ \$(cat $R/boot/initramfs-7.3.11-1.img) = old ]"; t gone "[ ! -e $R/usr/share/plymouth/themes/Tiberius ]"
n=refuse; mk; echo n | run; t nothing "[ \$(cat $R/current) = bgrt ] && [ ! -e $R/usr/share/plymouth/themes/Tiberius ]"
size(){ grep -o "BASEH = [0-9]*" $R/usr/share/plymouth/themes/Tiberius/Tiberius.script | tr -dc 0-9; }
n=normal2; SCREEN=2560x1440 mk; run --yes; t size1440 "[ \$(size) = 1440 ]"; t nodnf "[ ! -e $R/dnf-calls ]"
n=size4k; SCREEN=3840x2160 mk; run --yes; t size2160 "[ \$(size) = 2160 ]"; run --yes --size 1080; t chosen1080 "[ \$(size) = 1080 ]"; run --yes --size 77; t badsize "grep -q 'no size' $R/out && [ \$(size) = 1080 ]"
n=noplugin; NOPLUGIN=1 mk; run --yes; t fetched "grep -q 'install -y plymouth-plugin-script' $R/dnf-calls && [ \$(cat $R/current) = Tiberius ]"
n=nonet; NOPLUGIN=1 mk; NONET=1 run --yes; t offline "[ \$(cat $R/current) = bgrt ] && [ ! -e $R/usr/share/plymouth/themes/Tiberius ] && grep -q 'could not be installed' $R/out"
n=noscript; mk; NOSCRIPTINIMAGE=1 run --yes; t unusable "[ \$(cat $R/current) = bgrt ] && [ \$(cat $R/boot/initramfs-7.3.11-1.img) = old ]"
echo "animation installer: $ok passed, $bad failed"
