import wave,subprocess,numpy as np
from faster_whisper import WhisperModel
subprocess.run('ffmpeg -v error -y -i FOOTPRO-video.mp4 -ac 1 -ar 16000 v16.wav',shell=True)
w=wave.open('v16.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
s,_=WhisperModel('medium',compute_type='int8',cpu_threads=4).transcribe(a,language='fr',word_timestamps=True);print(' '.join(f'{x.word.strip()}[{x.start:.2f}]' for y in s for x in y.words))
