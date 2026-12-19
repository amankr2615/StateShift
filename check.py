from score import *
import re
from build import schemas
def replay(prompt,naive=False):
 head,initial,*lines=prompt.splitlines()
 t=head.split('final ')[1].split()[0]
 domain=head.split()[2]
 s=json.loads(initial[9:])
 original=s[t].copy()
 prior={}
 for l in lines:
  tokens=re.findall(r'[A-Za-z0-9:]+',l.replace(': ', ' '))
  keys=[k for k in original if k in tokens]
  assert len(keys)==1,(l,keys)
  k=keys[0]
  names=[m for m in tokens if m in s]
  m=names[0]
  vals=[v for v in tokens if v in schemas[domain][k].split()]
  if naive:
   if vals:s[m][k]=vals[-1]
   continue
  if 'unspecified' in l or 'forgot which' in l:return {'clarify':k}
  if l.startswith(('Just considering','No go','Please ignore','Still debating','We ruled')) or l.endswith(('pending.','rejected.','declined.')):continue
  if l.startswith('Put '):
   s[m][k]=original[k] if ('original' in l or 'initial' in l) else prior[m,k]
   continue
  if l.startswith('Copy'):s[names[1]][k]=s[m][k];continue
  if l.startswith('Give'):s[m][k]=s[names[1]][k];continue
  if len(vals)==2:
   new,cond=vals if 'only if' in l else vals[::-1]
   if s[m][k]!=cond:continue
  else:new,=vals
  prior[m,k]=s[m][k]
  s[m][k]=new
 return s[t]
if __name__=='__main__':
 for split in ['train','dev','test']:
  rows=read(split)
  for x in rows:assert replay(x['prompt'])==json.loads(x['completion']),x
  print(split,len(rows),'verified')
  if split=='test':score(rows,[json.dumps(replay(x['prompt'],True)) for x in rows])
