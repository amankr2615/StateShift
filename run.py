"""python run.py MODEL_ID dev base.txt"""
from score import *
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM
model,split,path=sys.argv[1:]
tok=AutoTokenizer.from_pretrained(model)
lm=AutoModelForCausalLM.from_pretrained(model,device_map='auto',torch_dtype='auto').eval()
rows=read(split)
with torch.inference_mode(),open(path,'w') as f:
 for r in rows:
  s=tok.apply_chat_template([{'role':'user','content':r['prompt']}],tokenize=False,add_generation_prompt=True,enable_thinking=False)
  x=tok(s,return_tensors='pt',add_special_tokens=False).to(lm.device)
  y=lm.generate(**x,do_sample=False,max_new_tokens=96)
  print(tok.decode(y[0,x.input_ids.shape[1]:],skip_special_tokens=True).strip().replace('\n',' '),file=f,flush=True)
score(rows,open(path).read().splitlines())
