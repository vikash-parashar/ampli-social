#!/usr/bin/env bash
# bash tools/make.sh content/videos/<id>.json  -> work/<id>/final.mp4
set -euo pipefail
spec=$1; id=$(basename "$spec" .json); work=work/$id; mkdir -p "$work/audio"
# a finished video made elsewhere: spec "file" points to it, nothing to render
pre=$(python3 -c "import json;print(json.load(open('$spec')).get('file',''))")
if [ -n "$pre" ]; then cp "$pre" "$work/final.mp4"; echo "using $pre"; exit 0; fi
python3 tools/tts.py "$spec" "$work"
node tools/gen.js "$spec" "$work"
read dur cuts < <(python3 -c "import json;p=json.load(open('$work/plan.json'));print(p['dur'],','.join(map(str,p['cuts'])))")
# every video gets its own track: flavour, key and tempo come from the spec or from its id
read flavor key bpm seed < <(python3 -c "
import json,zlib;s=json.load(open('$spec'));h=zlib.crc32(b'$id')
F=['pulse','drive','epic','hope','dark','tender'];K=['A','C','D','E','F','G','B']
print(s.get('music',F[h%6]),s.get('key',K[(h//7)%7]),s.get('bpm',[96,104,112,120,128][(h//49)%5]),h%1000)")
python3 tools/score.py "$work" --cuts "$cuts" --dur "$dur" --flavor "$flavor" --key "$key" --bpm "$bpm" --seed "$seed"
node tools/render.js "$work"
python3 tools/mix.py "$work"
