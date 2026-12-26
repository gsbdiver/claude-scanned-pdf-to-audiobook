"""hetero.py SCRIPT.json -- words with one spelling and two sounds (use, lead, close, record, present, progress, bases ...): which sound the voice will give
each, and where. Writes hetero.json with the neighbors of every one. Read it before recording and give the right sound in say_project.py together with the
next word ("presents proposals"). In 3.5 hours of audio 14 of them were wrong, "shell our bases" as the plural of basis among them."""
import json,re,sys,collections
S=json.load(open(sys.argv[1] if len(sys.argv)>1 else "book.json",encoding="utf-8"))
H=set("""use uses used close closely lead leads live lives read record records object objects conduct conducts contract contracts content contents separate estimate estimates present presents produce project projects increase increases minute refuse subject subjects transfer transfers deliberate appropriate moderate associate associates advocate advocates elaborate perfect permit permits progress progresses protest protests rebel rebels desert deserts invalid resume wind winds wound bases axes combine compound compounds compact conflict conflicts contrast escort exploit export exports import imports impact insert offset overthrow recall reject survey surveys suspect suspects upset upgrade house houses excuse abuse abuses misuse diffuse graduate graduates duplicate articulate approximate coordinate coordinates delegate delegates designate alternate intimate initiate legitimate predicate subordinate subordinates affect effect effects effected attribute attributes attributed contribute frequent content console converse convict defect defects defectors discount envelope entrance incline intern finance finances address addresses addressed bow buffet does dove job tear polish number row second sewer tier august ally allies allied august supplement supplements supplement detail details debut process processes program research reform reforms refund relay release relocate retreat revolt report reports support supports veto vetoed defense offense offensive cadre cadres route routes rations data status either neither often multiple anti semi economic direct directly directive finance status patent leisure schedule herb Polish lineage primarily necessarily controversy harass harassment dossier fief gauge genre naive preferable comparable irrevocable applicable formidable despicable hospitable lamentable reparable admirable exquisite
overall upgrade upgraded overrule overrides setup buildup build-up cutoff cut-off cutback takeover shakeup shake-up output input update offhand undertaking resolution coups coup corps cache suite depot depots junta junta's Junta debris regime regimes entente detente materiel liaison lieutenant colonel cooperative politic politics mobile hostile futile missile missiles fertile docile sterile versatile reconnaissance guerrilla guerrillas rendezvous echelon echelons bourgeois clientele elite envoy en route attache aide aides ration vis-a-vis staccato""".split())
out=collections.OrderedDict(); bad=0
for name,ev in S:
    cur=None; ph=[]
    items=[]
    for e in ev:
        if e[0]!="p": continue
        if e[2]: items.append([e[2],e[1]])
        elif items: items[-1][1]+=" "+e[1]
    for t,p in items:
        a=t.split(); b=p.split()
        if len(a)!=len(b): bad+=1; continue
        for i,(w,q) in enumerate(zip(a,b)):
            k=re.sub(r"[^A-Za-z'-]","",w); 
            if k.lower() in H or k in H:
                out.setdefault(k.lower(),collections.OrderedDict()).setdefault(re.sub(r"[.,;:?!\"“”()…—]","",q),[]).append(f"{name}: {' '.join(a[max(0,i-3):i])} [{w}] {' '.join(a[i+1:i+4])}")
print("phrases that do not line up:",bad)
for k in sorted(out):
    v=out[k]
    print(f"== {k}: "+"; ".join(f"{q} x{len(c)}" for q,c in v.items()))
json.dump(out,open("hetero.json","w"),ensure_ascii=False)
