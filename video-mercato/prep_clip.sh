#!/bin/bash
# Usage : ./prep_clip.sh video.mp4 debut_en_secondes "Prénom Nom" "Poste · Club"
set -e; cd "$(dirname "$0")"
rm -rf assets/clip && mkdir -p assets/clip
ffmpeg -v error -ss "$2" -t 3.6 -i "$1" -vf "fps=30,scale=1000:562:force_original_aspect_ratio=increase,crop=1000:562" -q:v 3 assets/clip/f%04d.jpg
N=$(ls assets/clip | wc -l)
cat > assets/clip.js <<JS
window.CLIP={n:$N,fps:30};
document.addEventListener('DOMContentLoaded',()=>{const l=document.querySelector('#vid .lbl');l.innerHTML='$3<small>$4</small>';const t=document.getElementById('tm');});
JS
echo "clip : $N images"
