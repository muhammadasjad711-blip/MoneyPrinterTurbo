from pathlib import Path
from piper import PiperVoice
import wave
p=Path(__file__).parent
v=PiperVoice.load(p/'lessac.onnx')
for i,line in enumerate((p/'script.txt').read_text().splitlines()):
    line=line.replace('Antikythera','Anti-KY-thuh-ruh')
    with wave.open(str(p/f'voice{i}.wav'),'wb') as f:
        v.synthesize_wav(line,f)
