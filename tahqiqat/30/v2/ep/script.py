import json,re,os
_T=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'voc.json')))
K=['0','1','2a','2b','3','4','5a','5b','5c','6','7','8a','8b','9']
_f=lambda s:re.sub('[\u064b-\u0650\u0652\u0670]','',s)      # sans voyelles, chadda gardée
S={i:[_f(l) for l in _T[k]] for i,k in enumerate(K)}
V={i:_T[k] for i,k in enumerate(K)}
GROUPS={k:[i] for i,k in enumerate(K)}
