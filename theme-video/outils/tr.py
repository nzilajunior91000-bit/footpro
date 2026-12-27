import json,wave,numpy as np
from faster_whisper import WhisperModel
w=wave.open('a.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
m=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=4)
s,i=m.transcribe(a,word_timestamps=True,language='fr',initial_prompt='FOOTPRO, footpro.site')
r=[(round(float(x.start),2),round(float(x.end),2),x.word) for y in s for x in y.words]
print(' '.join(f'{c}[{p}-{q}]' for p,q,c in r));json.dump(r,open('mots.json','w'))
