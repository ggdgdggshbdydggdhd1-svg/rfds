"""S00 projected event interpreter. The caller certifies event timing and card support."""
from dataclasses import dataclass, field, asdict
from copy import deepcopy
import re

SEATS = 'AB'
SITES = 'LR'

class Unsupported(ValueError):
    pass

def require(ok, why):
    if not ok:
        raise Unsupported(why)

@dataclass
class State:
    points: list = field(default_factory=lambda: [0, 0])
    marks: list = field(default_factory=lambda: ['', ''])
    owner: str = '--'
    deck: list = field(default_factory=lambda: [2, 2])
    trash: list = field(default_factory=lambda: [0, 0])
    turn: str = 'A'
    draws: list = field(default_factory=lambda: [0, 0])
    burns: list = field(default_factory=lambda: [0, 0])
    triggers: int = 0
    outcome: str = 'open'

    def validate(self):
        require(all(len(x)==2 for x in (self.points,self.marks,self.deck,self.trash,self.draws,self.burns)), 'arity')
        require(all(type(x) is int and x>=0 for x in self.points+self.deck+self.trash+self.draws+self.burns), 'counts')
        require(all(d+t<=39 for d,t in zip(self.deck,self.trash)), 'stock')
        require(all(x in ('','L','R','LR') for x in self.marks), 'ledger')
        require(len(self.owner)==2 and set(self.owner)<=set('-AB') and self.turn in ('A','B'), 'control')

    def leader(self,i):
        return self.points[i]>=8 and self.points[i]>self.points[1-i]

    def draw(self,i,n,log):
        # Each call is one instruction. Identity-blind quotient of all recycle orders.
        k=0
        while n:
            take=min(n,self.deck[i])
            if take:
                self.deck[i]-=take
                self.draws[i]+=take
                n-=take
                log.append(['414', 'draw',SEATS[i],take])
            if not n:
                return
            k+=1
            self.burns[i]+=1
            self.deck[i],self.trash[i]=self.trash[i],0
            self.points[1-i]+=1
            log.append(['432.2','recycle_then_award',self.deck[i],SEATS[1-i],self.points[1-i],k])
            if k>1 and self.leader(1-i):
                self.outcome=SEATS[1-i]+'.immediate'
                log.append(['432.3.c.1',self.outcome])
                return

    def apply(self,event):
        self.validate()
        require(self.outcome=='open','after terminal')
        log=[]
        if event=='K':
            for i in range(2):
                if self.leader(i):
                    self.outcome=SEATS[i]+'.cleanup'
            return [['323.1',self.outcome]]
        if event in ('NA','NB'):
            require(self.turn!=event[1],'turn order outside support')
            self.turn=event[1]
            self.marks=['','']
            return [['472','reset',self.turn]]
        require(re.fullmatch(r'[AB]([CHX][LR]|[DGQ][1-9][0-9]?|I)',event), 'unsupported event')
        p,op,x=event[0],event[1],event[2:]
        i=SEATS.index(p)
        if op=='I':
            self.outcome=p+'.effect'
            return [['195',self.outcome]]
        if op in 'DGQ':
            n=int(x)
            require(n<=39,'request bound')
            if op=='D':
                self.draw(i,n,log)
            elif op=='G':
                self.points[i]+=n
                log.append(['194.1.c','gain',p,n])
            else:
                log.append(['432.1.c','look',p,min(n,self.deck[i])])
            return log
        j=SITES.index(x)
        if op=='X':
            require(self.owner[j]==p,'not controlled')
            self.owner=self.owner[:j]+'-'+self.owner[j+1:]
            return [['323.5','vacated',x]]
        if op=='H':
            require(self.turn==p and self.owner[j]==p,'hold premise')
        else:
            require(self.owner[j]!=p,'control already established')
            self.owner=self.owner[:j]+p+self.owner[j+1:]
            log.append(['471.1','control',p,x])
        if x in self.marks[i]:
            return log+[['472','already_scored',p,x]]
        self.marks[i]=''.join(sorted(self.marks[i]+x))
        log.append(['471','score',p,op,x])
        if op=='C' and self.points[i]>=7 and self.marks[i]!='LR':
            log.append(['473.1.b.1','draw_instead'])
            self.draw(i,1,log)
        else:
            self.points[i]+=1
            log.append(['473.1','point',p,self.points[i]])
        if self.outcome=='open':
            self.triggers+=1
            log.append(['473.2','trigger_window',op,p,x])
        return log

def replay(start,events):
    """K is supplied at the actual cleanup, never inferred from points."""
    state=deepcopy(start)
    state.validate()
    events=events.split() if isinstance(events,str) else list(events)
    require(len(events)<=32,'step bound')
    trace=[]
    for event in events:
        if state.outcome!='open':
            break
        log=state.apply(event)
        trace.append(dict(event=event,log=log,after=asdict(state)))
    return state,trace

def basic_bound(points,marks='',remaining=None):
    """Ordinary site points only. Does not bound effects or Burn Out."""
    require(type(points) is int and points>=0 and marks in ('','L','R','LR'),'bound')
    fresh=set(SITES)-set(marks)
    if remaining is not None:
        require(set(remaining)<=set(SITES),'sites')
        fresh.intersection_update(remaining)
    return points+len(fresh)
