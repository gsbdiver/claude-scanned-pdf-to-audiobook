"""chapcheck.py BOOK.m4b -> what is heard in the first seconds of every chapter, beside its title; plus length, loudness and tags"""
import json,os,re,subprocess,sys,tempfile,sherpa_onnx,soundfile as sf
f=sys.argv[1]; D=os.environ.get("PARAKEET_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)),"sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8")
R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+"/encoder.int8.onnx",decoder=D+"/decoder.int8.onnx",joiner=D+"/joiner.int8.onnx",tokens=D+"/tokens.txt",num_threads=2,model_type="nemo_transducer")
I=json.loads(subprocess.run(["ffprobe","-v","error","-show_chapters","-show_format","-show_streams","-of","json",f],capture_output=True,text=True).stdout)
print({k:I["format"]["tags"].get(k) for k in ("title","album","artist","genre")},round(float(I["format"]["duration"])/60,1),"min",[ (s["codec_name"],s.get("sample_rate")) for s in I["streams"]],len(I["chapters"]),"chapters")
out=[]
with tempfile.TemporaryDirectory() as d:
    for c in I["chapters"]:
        subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(float(c["start_time"])),"-t","6","-i",f,"-ar","16000","-ac","1",d+"/a.wav"],check=True,stdin=subprocess.DEVNULL); a,sr=sf.read(d+"/a.wav",dtype="float32")
        s=R.create_stream(); s.accept_waveform(16000,a); R.decode_stream(s); print(f"{int(float(c['start_time'])//60)}:{int(float(c['start_time'])%60):02d} {c['tags']['title'][:60]} | {s.result.text[:90]}")
