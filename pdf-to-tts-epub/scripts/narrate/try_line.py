"""try_line.py "text" ... -> speaks each text (through say and pieces) and has it written back; --raw takes phonemes; prints the length and what is heard, whole and in the first 2.5 seconds"""
import os,sys,numpy as np,sherpa_onnx,onnxruntime as ort,json
sys.path[:0]=[os.getcwd(),os.path.dirname(os.path.abspath(__file__))]
from kokoro_onnx import Kokoro
import say as S
from say import say,plain
import sentences as T
S.about()                                            # Vietnamese sounds or not: by say_project.py or the .md files here
A=os.path.dirname(os.path.abspath(__file__)); H=os.environ.get("KOKORO_DIR") or A; D=os.environ.get("PARAKEET_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8")
o=ort.SessionOptions(); o.intra_op_num_threads=2
K=Kokoro.from_session(ort.InferenceSession(H+"/kokoro-v1.0.onnx",o,providers=["CPUExecutionProvider"]),H+"/voices-v1.0.bin")
R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+"/encoder.int8.onnx",decoder=D+"/decoder.int8.onnx",joiner=D+"/joiner.int8.onnx",tokens=D+"/tokens.txt",num_threads=2,model_type="nemo_transducer")
def hear(x):
    n=int(len(x)*2/3); y=np.interp(np.arange(n)*1.5,np.arange(len(x)),x).astype("float32"); z=np.zeros(6400,dtype="float32")
    s=R.create_stream(); s.accept_waveform(16000,np.concatenate([z,y,z])); R.decode_stream(s); return s.result.text
raw=sys.argv[1]=="--raw"
for t in sys.argv[2 if raw else 1:]:
    P=[t] if raw else [p for s in T.sents(say(t)) for p in T.pieces(s)]
    for p in P:
        a,_=K.create(p,voice="am_michael",is_phonemes=True,trim=True); print(f"{len(a)/24000:.2f}s  {p[:110]}\n    heard: {hear(a)}" + (f"\n    first 2.5 s: {hear(a[:60000])}" if len(a)>70000 else ""))
