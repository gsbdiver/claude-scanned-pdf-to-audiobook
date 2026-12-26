import sys, zipfile, re, html
z = zipfile.ZipFile(sys.argv[1])
# read spine order from the OPF if present, else sorted xhtml
names = [n for n in z.namelist() if n.endswith(('.xhtml','.html','.htm'))]
def order(n):
    m = re.search(r'(\d+)', n.rsplit('/',1)[-1]); return (0,int(m.group(1))) if m else (1,n)
names.sort(key=order)
out=[]
for n in names:
    t = z.read(n).decode('utf-8','replace')
    t = re.sub(r'(?is)<head.*?</head>','',t)
    t = re.sub(r'(?is)<(script|style).*?</\1>','',t)
    t = re.sub(r'(?i)</(p|div|h[1-6]|li|br)\s*>', '\n', t)
    t = re.sub(r'(?i)<h([1-6])[^>]*>', lambda m:'\n'+'#'*int(m.group(1))+' ', t)
    t = re.sub(r'<[^>]+>',' ',t)
    t = html.unescape(t)
    t = re.sub(r'[ \t]+',' ',t)
    t = re.sub(r'\n\s*\n\s*\n+','\n\n',t)
    out.append(t.strip())
open(sys.argv[2],'w',encoding='utf-8').write("\n\n".join(out))
