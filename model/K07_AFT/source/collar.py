"""Armoured cowl, socketed cold-white centre guide and moving helmet strip."""
def bow(z,w,depth,rake,drop=0,lo=-1,hi=1,sub=20):
    return [(w*t,depth-rake*t*t,z-drop*t*t) for t in (lo+(hi-lo)*j/sub for j in range(sub+1))]
def shield():
    begin('Nape / Breakwater shield',book=BOOK2)
    r=[(71.01,4.92,6.54,1.41,.22),(74.92,4.61,5.54,1.43,.41),
       (78.11,4.49,4.01,1.72,.65),(80.47,4.18,3.17,1.91,.82),
       (80.96,4,2.94,1.87,.91)]
    sheet([bow(*q) for q in r],(0,-1.82,-.11),'coat','rib')
    # Rolled storm lip, visible in strict side elevation.
    sheet([bow(80.37,4.24,3.25,1.94,.8),bow(80.89,4.14,3.12,1.95,.94),
           bow(81.09,3.9,2.85,1.83,.91)],(0,-2.1,-.04),'satin','titan')
    # Inner gusset and horizontal shiplap transition to the existing thorax.
    hull([(69.8,0,3.56,8.41,6.86),(72.64,0,3.91,8.97,5.84),
          (74.35,0,3.95,7.95,4.91),(76.11,0,3,5.85,3.15)],'armor')
    finish(.085,3)
def guard(s):
    begin(name(s)+' / Nape scales',book=BOOK2,side=s)
    for i,r in enumerate([
        [(80.41,4.16,3.39,1.91,.84),(79.64,4.34,3.74,1.87,.9),(78.09,4.54,4.36,1.70,.96)],
        [(77.95,4.55,4.42,1.69,.97),(77.31,4.66,4.83,1.67,.93),(76.49,4.66,5.17,1.51,.64)],
        [(76.36,4.67,5.22,1.5,.615),(75.54,4.79,5.72,1.52,.68),(74.98,4.67,5.92,1.4,.68)]]):
        sheet([bow(*line,lo=.124,hi=.989,sub=9) for line in r],(0,-.51,-.19),'armor' if i!=1 else 'satin','rib')
    # Triangular side cheek is thicker below the rim.
    sheet([[(3.65,.16,80.15),(4.23,1.46,79.74),(4.06,1.78,79.42)],
           [(4.25,.03,77.42),(4.83,1.48,77.64),(4.59,3.21,77.11)],
           [(4.57,1.29,74.09),(5.36,3.66,73.3),(4.76,5.04,72.88)]],
          (-.81,.14,-.11),'armor','titan')
    # Cut the silhouette at the cheek with an actuated hinge.
    q=V((4.54,1.79,77.09))
    drum(q,X,.784,.96,'void',36)
    rim(q+.464*X,X,.704,.423,.234,'rib')
    drum(q+.496*X,X,.374,.204,'titan',16)
    finish(.038,3)
def edging(s):
    begin(name(s)+' / Nape retainers',book=BOOK2,side=s)
    for z,w,y,r,d in [(80.04,4.22,3.536,1.885,.845),(77.67,4.65,4.56,1.66,.94),(75.5,4.8,5.74,1.51,.67)]:
        for j in (.195,.391,.826,.923):
            q=V((w*j,y-r*j*j,z-d*j*j))
            bolt(q+Y*.005,(2*r*j/w,1,.4),.071,'alloy')
    for i in range(4):
        t=.274*i
        a=V((1.37,3.48+t*.4,79.58-t));b=V((3.26,2.67+t*.405,79.15-t))
        pipe(a,b,.106,'void',10);pipe(a+Z*.061+Y*.04,b+Z*.061+Y*.04,.044,'rib',10)
    bolts((5.114,1.79,77.09),X,.56,8,.061,'alloy')
    finish(.011,2)
def ribstrip(pts,width,thick,direction,mat):
    a=V(direction)
    sheet([[V(p)-X*width/2,V(p)+X*width/2] for p in pts],a*thick,mat,'void')
def brow():
    begin('Nape / Running light',book=BOOK2)
    chain=[(0,2.902,81.13),(0,3.16,80.98),(0,3.412,80.48),
           (0,4.395,78.09),(0,5.74,75.61),(0,6.065,75.07),(0,7.46,73.92),(0,8.27,72.51)]
    def isolate(pts,dist):
        path=[V(q) for q in pts]
        path[0]+=dist*(path[1]-path[0]).normalized()
        path[-1]+=dist*(path[-2]-path[-1]).normalized()
        return path
    ribstrip(chain,.865,.642,-Y,'rib')
    ribstrip([V(p)+Y*.069 for p in isolate(chain,.06)],.39,.157,-Y,'void')
    ribstrip([V(p)+Y*.104 for p in isolate(chain,.104)],.111,.086,-Y,'white')
    for d in (-1,1):
        hose([V(p)+X*d*.335 for p in chain],.063,'alloy',10,2)
    # Guide continues over the crown; a break at the swivel isolates the rotating head.
    cap=[(0,.728,81.071),(0,2.833,81.181),(0,3.002,81.117)]
    ribstrip(cap,.517,.23,-Z,'coat')
    ribstrip([V(p)+.029*Z for p in isolate(cap,.055)],.115,.054,-Z,'white')
    finish(.01,2)
    begin('Bridge / Crown tracer','Bridge',BOOK2)
    chain=[(0,-6.659,79.355),(0,-5.243,79.692),(0,-2.958,79.781),(0,-1.282,79.692)]
    ribstrip(chain,.325,.192,-Z,'void')
    ribstrip([V(p)+Z*.019 for p in isolate(chain,.057)],.082,.066,-Z,'white')
    finish(.009,2)
