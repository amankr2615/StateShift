import random,json,collections
r=random.Random(619)
schemas={
'meeting':dict(day='Mon Tue Wed Thu Fri',room='Oak Elm Pine Cedar Birch',host='Isha Ravi Tom Ana Ali'),
'order':dict(size='XS S M L XL',color='blue red green black white',shipping='express standard economy overnight pickup'),
'ticket':dict(priority='urgent high normal low deferred',owner='Dev Lee Nia Sam Jo',queue='sales tech billing support returns'),
'trip':dict(city='Pune Patna Delhi Kochi Mumbai',seat='1A 3B 6C 9D 12E',meal='vegan regular vegetarian kosher halal'),
'project':dict(lead='Mina Ben Ava Sid Roy',phase='design review build pilot launch',region='east west north south central'),
'parcel':dict(depot='Hill Lake Bay Park Gate',carrier='Fox Jet Swift Air Rail',slot='08:00 11:00 13:00 16:00 19:00')}
ops=['approval','scope','rollback','ambiguity','condition','copy']
def dump(x):return json.dumps(x,separators=(',',':'))
def answer(start,events,target):
 h={(m,k):[v] for m,s in start.items() for k,v in s.items()}
 for op,m,k,v in events:
  if op=='ask':return dict(clarify=k)
  a=h[m,k]
  if op=='set':a.append(v)
  elif op=='undo':a.pop()
  elif op=='reset':a.append(a[0])
  elif op=='copy':a.append(h[v,k][-1])
 return {k:h[target,k][-1] for k in start[target]}
def pair(i,split,bucket):
 j=i%6;kind=ops[j]
 dom=list(schemas)[(i//6)%(4 if bucket!='domain' else 2)+(4 if bucket=='domain' else 0)]
 vals={k:v.split() for k,v in schemas[dom].items()}
 names=r.sample(['Kite','Moon','Sun','Pear','Rose','Mint','Reef','Ash'] if split=='train' else ['Quartz','Nova','Vega','Lime','Flint','Echo'],3)
 t,b,c=r.sample(names,3); f=r.choice(list(vals))
 start={m:{k:r.choice(v) for k,v in vals.items()} for m in names}
 old,x,y,z,w=r.sample(vals[f],5)
 for m,v in zip([t,b,c],[old,x,y]):start[m][f]=v
 head=f"""Track these {dom} records. Return only the final {t} fields as flat JSON, copying values exactly. Apply confirmed edits only. Undo cancels the latest active edit to that field on that record. Original means the starting value. Copy uses the source at that moment. For an explicitly unspecified record that could affect {t}, return only {{"clarify":"<field name>"}}.
Initial: {dump(start)}"""
 novel=bucket=='phrasing'
 filler=[]
 def edit(m,k,v):
  p=r.choice(['Set {} {} to {}.','For {}, make the {} {}.','{} — switch {} to {} please.','Actually, {} needs {} = {}.'] if not novel else ['{} gets a revised {} of {}.','On {}, I want {} listed as {}.'])
  return p.format(m,k,v),('set',m,k,v)
 for _ in range(r.randint(10,16) if bucket=='long' else r.randint(3,6)):
  m=r.choice(names);k=r.choice([a for a in vals if a!=f]);v=r.choice(vals[k])
  if r.random()<.3:
   s=r.choice(['Just considering','No go on','Please ignore this idea for'] if not novel else ['Still debating','We ruled out'])
   filler.append((f'{s} {m}: {k} = {v}.',('hold',m,k,v)))
  else:filler.append(edit(m,k,v))
 pos=r.randrange(len(filler)+1)
 pre=filler[:pos];post=filler[pos:]
 if kind=='rollback':
  for val in [z,w]:pre.insert(r.randrange(len(pre)+1),edit(t,f,val))
 elif kind=='approval':post.insert(r.randrange(len(post)+1),edit(b,f,x if r.random()<.5 else w))
 elif kind=='copy':post.insert(r.randrange(len(post)+1),edit(b,f,w))
 for bit in [0,1]:
  m=[t,b][bit]
  if kind=='approval':
   word=(['accepted','declined'] if novel else r.choice([['approved','pending'],['confirmed','rejected']]))[bit] if bit==0 else alt
   if bit==0:alt={'accepted':'declined','approved':'pending','confirmed':'rejected'}[word]
   s=f'The request for {t} to change {f} to {z} was {word}.'
   e=(['set','hold'][bit],t,f,z)
  elif kind=='scope':
   s=f'Only {m} should switch {f} to {z}.' if not novel else f'Apply the new {f} ({z}) exclusively to {m}.'
   e=('set',m,f,z)
  elif kind=='rollback':
   word=(['preceding','initial'] if novel else ['previous','original'])[bit]
   s=f'Put {t} back to its {word} {f}.'
   e=(['undo','reset'][bit],t,f,None)
  elif kind=='ambiguity':
   s=(f'Change {t} {f} to {w}.' if not bit else f'Change {f} to {w} for one of {t} or {b}; which one is unspecified.')
   if novel:s=(f'{t} alone gets {w} for {f}.' if not bit else f'Either {b} or {t} needs {f} set to {w}. I forgot which.')
   e=(['set','ask'][bit],t,f,w)
  elif kind=='condition':
   v=[old,x][bit]
   s=f'For {t}, use {z} for {f} only if its current {f} is {v}.' if not novel else f'On {t}, replace {v} with {z} in {f} if present.'
   e=(['set','hold'][bit],t,f,z)
  else:
   v=[b,c][bit]
   s=f'Copy the current {f} from {v} to {t}.' if not novel else f'Give {t} the same {f} that {v} has right now.'
   e=('copy',t,f,v)
  log=pre+[(s,e)]+post
  events=[a for _,a in log]
  yield dict(pair=i,kind=kind,domain=dom,bucket=bucket,position=len(pre),length=len(log),target=t,start=start,events=events,prompt=head+'\n'+'\n'.join(a for a,_ in log),completion=dump(answer(start,events,t)))
if __name__=='__main__':
 seen=set()
 for split,n in [('train',3000),('dev',144),('test',480)]:
  rows=[]
  for i in range(n):
   bucket='standard' if split=='train' else ['standard','phrasing','long','domain'][(i//24)%4]
   if split=='dev':bucket=['standard','phrasing','long'][(i//24)%3]
   a,b=pair(i,split,bucket)
   assert a['completion']!=b['completion']
   assert sum(x!=y for x,y in zip(a['prompt'].splitlines(),b['prompt'].splitlines()))==1
   for row in [a,b]:
    assert row['prompt'] not in seen
    seen.add(row['prompt']);rows.append(row)
  r.shuffle(rows)
  with open(split+'.jsonl','w') as out:
   for row in rows:print(dump(row),file=out)
  if split=='train':
   with open('StateShift_v2.jsonl','w') as out:
    for row in rows:print(dump({k:row[k] for k in ['prompt','completion']}),file=out)
  print(split,len(rows),collections.Counter(x['bucket'] for x in rows))
