#!/bin/bash
# usage: getart.sh <dir> <uuid0> ... <uuid7>
d=/home/user/bk/$1; shift; mkdir -p $d; cd $d; i=0
for u in "$@"; do curl -sf -L -o g$i.png "https://www.figma.com/api/mcp/asset/$u.png" && python3 -c "
from PIL import Image; im=Image.open('g$i.png').convert('RGB'); w,h=im.size; s=max(1080/w,1920/h); im=im.resize((round(w*s),round(h*s)),Image.LANCZOS); W,H=im.size; l=(W-1080)//2; t=(H-1920)//2; im.crop((l,t,l+1080,t+1920)).save('s$i.jpg',quality=93)"; i=$((i+1)); done; ls s*.jpg | wc -l
