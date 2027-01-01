#!/bin/bash
# plytest.sh <initramfs> <w> <h> <name>: starts Linux with the animation, photographs it, then types at the password box
SP=$(dirname "$(readlink -f "$0")"); D=$SP/vmp-$4; rm -rf $D; mkdir -p $D; cd $D
qemu-system-x86_64 -enable-kvm -cpu host -smp 2 -m 2048 -display none -vga none -device VGA,vgamem_mb=64,xres=$2,yres=$3 -net none -monitor unix:mon,server,nowait -serial file:serial \
 -kernel /boot/vmlinuz-$(uname -r) -initrd $1 -append "rhgb quiet splash plymouth.ignore-serial-consoles console=ttyS0 console=tty0 rd.timeout=200 root=/dev/nothing" & Q=$!
python3 - $4 <<P
import socket,sys,time
from PIL import Image
s=socket.socket(socket.AF_UNIX)
for _ in range(50):
    try: s.connect("mon"); break
    except OSError: time.sleep(.1)
def shot(n):
    s.send(f"screendump {n}.ppm\n".encode()); time.sleep(.5); im=Image.open(n+".ppm").convert("RGB"); return im,len(im.resize((320,180)).getcolors(60000))
t0=time.time(); typed=False
for i in range(1,14):
    time.sleep(max(0,t0+i-time.time())); s.send(f"screendump s{i:02d}.ppm\n".encode())
    if i==12:
        for k in "tiberius": s.send(f"sendkey {k}\n".encode()); time.sleep(.1)
time.sleep(.5)
P
kill $Q; magick montage -label "%t" s*.ppm -resize 620x -tile 4x -geometry +3+3 ../$4-all.png; tail -5 serial | cut -c1-200
