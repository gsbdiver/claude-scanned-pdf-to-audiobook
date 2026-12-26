"""insert.py -- for a passage that was left out of a finished audiobook: speak it with render.py, bring it to the loudness of the book (pack.py's settings), encode it as .aac with the same rate and one channel, and put it in.
insert.py IN.m4b OUT.m4b TIME=PIECE.aac [TIME=PIECE.aac ...]   puts spoken pieces into a finished audiobook at the given second, in a pause; nothing else is encoded again.
The audio is copied frame by frame (AAC, 1,024 samples each), the chapter marks behind a piece move by its length, cover and titles are taken over. Needs ffmpeg and mutagen."""
import sys,os,json,subprocess,re,tempfile
src,out=sys.argv[1:3]; P=sorted((float(t),f) for t,f in (x.split("=",1) for x in sys.argv[3:]))
run=lambda *c: subprocess.run(c,check=True,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE).stdout
def frames(b):
    i=0; F=[]
    while i<len(b): F.append(i); i+=(b[i+3]&3)<<11|b[i+4]<<3|b[i+5]>>5
    assert i==len(b); return F+[i]
info=json.loads(run("ffprobe","-v","error","-show_chapters","-show_streams","-show_format","-of","json",src)); a=[s for s in info["streams"] if s["codec_type"]=="audio"][0]; SR=int(a["sample_rate"]); assert a["channels"]==1
with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(out))) as d:
    run("ffmpeg","-v","error","-i",src,"-map","0:a","-c","copy","-f","adts",d+"/a.aac"); b=open(d+"/a.aac","rb").read(); os.remove(d+"/a.aac"); F=frames(b); n0=len(F)-1
    S=[]; k0=0
    with open(d+"/n.aac","wb") as w:
        for t,f in P:
            k=round(t*SR/1024); p=open(f,"rb").read(); m=len(frames(p))-1; assert p[2:3]==b[2:3],"other sound format"
            w.write(b[F[k0]:F[k]]); w.write(p); k0=k; S.append((k*1024/SR,m*1024/SR))
        w.write(b[F[k0]:])
    del b
    shift=lambda t: t+sum(m for k,m in S if k<=t+.001)
    T=info["format"]["tags"]; total=(n0*1024/SR)+sum(m for k,m in S); L=[";FFMETADATA1"]+[x+"="+re.sub(r"([=;#\\])",r"\\\1",T[x]) for x in ("title","album","artist","genre") if x in T]; C=info["chapters"]
    for i,c in enumerate(C):
        e=shift(float(C[i+1]["start_time"])) if i<len(C)-1 else total
        L+=["[CHAPTER]","TIMEBASE=1/1000",f"START={round(shift(float(c['start_time']))*1000)}",f"END={round(e*1000)}","title="+re.sub(r"([=;#\\])",r"\\\1",c["tags"]["title"])]
    open(d+"/m.txt","w",encoding="utf-8").write("\n".join(L)+"\n")
    run("ffmpeg","-y","-v","error","-f","aac","-i",d+"/n.aac","-i",d+"/m.txt","-map","0:a","-map_metadata","1","-map_chapters","1","-c:a","copy","-movflags","+faststart","-f","mp4",d+"/o.m4b"); os.remove(d+"/n.aac")
    from mutagen.mp4 import MP4
    o=MP4(src); m=MP4(d+"/o.m4b")
    for k in ("covr","stik"):
        if k in o: m[k]=o[k]
    m.save(); os.replace(d+"/o.m4b",out)
print(os.path.basename(out),"was",round(n0*1024/SR,2),"s, is",round(total,2),"s; pieces",[(round(k,2),round(x,2)) for k,x in S],"chapters",len(C))
