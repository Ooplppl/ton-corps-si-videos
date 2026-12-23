import json,bisect
_g=json.load(open('gestes.json'))
def _p(n):
    L=_g[n]; T=[x[0] for x in L]
    def f(t):
        i=min(max(bisect.bisect(T,t)-1,0),len(L)-2); u=min(max((t-T[i])/(T[i+1]-T[i]),0),1); return [a+(b-a)*u for a,b in zip(L[i][1:],L[i+1][1:])]
    return f
p1,p3=_p('p1'),_p('p3')
