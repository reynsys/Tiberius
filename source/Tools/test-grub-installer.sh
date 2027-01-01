#!/bin/bash
# tries the installer in pretend systems; nothing real is touched
SP=$(dirname "$(readlink -f "$0")"); P=$SP/pkg; B=$SP/fakebin; mkdir -p $B; ok=0; bad=0
t(){ if eval "$2"; then ok=$((ok+1)); else bad=$((bad+1)); echo "FAIL $n: $1"; fi; }
for v in grub2 grub; do
cat > $B/$v-mkconfig <<C
#!/bin/bash
[ -n "\$FAILMK" ] && { echo broken >&2; exit 1; }
. \$TIBERIUS_TEST_ROOT/etc/default/grub; echo "set theme=\$GRUB_THEME # \$GRUB_TERMINAL_OUTPUT" > "\$2"
C
cat > $B/$v-editenv <<C
#!/bin/bash
F=\$TIBERIUS_TEST_ROOT/env; touch \$F; case \$2 in list) cat \$F;; unset) sed -i "/^\$3=/d" \$F;; set) echo "\$3" >> \$F;; esac
C
printf '#!/bin/bash\nexit 0\n' > $B/$v-script-check; done; chmod +x $B/*
mk(){ export TIBERIUS_TEST_ROOT=$SP/fake-$n; R=$TIBERIUS_TEST_ROOT; rm -rf $R; mkdir -p $R/etc/default $R/boot/$1 $R/tmp $R/sys/class/drm/card1-eDP-1; echo old > $R/boot/$1/grub.cfg
 echo connected > $R/sys/class/drm/card1-eDP-1/status; echo $2 > $R/sys/class/drm/card1-eDP-1/modes; }
run(){ PATH=$B:$PATH bash $P/install.sh "$@" > $R/out 2>&1; }
n=fedora; mk grub2 1920x1200; cp $(ls /etc/default/grub.before-tiberius 2>/dev/null || echo /etc/default/grub) $R/etc/default/grub; cp $R/etc/default/grub $R/orig; echo menu_auto_hide=1 > $R/env; run --yes
t theme "grep -q 'theme=/boot/grub2/themes/Tiberius/theme.txt # gfxterm' $R/boot/grub2/grub.cfg"; t files "[ -f $R/boot/grub2/themes/Tiberius/ring.png ]"; t size "grep -q 1080p $R/boot/grub2/themes/Tiberius/theme.txt"; t shown "! grep -q auto_hide $R/env"
run --yes; t twice "[ \$(grep -c '>>> Tiberius' $R/etc/default/grub) = 1 ]"
run --uninstall; t undo "cmp -s $R/orig $R/etc/default/grub"; t gone "[ ! -e $R/boot/grub2/themes/Tiberius ]"; t hidden-again "grep -q menu_auto_hide=1 $R/env"
n=debian; mk grub 3840x2160; printf 'GRUB_TIMEOUT_STYLE=hidden\nGRUB_TIMEOUT=0\n#GRUB_TERMINAL=console\nGRUB_THEME="/x/other"' > $R/etc/default/grub; cp $R/etc/default/grub $R/orig; run --yes
t 4k "grep -q 2160p $R/boot/grub/themes/Tiberius/theme.txt"; t theme "grep -q Tiberius $R/boot/grub/grub.cfg"; run --uninstall; t undo "diff -q <(cat $R/orig; echo) $R/etc/default/grub >/dev/null"; t oldtheme "grep -q /x/other $R/boot/grub/grub.cfg"
n=broken; mk grub2 2560x1440; cp $(ls /etc/default/grub.before-tiberius 2>/dev/null || echo /etc/default/grub) $R/etc/default/grub; cp $R/etc/default/grub $R/orig; FAILMK=1 run --yes; export -n FAILMK
t restored "cmp -s $R/orig $R/etc/default/grub"; t cfg "[ \$(cat $R/boot/grub2/grub.cfg) = old ]"; t removed "[ ! -e $R/boot/grub2/themes/Tiberius ]"
n=nogrub; mk grub2 1920x1080; rm $R/boot/grub2/grub.cfg; run --yes; t says "grep -q 'GRUB was not found' $R/out"
n=refuse; mk grub2 1920x1080; cp $(ls /etc/default/grub.before-tiberius 2>/dev/null || echo /etc/default/grub) $R/etc/default/grub; cp $R/etc/default/grub $R/orig; echo n | run; t unchanged "cmp -s $R/orig $R/etc/default/grub && [ ! -e $R/boot/grub2/themes ]"
echo "installer: $ok passed, $bad failed"
