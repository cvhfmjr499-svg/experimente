import csv,json
r=list(csv.DictReader(open('analysis/frames.csv')))
L=[float(x['luma']) for x in r]
B=12.8; vis=[l>B+0.4 for l in L[:844]]
slides=[];i=0
while i<844:
    if vis[i]:
        j=i
        while j+1<844 and vis[j+1]: j+=1
        slides.append([i,j]); i=j+1
    else: i+=1
out=[]
for n,(s,e) in enumerate(slides,1):
    seg=L[s:e+1]
    
    ie=next(k for k in range(s+3,e) if L[k+3]-L[k]<1.0)
    os_=max(k for k in range(s,e-3) if L[k]-L[k+3]<1.0)
    pin=L[ie]; pout=L[os_]
    out.append(dict(slide=n,first_visible=s,fade_in_end=ie,fade_out_start=os_,last_visible=e,
      fade_in_frames=ie-s+1,hold_frames=os_-ie-1,fade_out_frames=e-os_+1,plateau_luma=round(sum(L[ie:os_+1])/(os_-ie+1),1),
      alpha_in=[round(min(1,(L[k]-B)/(pin-B)),3) for k in range(s,ie+1)],
      alpha_out=[round(max(0,min(1,(L[k]-B)/(pout-B))),3) for k in range(os_,e+1)]))
json.dump(out,open('analysis/slides.json','w'),indent=1)
for o in out: print({k:v for k,v in o.items() if not k.startswith('alpha')})
