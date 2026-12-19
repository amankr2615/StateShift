from score import read
import json,collections
rows=[x for x in read('train') if x['pair']<600]
sub=read('StateShift_1200')
assert len(sub)==len(rows)==1200
assert set(collections.Counter(x['pair'] for x in rows).values())=={2}
for x,y in zip(rows,sub):
 assert x['prompt']==y['prompt'] and json.loads(x['completion'])==json.loads(y['completion'])
assert not {x['prompt'] for x in rows}.intersection(x['prompt'] for x in read('dev')+read('test'))
print('Verified 600 complete pairs. No identical prompts across training subset and evaluation.')
for k in ['domain','kind']:print(collections.Counter(x[k] for x in rows))
