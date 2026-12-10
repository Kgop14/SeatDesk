import math
def merge_sorted(a,b,key=lambda x:x):
    out=[]; i=j=0
    while i<len(a) and j<len(b):
        if key(a[i])<=key(b[j]): out.append(a[i]); i+=1
        else: out.append(b[j]); j+=1
    return out+a[i:]+b[j:]
def cosine_similarity(a,b):
    d=math.sqrt(sum(x*x for x in a)*sum(y*y for y in b)); return sum(x*y for x,y in zip(a,b))/d if d else 0.0
def second_highest_fare(fares):
    first=second=None
    for x in fares:
        if first is None or x>first: second,first=first,x
        elif x!=first and (second is None or x>second): second=x
    return second

def duplicate_bookings(bookings):
    counts={}
    for b in bookings:
        k=(b['passenger_id'],b['trip_id']); counts[k]=counts.get(k,0)+1
    return sorted(k for k,v in counts.items() if v>1)

#updated fares calculation algo adding routes based price 
# mapping using additional structure making it faster 
#step 1: create a dictionary to map routes to their prices



def pairs_for_budget_nested(fares,budget):
    pairs=[]; comparisons=0
    for i in range(len(fares)):
        for j in range(i+1,len(fares)):
            comparisons+=1
            if fares[i]+fares[j]==budget: pairs.append((i,j))
    return pairs,comparisons







def pairs_for_budget_hashed(fares,budget):
    seen={}; pairs=[]
    for j,x in enumerate(fares):
        pairs.extend((i,j) for i in seen.get(budget-x,[]))
        seen.setdefault(x,[]).append(j)
    return sorted(pairs),len(fares)
