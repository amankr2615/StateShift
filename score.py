import json,sys,collections
def read(split):return [json.loads(s) for s in open(split+'.jsonl')]
def score(rows,preds):
 assert len(rows)==len(preds)
 groups=collections.defaultdict(lambda:collections.defaultdict(list))
 tp=fp=fn=invalid=0
 for row,p in zip(rows,preds):
  g=json.loads(row['completion'])
  try:a=json.loads(p)
  except ValueError:a=None
  if type(a)!=dict:invalid+=1;a={}
  elif set(a) not in (set(row['start'][row['target']]),{'clarify'}):invalid+=1
  tp+=int('clarify' in g and a==g)
  fp+=int('clarify' in a and a!=g)
  fn+=int('clarify' in g and a!=g)
  for k in ['all',row['bucket'],row['kind']]:groups[k][row['pair']].append(a==g)
 for k,pairs in sorted(groups.items()):
  assert all(len(a)==2 for a in pairs.values())
  print(k,'exact',sum(map(sum,pairs.values())), '/',len(pairs)*2,'pairs',sum(map(all,pairs.values())),'/',len(pairs))
 print('invalid JSON/object keys',invalid,'clarification F1',round(2*tp/max(1,2*tp+fp+fn),4))
if __name__=='__main__':
 for path in sys.argv[2:]:print(path);score(read(sys.argv[1]),open(path).read().splitlines())
