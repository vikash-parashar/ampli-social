#!/bin/bash
# usage: postreel.sh <id> <slug> <caption-file>
set -e; id=$1; slug=$2; cd /home/user/ampli-social
git pull -q --no-rebase origin claude/project-thread-jzovv6
cp /home/user/bk/$id/final.mp4 /mnt/project-files/ampli-brand/bhakti-katha/reels/bhakti-katha-$slug.mp4
cp /home/user/bk/$id/final.mp4 content/bhakti-katha/$slug.mp4; cp /home/user/bk/$id.json tools/bhakti/$id.json
mkdir -p content/bhakti-katha/queue; python3 -c "import json,sys;json.dump({'file':'content/bhakti-katha/$slug.mp4','caption':open('$3').read().strip()},open('content/bhakti-katha/queue/$(date +%F)-$slug.json','w'),ensure_ascii=False,indent=1)"
git add -A content/bhakti-katha tools/bhakti && git commit -qm "bhakti: $slug reel, queue for posting

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01W3ifoTghAWpeHqYfzQBHtQ"
for i in 1 2 3 4; do git push -q -u origin claude/project-thread-jzovv6 && break; sleep $((i*3)); done
git log -1 --format=%h
