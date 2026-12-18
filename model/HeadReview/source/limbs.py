def limb_frame(a,d):return (-Z).rotation_difference((V(d)-V(a)).normalized()).to_matrix()
def arms(s):
    name='Port' if s<0 else 'Starboard'
    a=V((s*17.7,-1.45,65.6));d=V((s*22.8,.91 if s<0 else -1.2,48.5))
    w=V((s*22.1,-6.1 if s<0 else -9.2,31.43 if s<0 else 32.2))
    Batch(name+'.Mantle',pivot=a,parent='Torso')
    b.space(a)
    hub((0,0,0),X,5.74,11,'black',32)
    for x in (0,1.85,4.3):
        ring((s*x,0,0),X,5.92,5.41,1,'iron',32)
    gear((s*5.69,0,0),X*s,5.29,32)
    mantle(s)
    # bearing shoes tie both hydraulic rods back into the shoulder trunnion
    beam((s*1.1,-5.35,-9.37),(s*4.73,-5.35,-9.37),1.51,'blue',1.83)
    for i in (1.36,4.25):
        beam((s*i,-5.27,-9.67),(s*2,-1,-5.09),1.06,'iron',1.31)
    for k in range(5):
        x=s*(1.8+.54*k)
        pipe([(x,-3.5,-1.4),(x,-5,-2.43),(x+.94*s,-5.1,-5.51),(x+.48*s,-4.5,-8.4),(x,-3,-9.65)],.19)
    for j in (-1,1):
        for k in range(5):
            bolt((s*(6.48-.27*k),j*2.24,1.7+k*.86),.18,X*s)
    # external double hydraulic yokes
    for i in range(2):
        x=s*(1.22-i*2.34)
        ram((x,-5.97,-.1),(x+s*2.97,-5.4,-9.63),.69)
    Batch(name+'.Humerus',pivot=a,parent='Torso')
    b.space(a,limb_frame(a,d))
    L=(d-a).length
    hub((0,0,-L/2),Z,3.33,L,'black')
    for i in range(5):ring((0,0,-5.6-i*1.82),Z,3.77,3.17,.89,'iron')
    hull([(-13,7.28,7.16,0,0),(-12,8.7,8.61,0,0),(-9.6,8.3,8.8,0,0),(-7.9,6.9,7.97,0,0)],'blue')
    grille(0,-4.38,-10.5,5,2.91,7)
    for j in [-1,1]:
        ram((j*3.67,.62,-4.38),(j*3.58,.43,-14.1),.66)
        for k in range(3):pipe([(j*3.03,1+k*.55,-5),(j*4.45,1+k*.64,-7),(j*4.82,1+k*.58,-10),(j*4.24,1+k*.52,-13.5),(j*1.85,1,-16)],.18)
    elbow(s,L)
    hub((0,0,-L),X,3.89,9.2,'black',32)
    gear((-s*4.6,0,-L),-X*s,3.77)
    gear((s*4.6,0,-L),X*s,3.86)
    Batch(name+'.Gauntlet',pivot=d,parent=name+'.Humerus')
    b.space(d,limb_frame(d,w));L=(w-d).length
    hub((0,0,-L*.5),Z,3.67,L,'iron')
    gauntlet(L,s)
    for k in range(3):ring((0,0,-L+1.98-k*.94),Z,3.82-k*.18,3.16,.69,'steel' if k==1 else 'iron',16)
    b.space(w,limb_frame(d,w)@rot('Z',-s*16))
    fist(s)
def legs(s):
    name='Lead' if s<0 else 'Aft'
    hip=V((s*6.47,0,37.7));knee=V((s*8.43,-9.1 if s<0 else 1.3,20.05 if s<0 else 18.14));ankle=V((s*10,-11.85 if s<0 else 12.65,5 if s<0 else 3.26))
    Batch(name+'.Thigh',pivot=hip,parent='Spine')
    b.space(hip,limb_frame(hip,knee));L=(knee-hip).length
    hub((0,0,0),X,5.13,10.1,'black')
    gear((s*5.01,0,0),s*X,4.55)
    hub((0,0,-L/2),Z,4.18,L,'iron')
    thigh(L,s)
    for j in [-1,1]:
        ram((s*4.54,j*2.21,-3.3),(s*5.51,j*2.38,-L+1.09),.834)
        ram((j*2.8,4,-3),(j*2.68,4.2,-L),.86)
    hub((0,0,-L),X,4.63,10.99,'black',32)
    gear((-s*5.51,0,-L),-s*X,4.34,26)
    gear((s*5.41,0,-L),s*X,4.68,30)
    Batch(name+'.Shin',pivot=knee,parent=name+'.Thigh')
    b.space(knee,limb_frame(knee,ankle));L=(ankle-knee).length
    hub((0,0,-L*.5),Z,3.67,L,'black')
    for k in range(7):ring((0,0,-L+1+k*1.16),Z,4.16,3.54,.46,'steel')
    tibia(L,s)
    hub((0,0,-L),X,4,11,'iron')
    gear((s*5.54,0,-L),s*X,3.6)
    Batch(name+'.Keel',pivot=ankle,parent=name+'.Shin')
    b.space(ankle,rot('Z',s*14))
    tread(s)
