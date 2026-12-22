import re,json,sys
e=json.load(open('tools/expected.json',encoding='utf-8'))
for d in ('browser','python'):
    g=t=0
    for k,v in e.items():
        s=open(f'output/{d}/{k}.svg',encoding='utf-8').read();x=[re.sub('<[^>]+>','',m).strip() for m in re.findall(r'<text[^>]*>(.*?)</text>',s,re.S)]
        miss=[a for a in v['texts'] if a not in x];g+=len(v['texts'])-len(miss);t+=len(v['texts']);print(d,k,len(v['texts'])-len(miss),'/',len(v['texts']),'少了',miss,'多了',[a for a in x if a not in v['texts']])
    print(d,'合計',g,'/',t)
