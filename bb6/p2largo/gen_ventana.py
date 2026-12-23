import sys
M="1RB0LD0LC0RE1LA0RD0RB0LD1RC1RF1RA---"
T={}
for i in range(12):
    p=M[3*i:3*i+3];T['ABCDEF'[i//2],i%2]=None if p=='---' else (int(p[0]),p[1],p[2])
def tp(cells,end):
    return ''.join('cons %s ('%('true' if c else 'false') for c in cells)+end+')'*len(cells)
ctr=[0]
def fr(p):ctr[0]+=1;return p+str(ctr[0])
def gen(i,x,nq,name,absn=0):
    # script of calls with hypotheses. tapes: normal calls give fresh tapes
    out=[]
    tapes=['L'];hy=[]
    hdr='theorem %s (L L1 X X2 R : Tape) '%name
    hdr+='(hp : Pn Q0 %d L L1) '%i
    if x: hdr+='(h : Brk .%s L1 X) (hq : Pn Q2 %d X X2) '%(x,nq)
    hdr+=':\n    ∃ n l\' s, 0 < n ∧ steps n ⟨wp L, cons false (cons true (cons true R)), .C⟩ = some ⟨l\', cons true (cons true (cons true R)), s⟩ ∧\n      Fin l\' s := by\n'
    # unpack
    names=['L']
    pre=''
    if i==1: pre+='  have e1 := pn1 hp\n';q0=[('e1','L','L1')]
    elif i==2: pre+='  obtain ⟨M1, e1, e2⟩ := pn2 hp\n';q0=[('e1','L','M1'),('e2','M1','L1')]
    else: pre+='  have e0 : L = L1 := hp\n  subst e0\n';q0=[]
    lastL='L1' if i else 'L'
    q2=[];cur='X'
    if nq:
        ns=['N%d'%j for j in range(1,nq)]+['X2']
        pat='';
        pre+='  obtain ⟨'+', '.join('N%d, f%d'%(j,j) for j in range(1,nq+1))+', ez⟩ := hq\n'
        pre+='  have ez\' : N%d = X2 := ez\n  subst ez\'\n'%nq
        for j in range(1,nq+1):
            q2.append(('f%d'%j,cur,'N%d'%j));cur='N%d'%j
    else: pre+='  have ez : X = X2 := hq\n  subst ez\n'
    lines=[]
    def run(l,lt,r,q,ind,chain,calls,brk,iq0,iq2,phase):
        # l local, lt tape name; phase: 'Q0' idx
        pad='  '*ind
        l0,r0,s0=list(l),list(r),q;n=0
        while True:
            t=T[q,r[0]];assert t
            w,d,q2_=t;n+=1
            if d=='R':
                l=[w]+l;r=r[1:];q=q2_
            elif l:
                r=[l[0],w]+r[1:];l=l[1:];q=q2_
            else:
                # call entering lt
                rr=[w]+r[1:]
                h=fr('h');
                lines.append(pad+'have %s : steps %d ⟨%s, %s, .%s⟩ = some ⟨tail %s, cons (%s 0) (%s), .%s⟩ := rfl'%(h,n,tp(l0,lt),tp(r0,'R'),s0,lt,lt,tp(rr,'R'),q2_))
                ch=chain+[h]
                def use(hyp,newt,a,ind2,ph,b,j0,j2):
                    c=fr('c');m=fr('n')
                    lines.append('  '*ind2+'obtain ⟨%s, %s⟩ := %s (%s)'%(m,c,hyp,tp(rr,'R')))
                    run([],newt,rr,a,ind2,ch+[c],calls,b,j0,j2,ph)
                if phase=='Q0':
                    if iq0<len(q0):
                        e,A,B=q0[iq0]
                        if q2_=='D':use(e+'.1',lt,'B',ind,'Q0',brk,iq0,iq2)
                        elif q2_=='C' :
                            if lt.startswith('Lm'):
                                use('b'+lt[2:],B,'E',ind,'Q0',brk,iq0+1,iq2)
                            else:
                                k=fr('')
                                lines.append(pad+'rcases %s.2 with a%s | ⟨Lm%s, a%s, b%s⟩'%(e,k,k,k,k))
                                lines.append(pad+'· skip');use('a'+k,B,'E',ind+1,'Q0',brk,iq0+1,iq2)
                                lines.append(pad+'· skip');use('a'+k,'Lm'+k,'B',ind+1,'Q0',brk,iq0,iq2)
                        else: raise Exception(q2_)
                    else:
                        if q2_=='D':use('h.1',lt,'B',ind,'Q0',brk,iq0,iq2)
                        elif q2_=='C':use('h.2','X',x,ind,'Q2',brk,iq0,iq2)
                        else:raise Exception
                else:
                    if x=='D':raise Exception('post D')
                    e,A,B=q2[iq2]
                    use(e+('.1' if q2_=='A' else '.2'),B,'C',ind,'Q2',brk,iq0,iq2+1)
                return
            if (phase=='Q2') and len(l)==4 and len(r)==3+0 and r==[1,1,1]:
                h=fr('h')
                lines.append(pad+'have %s : steps %d ⟨%s, %s, .%s⟩ = some ⟨%s, %s, .%s⟩ := rfl'%(h,n,tp(l0,lt),tp(r0,'R'),s0,tp(l,lt),tp(r,'R'),q))
                ch=chain+[h];e=ch[0]
                for z in ch[1:]:e='sx (%s) %s'%(e,z)
                lines.append(pad+'refine ⟨_, _, _, ?_, %s, by simp [Fin, TM.cons]⟩; omega'%e)
                return
    run([1,0,1,1],'L',[0,1,1],'C',1,[],0,0,0,0,'Q0')
    return hdr+pre+'\n'.join(lines)+'\n'
cases=[(0,'F',0),(0,'C',1),(1,'D',0),(1,'F',2),(1,'C',2),(2,'D',0),(2,'F',5),(2,'C',5)]
body=''.join(gen(i,x,n,'win_%d_%s'%(i,x))+'\n' for i,x,n in cases)
head=open(sys.argv[1]).read()
open(sys.argv[2],'w').write(head+body+'end H122751\n')
