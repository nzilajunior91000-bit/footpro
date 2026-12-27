rm -f seg/*.mkv; for k in 0 1 2 3; do python3 montage.py $k 4 & done; wait
for k in 0 1 2 3; do echo "file 'seg/$k.mkv'"; done > l.txt
ffmpeg -v error -y -f concat -safe 0 -i l.txt -i voix.wav -i effets.wav -filter_complex "[0:v]scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v];[1:a]aformat=channel_layouts=stereo,apad=whole_dur=30.4[a];[2:a]aformat=channel_layouts=stereo,volume=0.3[b];[a][b]amix=2:normalize=0,alimiter=limit=0.89:level=0[o]" -map "[v]" -map "[o]" -t 30.4 -c:v libx264 -preset slow -crf 13 -profile:v high -c:a aac -b:a 256k -movflags +faststart FOOTPRO-video.mp4
echo ok
