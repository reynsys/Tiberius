#!/bin/bash
# boot.sh <theme dir> <w> <h> <out prefix>: shows the theme in a virtual machine
SP=$(dirname "$(readlink -f "$0")"); D=$SP/vm-$4; rm -rf $D; mkdir -p $D/esp/EFI/BOOT $D/esp/theme; cp -r $1/. $D/esp/theme; cp /usr/share/grub/unicode.pf2 $D/esp/
cat > $D/esp/grub.cfg <<C
insmod all_video
insmod gfxterm
insmod gfxmenu
insmod png
insmod font
set gfxmode=$2x$3
for f in \$root/theme/*.pf2; do true; done
$(cd $1; for f in *.pf2; do echo "loadfont (\$root)/theme/$f"; done)
loadfont (\$root)/unicode.pf2
terminal_output gfxterm
set theme=(\$root)/theme/theme.txt
export theme
set timeout=${TIMEOUT:-30}
menuentry "Fedora Linux (7.3.11-300.fc45.x86_64) 45 (KDE Plasma Desktop Edition)" --class kernel --class fedora --class gnu-linux { sleep 20; }
menuentry "Fedora Linux (7.3.9-300.fc45.x86_64) 45 (KDE Plasma Desktop Edition)" --class fedora { true; }
menuentry "Fedora Linux (0-rescue) 45 (KDE Plasma Desktop Edition)" --class recovery { true; }
menuentry "Arch Linux" --class arch { true; }
menuentry "Windows Boot Manager (on /dev/nvme0n1p1)" --class windows --class os { true; }
menuentry "UEFI Firmware Settings" --class efi { true; }
$(for i in $(seq ${EXTRA:-0}); do echo "menuentry \"Extra system $i\" --class ubuntu { true; }"; done)
C
echo 'search --file --set=root /theme/theme.txt
normal ($root)/grub.cfg' > $D/early.cfg
grub2-mkimage -O x86_64-efi -c $D/early.cfg -p /x -o $D/esp/EFI/BOOT/BOOTX64.EFI all_video boot cat configfile echo efi_gop fat font gfxmenu gfxterm gfxterm_background halt ls minicmd normal part_msdos part_gpt png search search_fs_file sleep test true video video_bochs video_cirrus || exit 1
cp /usr/share/edk2/ovmf/OVMF_VARS.fd $D/vars.fd; A=; [ -w /dev/kvm ] && A="-enable-kvm -cpu host"
cd $D; qemu-system-x86_64 $A -m 1024 -machine q35 -display none -vga none -device VGA,vgamem_mb=64,xres=$2,yres=$3 -net none \
 -drive if=pflash,format=raw,readonly=on,file=/usr/share/edk2/ovmf/OVMF_CODE.fd -drive if=pflash,format=raw,file=vars.fd \
 -drive format=raw,file=fat:rw:esp -monitor unix:mon,server,nowait & Q=$!
python3 - $SP/$4.ppm <<P
import socket,sys,time,os
from PIL import Image
s=socket.socket(socket.AF_UNIX)
for _ in range(50):
    try: s.connect("mon"); break
    except OSError: time.sleep(.1)
end=time.time()+14
while time.time()<end:
    s.send(f"screendump {sys.argv[1]}\n".encode()); time.sleep(1)
    try:
        im=Image.open(sys.argv[1]).convert("RGB"); n=len(im.resize((400,225)).getcolors(90000))
    except Exception as e: n=0
    if n>1500: 
        print("menu seen",im.size,n)
        if os.environ.get("FILM"):
            t0=time.time(); i=0
            while time.time()-t0<float(os.environ["FILM"]):
                s.send(f"screendump film{i:03d}.ppm\\n".encode()); i+=1; time.sleep(max(0,t0+i*.1-time.time()))
            time.sleep(1); break
        for step in filter(None,os.environ.get("STEPS","").split(",")):
            what,name=step.split(":")
            if what[0]=="w": time.sleep(float(what[1:]))
            else:
                k,c=(what.split("*")+["1"])[:2]
                for _ in range(int(c)): s.send(f"sendkey {k}\\n".encode()); time.sleep(.25)
                time.sleep(1)
            f=sys.argv[1][:-4]+"-"+name+".ppm"; s.send(f"screendump {f}\\n".encode()); time.sleep(1)
            Image.open(f).save(f[:-3]+"png"); os.remove(f)
        break
else: print("NO MENU, last picture kept",n)
P
kill $Q; magick $SP/$4.ppm $SP/$4.png; rm -f $SP/$4.ppm
