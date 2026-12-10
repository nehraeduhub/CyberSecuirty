import json,sys
a=json.load(open(f"src/{sys.argv[1]}.json"));s=int(sys.argv[2]) if len(sys.argv)>2 else 0;e=int(sys.argv[3]) if len(sys.argv)>3 else len(a)
for i in range(s,min(e,len(a))):print(i,json.dumps(a[i],ensure_ascii=False))
