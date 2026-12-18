"""Recessed pressure turbine. Existing Y-axis rotor remains on its animated object."""
R=pos('Turbine');N=-Y
def polar(a,r,d):
    return R+V((r*sin(radians(a)),-d,r*cos(radians(a))))
def annulus(a,b,rows,m,k=8):
    loft([[polar(a+(b-a)*i/k,r,d) for r,d in rows] for i in range(k+1)],m)
def rotor():
    begin('Induction wheel',0,own='Turbine')
    drum(R-.57*N,N,.773,.869,'rib',36)
    turned(R,N,[(3.205,-.326),(3.302,-.172),(3.288,.049),(2.956,.062),(1.38,.109),(.987,.1)],['void','rib','bronze','oxide','fire'],96)
    rim(R+.103*N,N,3.214,3.086,.181,'coat',96)
    for i in range(24):
        a=i*15
        # Curved hollow vane shadows cut through the warm diffuser.
        loft([[polar(a+w,r,z),polar(a+w+span,r,z),polar(a+w+span*.81,r,d-.047),polar(a+w+span*.08,r,d)] for r,w,span,z,d in [(1.11,0,7.19,.005,.365),(1.48,5.3,6.36,.073,.461),(2.19,9.15,4.8,.034,.519),(2.786,9.94,4.27,.027,.583),(3.204,9.02,5.18,.072,.614)]],['bronze','coat','armor','rib'])
        loft([[polar(a+w,r,.024),polar(a+w+span,r,.024),polar(a+w+span-.28,r,d),polar(a+w+.21,r,d+.077)] for r,w,span,d in [(1.286,9.64,5.432,.121),(1.702,13.319,7.462,.183),(2.307,15.145,7.976,.141),(2.841,15.275,5.733,.106),(3.094,16.009,2.696,.108)]],['fire','vane','vane','oxide'])
        loft([[polar(a+w,r,.054),polar(a+w+span,r,.065),polar(a+w+span-.087,r,d),polar(a+w+.161,r,d+.043)] for r,w,span,d in [(1.296,10.73,2.77,.223),(1.764,15.463,3.52,.291),(2.153,17.329,2.934,.253),(2.671,18.603,1.039,.211)]],'fire')
    turned(R,N,[(1.28,-.045),(1.345,.19),(1.31,.416),(1.184,.528),(.959,.529),(.885,.387),(.825,.104)],['void','rib','coat','titan','bronze','void','bronze'],56,True)
    rim(R+.539*N,N,1.196,1.149,.079,'bronze',64)
    for i in range(18):
        a=i*20
        annulus(a+.977,a+11,[(.787,.253),(.871,.253),(.994,.532),(.947,.593),(.833,.598)],'armor',3)
    turned(R,N,[(.848,.064),(.861,.327),(.809,.521),(.679,.578),(.593,.623),(.44,.689),(.236,.725)],['bronze','fire','fire','amber','heart','heart'],48)
    rim(R+.54*N,N,.787,.745,.106,'bronze',56)
    for j in range(12):
        t=j*30
        annulus(t+1.6,t+23.417,[(.642,.504),(.773,.486),(.762,.592),(.694,.651),(.641,.617)],'coat',4)
    drum(R+.685*N,N,.34,.103,'heart',40)
    end(.016,False,2)
def chamber():
    begin('Pressure vessel',0,pivot=R)
    turned(R,N,[(4.232,-2.92),(4.828,-1.762),(4.912,-.536),(4.436,.487),(3.942,.88),(3.517,.904),(3.36,.475),(3.325,-.632),(2.92,-1.344)],['coat','armor','rib','armor','coat','void','bronze','coat','void'],88,True)
    drum(R-.81*N,N,3.753,.921,'void',84)
    for k in range(3):
        rim(R+N*(.092+k*.167),N,3.43,3.31,.096,'titan' if k==2 else 'rib',80)
    end(.033,True)
    begin('Throat seal',0,pivot=R)
    turned(R,N,[(3.92,.3),(3.921,.975),(3.863,1.184),(3.724,1.277),(3.492,1.277),(3.383,1.154),(3.347,.886),(3.342,.473)],['void','armor','rib','titan','coat','rib','void','void'],96,True)
    rim(R+1.249*N,N,3.667,3.619,.102,'alloy',96)
    rim(R+.734*N,N,3.391,3.282,.122,'bronze',96)
    for k in range(12):
        a=30*k
        annulus(a+.626,a+29.374,[(3.794,.712),(4.147,.611),(4.189,.868),(4.069,1.166),(3.958,1.207),(3.85,1.133)],'armor' if k%3 else 'satin',7)
        for t in [a+5,a+25]:
            inset_bolt(polar(t,3.984,1.186),N,.071,'titan')
    end(.016,True,2)
    begin('Rotor locks',0,pivot=R)
    for k in range(8):
        a=22.5+k*45
        annulus(a-3.07,a+3.07,[(3.178,.724),(3.469,.693),(3.487,1.031),(3.254,1.052)],'coat',3)
        bolt(polar(a,3.347,1.036),N,.071,'titan')
    end(.012,False,2)
def nacelle():
    begin('Sternum cowl',0,pivot=R)
    # Fold the opening back into the breast. Broader lower corners and a deep swallow-tail.
    for a,b in [(-25,25),(25.62,60.86),(61.51,96.24),(96.91,126.39),(127.06,161.4),(162.09,197.91),(198.6,232.94),(233.61,263.09),(263.76,298.49),(299.14,334.38)]:
        rings=[]
        for i in range(11):
            q=a+(b-a)*i/10;t=radians(q)
            edge=5.07+.54*abs(cos(t))+.203*max(0,-cos(t))+.229*sin(2*t)**2
            d=.03-.372*abs(cos(t))-.167*max(0,-cos(t))
            rings.append([polar(q,r,x) for r,x in [(4.029,-.743),(4.05,.717),(4.161,1.037),(4.397,.978),(4.7,.826),(edge-.183,d+.276),(edge,d),(edge-.177,d-1.465)]])
        loft(rings,'satin' if a in [96.91,233.61] else 'armor')
    end(.039,True)
    begin('Cowl dogs',0,pivot=R)
    for a in [0,90,180,270]:
        annulus(a-3.931,a+3.931,[(4.074,.659),(4.147,1.094),(4.455,1.029),(4.602,.949),(4.639,.488)],'coat',4)
        inset_bolt(polar(a,4.323,1.054),N,.101)
    for a in (32.4,56,66.32,102.261,152.74,207.26,257.739,293.68,304,327.6):
        inset_bolt(polar(a,4.328,.981),N,.088,'rib')
    end(.009,False,2)
