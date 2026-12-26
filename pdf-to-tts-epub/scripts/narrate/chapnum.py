"""chapnum.py BOOK.m4b : the number heard in the first six seconds of every chapter against the number in its title; prints only what does not agree"""
import json,os,re,subprocess,sys,tempfile,numpy as np,sherpa_onnx,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from plain_words import nrm
D=os.environ["PARAKEET_DIR"]; R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+"/encoder.int8.onnx",decoder=D+"/decoder.int8.onnx",joiner=D+"/joiner.int8.onnx",tokens=D+"/tokens.txt",num_threads=2,model_type="nemo_transducer")
f=sys.argv[1]; C=json.loads(subprocess.run(["ffprobe","-v","error","-show_chapters","-of","json",f],capture_output=True,text=True).stdout)["chapters"]; ok=0
for c in C:
    t=c["tags"]["title"]; b=subprocess.run(["ffmpeg","-v","error","-ss",str(float(c["start_time"])),"-t","9","-i",f,"-ar","16000","-ac","1","-f","s16le","-"],capture_output=True,stdin=subprocess.DEVNULL).stdout
    s=R.create_stream(); s.accept_waveform(16000,np.frombuffer(b,dtype="<i2").astype("float32")/32768); R.decode_stream(s); h=s.result.text
    m=re.match(r"(\d+)\. ",t); good=bool(re.match(rf"\W*statement {m[1]}\b",nrm(h),re.I)) if m else None
    if good: ok+=1
    else: print(f"{float(c['start_time'])/60:7.1f} {t[:60]!r} heard {h[:90]!r}")
print(os.path.basename(f),ok,"numbers agree of",len(C),"chapters")
