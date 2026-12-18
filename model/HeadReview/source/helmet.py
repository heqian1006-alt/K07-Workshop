"""Pilot house Mk II. Reference coordinates: absolute transverse station, longitudinal station,
height below the sketch datum. One drawing unit is 14.7 mm. Fore is negative Y in Blender."""
import bmesh
hat='01B   /   HELMET     •     Mk II'
hinge=V((0,-4.5,70))
parts={}
def H(u,v,z):return V((u*.0148,-6.63-(v-1390)*.0147,80.36-(z-220)*.0147))
def group(name,r=.042):
    Batch(name,hat,hinge,'Torso' if name=='Bridge' else 'Bridge')
    parts[name]=r
def dress_head():
    for name,w in parts.items():
        ob=objs[name]
        if not w:continue
        bm=bmesh.new();bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(ob.data);bm.free();ob.data.update()
        m=ob.modifiers.new('Rolled edge','BEVEL');m.width=w;m.segments=3
        m.limit_method='ANGLE';m.angle_limit=radians(17);m.harden_normals=True
        m.use_clamp_overlap=False
        n=ob.modifiers.new('Plate normals','WEIGHTED_NORMAL');n.keep_sharp=True;n.weight=49
def cockpit_materials():
    # Coloured, laminated, lightly scratched pressure glazing.
    newmat('Lantern')
    p=node('TexCoord').outputs['Object']
    dust=noise(p,5.6,4)
    stripes=noise(vec(p,(1.19,.73,.086)),4.31,3)
    cloud=noise(p,.51,4)
    facing=node('LayerWeight').outputs['Facing']
    q=plus(mul(cloud,.7),mul(stripes,.31))
    pool=ramp(q,.33,.63)
    s=mix(pool,(.036,.097,.045,1),(.284,.501,.102,1))
    surface((.054,.157,.077,1),.34,ramp(dust,.31,.68,.079,.182),.96,.071,(dust,.13,.012))
    put(bs,'Emission Color',mix(ramp(facing,.036,.92),s,(.025,.072,.029,1)))
    # A second, recessed row of lights behind the curved pressure canopy. A Fresnel edge
    # and front clearcoat sit above it. Vertical falloff follows the V of the sill.
    cut=node('SeparateXYZ');put(cut,0,p)
    def absolute(v):return calc('ABSOLUTE',v,0)
    sx=mul(absolute(cut.outputs[0]),1/.797);sz=mul(cut.outputs[2],1/.595)
    from_sill=plus(sz,mul(sx,.27))
    band=plus(1.36,mul(plus(from_sill,-4.28),.183))
    dist=absolute(plus(plus(sx,mul(band,-1)),mul(plus(dust,-.5),.061)))
    fall=mul(ramp(from_sill,3.36,3.72),ramp(from_sill,4.53,4.02))
    haze=mul(ramp(dist,.63,0),ramp(from_sill,4.87,3.81))
    hot=mul(ramp(dist,.132,.052),fall)
    inner=mix(ramp(plus(dust,mul(cloud,.59)),.53,.94),(.009,.025,.012,1),(.087,.136,.035,1))
    inner=mix(haze,inner,(.292,.493,.125,1))
    inner=mix(hot,inner,(.923,1,.66,1))
    # Fine runoff and the grazing scratches catch the reflected sky.
    pits=ramp(noise(p,18.34,3),.621,.724)
    runs=ramp(noise(vec(p,(1,1,.087)),9.2,3),.639,.711)
    filmB=node('Bump')
    put(filmB,'Height',plus(mul(pits,.82),runs));put(filmB,'Distance',.016)
    put(filmB,'Strength',.286);put(bs,'Coat Normal',filmB.outputs[0])
    put(bs,'Emission Color',inner)
    put(bs,'Emission Strength',plus(plus(1.24,mul(haze,2.66)),mul(hot,5.92)))
    put(bs,'Roughness',ramp(dust,.34,.75,.091,.191))
    put(bs,'Coat Roughness',ramp(dust,.29,.66,.061,.144))
    put(bs,'IOR',1.51);layout()
    for name,c,rough,met in [('Slate',(.075,.105,.149),.321,.77),('Lacquer',(.045,.063,.093),.262,.78),('Spineplate',(.099,.135,.169),.344,.76)]:
        newmat(name)
        p=node('TexCoord').outputs['Object']
        blot=noise(p,1.4,5)
        f=noise(p,16,3)
        streak=noise(vec(p,(1,1,.163)),3.77,4)
        grain=noise(vec(p,(1,1.48,9.7)),4.26,2)
        wear=node('NewGeometry').outputs['Pointiness']
        bare=ramp(plus(mul(f,.137),wear),.603,.68)
        gash=mul(ramp(grain,.703,.802),ramp(blot,.29,.593))
        chip=calc('MAXIMUM',mul(bare,ramp(f,.24,.62)),gash)
        col=mix(ramp(plus(blot,mul(streak,.384)),.36,.951),rgb([v*.41 for v in c]),rgb([v*1.29 for v in c]))
        col=mix(chip,col,(.37,.384,.373,1))
        col=mix(mul(ramp(streak,.69,.755),ramp(blot,.44,.56)),col,(.135,.047,.019,1))
        wet=ramp(plus(streak,mul(f,.33)),.31,.998,.13,.329)
        surface(col,met,ramp(blot,.32,.71,rough-.054,rough+.174),.482,wet,(plus(mul(f,.64),plus(gash,mul(blot,1.12))),.36,.027))
        layout()
    for n,c,pwr in [('Pilot green',(.608,1,.218),7.46),('Pilot glass',(.818,1,.49),16.5),('Signal',(.98,.038,.005),4.4),('Locator',(.839,1,.623),3.8)]:
        emission(n,c,pwr)
if not clay:cockpit_materials()
def bridge():
    def at_(q):return H(side*q[0],q[1],q[2])
    def line(q,r=2,mat='gasket'):pipe([at_(v) for v in q],r*.0147,mat,8)
    def ribbon(grid,shift,mat='Slate',wall=None,smooth=False):
        # A thick two-sided custom profiled sheet, closed around all four edges.
        h=len(grid);w=len(grid[0])
        data=[at_(q) for row in grid for q in row];N=len(data)
        d=at_(shift)-H(0,0,0);idx=b.verts(data+[a+d for a in data])
        for i in range(h-1):
            for j in range(w-1):
                u=idx+i*w+j
                face=(u,u+1,u+1+w,u+w)
                b.face(face,mat,smooth);b.face(tuple(v+N for v in face[::-1]),wall or mat)
        ends=[idx+j for j in range(w)]+[idx+i*w+w-1 for i in range(1,h)]+[idx+(h-1)*w+i for i in range(w-2,-1,-1)]+[idx+i*w for i in range(h-2,0,-1)]
        for i,u in enumerate(ends):
            v=ends[(i+1)%len(ends)]
            b.face((u,u+N,v+N,v),wall or mat)
    def facet(points,offset,mat='Lacquer',edge=None):
        n=len(points);ps=[at_(q) for q in points]
        d=at_(offset)-H(0,0,0);idx=b.verts(ps+[p+d for p in ps])
        cap(idx,n,mat,True);cap(idx+n,n,mat);join(idx,idx+n,n,edge or mat)
    def sideplate(x,q,dep=31,mat='Slate'):facet([(x,y,z) for y,z in q],(-dep,0,0),mat)
    def riv(q,r=4.2,axis=None,inner='case'):
        p=at_(q);n=X*side if axis is None else axis
        hub(p,n,r*.017,.034,'gasket',18,.005);hub(p+n*.026,n,r*.011,.031,'tooth',12,.007)
        hub(p+n*.046,n,r*.0059,.014,inner,6,0)
    def trim(q,r=1.34):line(q,r,'tooth')
    # The core is quite narrow. All external silhouette comes from individual plates.
    group('Bridge',0)
    shell([(H(0,0,z).z,w*.0296,d*.0147,0,H(0,y,z).y) for z,w,d,y in [(950,63,145,1550),(873,132,314,1461),(769,174,491,1375),(667,206,534,1358),(519,223,568,1351),(452,198,488,1346),(379,156,367,1324),(331,107,264,1334)]],'gasket',.719,48,0)
    for i in range(4):
        v=H(0,1332,891+38*i);hub(v,Z,2.03-i*.053,.65,'black',44,.078)
        ring(v,Z,2.17-i*.055,1.9-i*.055,.17,'iron',48,.038)
    for side in [-1,1]:
        # segmented aft shell and cheek side understructure
        code='R' if side==1 else 'L'
        group(code+' 01   /   Temporal armour',.049)
        sideplate(212,[(1114,488),(1153,395),(1355,426),(1481,536),(1511,702),(1414,770),(1321,776),(1223,710),(1094,622)],92,'Lacquer')
        sideplate(224,[(1102,559),(1172,495),(1288,553),(1321,727),(1279,759),(1231,743),(1194,667),(1111,631)],67,'Slate')
        sideplate(218,[(1086,627),(1189,677),(1221,750),(1276,757),(1235,790),(1103,726),(1089,607)],86,'Lacquer')
        ribbon([
            [(177,1106,316),(184,1239,299),(198,1321,321)],
            [(219,1121,345),(235,1251,339),(240,1341,368)],
            [(230,1154,417),(245,1248,437),(244,1343,407)],
            [(215,1188,441),(238,1262,475),(236,1308,450)]],(-46,4,11),'Slate')
        ribbon([
            [(196,1327,307),(195,1403,329),(181,1480,362)],
            [(235,1344,359),(238,1407,373),(221,1479,405)],
            [(242,1358,391),(241,1409,401),(234,1461,422)]],(-38,-18,20),'Lacquer')
        ribbon([
            [(240,1342,401),(238,1437,418),(222,1494,433),(205,1569,460)],
            [(242,1364,459),(239,1437,475),(229,1497,493),(207,1548,498)],
            [(222,1387,476),(228,1441,500),(221,1494,516),(203,1546,529)]],(-34,-14,0),'Slate')
        # Angular crown taper and forward rake. Profile traced in three projections.
        group(code+' 02   /   Raked crown',.04)
        ribbon([
          [(0,1049,264),(51,1052,265),(101,1061,272)],
          [(0,1199,253),(62,1206,258),(107,1203,266)],
          [(0,1407,264),(64,1412,273),(106,1403,283)],
          [(0,1547,305),(63,1544,311),(106,1534,326)],
          [(0,1661,377),(47,1652,381),(88,1635,397)],
          [(0,1711,419),(42,1707,424),(64,1693,433)]
        ],(0,-15,49),'Spineplate')
        ribbon([
          [(0,1717,424),(43,1712,427),(62,1698,436)],
          [(0,1784,532),(49,1774,529),(65,1750,515)],
          [(0,1777,625),(39,1775,626),(62,1766,606)]
        ],(0,-57,6),'Slate','Lacquer')
        ribbon([
          [(103,1065,280),(153,1066,290),(189,1096,298),(216,1104,329)],
          [(107,1224,272),(161,1222,277),(201,1220,282),(222,1214,311)],
          [(110,1407,290),(162,1403,295),(201,1397,317),(235,1378,342)],
          [(109,1537,333),(154,1510,346),(187,1493,366),(220,1477,393)],
          [(91,1632,406),(125,1616,415),(164,1599,425),(202,1576,454)],
          [(67,1691,436),(111,1662,471),(168,1627,490),(203,1592,486)]
        ],(-19,-31,44),'Slate')
        ribbon([
          [(68,1691,443),(113,1664,481),(162,1631,503),(203,1599,493),(223,1512,457)],
          [(65,1748,519),(117,1721,525),(171,1674,526),(207,1584,517),(233,1483,489)],
          [(65,1767,604),(111,1746,586),(171,1692,554),(198,1610,526),(226,1494,519)]
        ],(-9,-45,22),'Lacquer')
        ribbon([
          [(0,1777,617),(42,1773,618),(108,1749,583),(171,1690,548),(200,1604,519),(225,1493,518)],
          [(0,1765,646),(37,1761,645),(107,1736,609),(169,1680,569),(203,1599,542),(218,1500,542)]
        ],(-4,-28,2),'gasket')
        # Side fins return to the rear of the crown.
        ribbon([
          [(182,1081,288),(201,1064,289),(205,1089,322)],
          [(194,1250,282),(206,1244,294),(236,1244,334)],
          [(196,1388,316),(224,1388,335),(243,1377,389)],
          [(187,1498,374),(214,1478,394),(231,1450,407)],
          [(188,1553,435),(205,1535,447),(213,1519,459)]
        ],(-16,-14,31),'Spineplate')
        # A single wraparound standing windshield, with a centre divider, sloping sill and two lobes.
        group(code+' 03   /   Pressure glass',.018)
        def pane(t):
            top=[(0,1747,644),(32,1745,641),(82,1730,617),(133,1702,586),(170,1667,563),(186,1615,550),(189,1549,540),(180,1506,539)]
            bottom=[(0,1731,696),(36,1730,697),(86,1708,750),(127,1672,694),(159,1621,673),(179,1572,655),(186,1515,615),(175,1496,575)]
            return [(x+(u-x)*t,y+(v-y)*t+9*sin(t*pi),z+(w-z)*t) for (x,y,z),(u,v,w) in zip(top,bottom)]
        ribbon([pane(t/6) for t in range(7)],(-3,-16,1),'Lantern','gasket',True)
        line(pane(0),7.5);line(pane(1),6.8)
        trim(pane(.94),2)
        line([row[0] for row in [pane(t/4) for t in range(5)]],1.51,'case')
        line([(132,1702,591),(141,1694,637),(129,1673,694)],1.75,'tooth')
        line([(163,1677,572),(164,1666,629),(151,1634,673)],1.1,'case')
        line([(174,1661,572),(174,1651,599)],3.55,'Pilot green')
        line([(182,1562,551),(184,1549,574)],3.27,'Pilot glass')
        line([(117,1687,683),(95,1707,703),(84,1710,721)],1.71,'Pilot green')
        # Recessed cheeks and mandibular side cassettes.
        group(code+' 04   /   Cheek',.047)
        ribbon([
          [(89,1709,755),(127,1674,694),(162,1624,673),(185,1577,648),(195,1513,611),(189,1485,535)],
          [(92,1691,793),(128,1664,743),(176,1607,699),(198,1553,675),(214,1488,626),(220,1462,534)],
          [(98,1658,816),(139,1623,782),(186,1566,749),(223,1496,711),(233,1459,655),(230,1423,566)]
        ],(-24,-18,11),'Slate')
        sideplate(224,[(1477,647),(1499,715),(1574,748),(1619,816),(1593,883),(1514,836),(1438,757)],37,'Lacquer')
        ribbon([
          [(149,1610,770),(182,1560,744),(223,1498,722)],
          [(149,1642,813),(212,1554,808),(234,1468,765)],
          [(134,1592,877),(191,1531,860),(205,1461,797)]
        ],(-34,-34,1),'Lacquer')
        ribbon([
          [(77,1672,828),(122,1642,808),(147,1599,844),(183,1547,859)],
          [(69,1695,907),(111,1674,912),(143,1620,917),(151,1565,904)],
          [(43,1667,950),(94,1651,949),(123,1621,944),(142,1564,913)]
        ],(-14,-58,-15),'Slate')
        # The forward cheek rail is split from the lower chin, as on the reference.
        group(code+' 05   /   Lower mask',.036)
        ribbon([
          [(0,1741,705),(38,1737,706),(88,1711,759)],
          [(0,1744,793),(38,1734,790),(95,1698,809)],
          [(0,1730,816),(38,1726,824),(84,1693,891)]
        ],(0,-79,4),'Lacquer')
        ribbon([
          [(0,1733,817),(31,1732,824),(66,1707,858)],
          [(0,1747,853),(36,1742,856),(71,1714,891)],
          [(0,1745,947),(54,1734,954),(64,1697,936)],
          [(0,1708,973),(43,1703,973),(54,1661,960)]
        ],(0,-89,-8),'Slate')
        facet([(0,1753,856),(11,1753,857),(20,1752,944),(0,1752,947)],(0,-12,0),'gasket')
        facet([(22,1750,909),(29,1748,895),(53,1740,937),(25,1749,936)],(0,-14,1),'case')
        facet([(30,1751,921),(32,1752,913),(43,1746,931),(31,1750,931)],(0,-9,0),'Signal')
        facet([(126,1664,873),(134,1665,875),(135,1658,895),(117,1672,901)],(0,-28,0),'Locator')

        # Forward-canted RF enclosures. Their silhouette, tilt and pin lights are deliberate.
        group(code+' 06   /   Receiver',.041)
        hub(at_((237,1352,604)),X,1.27,1.07,'gasket',36)
        sideplate(301,[(1257,555),(1298,535),(1387,534),(1429,574),(1424,685),(1370,751),(1304,788),(1291,768),(1337,704),(1292,689)],46,'Lacquer')
        sideplate(315,[(1261,583),(1283,554),(1393,553),(1429,599),(1413,648),(1381,664),(1302,652),(1273,632)],43,'Slate')
        sideplate(327,[(1298,584),(1323,574),(1378,577),(1398,602),(1392,636),(1373,647),(1319,641),(1302,626)],27,'case')
        sideplate(335,[(1314,599),(1327,587),(1371,587),(1384,600),(1379,630),(1366,637),(1324,630)],13,'Lacquer')
        ribbon([
          [(272,1212,297),(304,1227,298),(314,1286,302),(276,1300,313)],
          [(261,1279,541),(292,1281,550),(294,1370,546),(252,1384,537)],
          [(260,1315,575),(285,1304,572),(290,1393,563),(258,1406,559)]
        ],(-15,-4,0),'Slate')
        facet([(314,1246,333),(317,1276,336),(298,1363,529),(296,1310,541)],(-18,0,0),'gasket')
        facet([(312,1287,302),(283,1302,305),(263,1381,540),(290,1373,541)],(-15,-4,0),'Lacquer')
        line([(307,1243,318),(315,1278,321),(312,1294,347)],4.1,'Signal')
        line([(295,1300,317),(279,1305,319),(275,1312,351)],3.63,'Signal')
        line([(275,1434,586),(274,1434,606)],3.21,'Signal')
        line([(270,1417,655),(263,1410,702)],5.9,'cool')
        shaft(at_((304,1247,303)),at_((312,1227,219)),.075,'case',16,.046,.012)
        hub(at_((304,1247,298)),Z,.128,.19,'iron',16)
        for i in range(4):
            t=i/3
            line([(309-12*t,1263+58*t,368+142*t),(310-12*t,1290+66*t,368+142*t)],3.32,'gasket')
        # Bevelled fairing over the mandibular hydraulic cassette, vented tip.
        group(code+' 06b   /   Jaw hinge',.031)
        ribbon([
            [(137,1638,796),(154,1623,781),(190,1562,765),(209,1509,766)],
            [(123,1646,850),(148,1638,838),(182,1582,812),(211,1518,805)],
            [(141,1624,890),(159,1607,873),(184,1556,844),(201,1505,815)]],(-9,-40,0),'Slate')
        line([(128,1647,835),(143,1640,819),(173,1603,806),(202,1534,796)],2.7,'gasket')
        line([(138,1636,785),(157,1617,769),(182,1560,753)],2.1,'tooth')
        for j in range(4):
            a=at_((152+6*j,1629-8*j,818-6*j))
            shaft(a,a+V((side*.02,.12,-.258)),.029,'gasket',8)
        # Tail overhang, centre vent and split rear access door.
        group(code+' 07   /   Aft shell',.046)
        ribbon([
            [(0,1048,264),(82,1053,269),(159,1064,286),(190,1079,306)],
            [(0,1039,299),(98,1039,305),(163,1051,321),(199,1086,353)],
            [(0,1082,397),(95,1073,411),(158,1086,429),(210,1158,467)]
        ],(0,72,0),'Lacquer')
        ribbon([
            [(0,1077,395),(105,1081,404),(161,1094,438),(197,1135,452)],
            [(0,1052,506),(105,1054,508),(153,1077,480),(191,1117,494)],
            [(0,1044,553),(92,1046,552),(150,1061,556),(192,1096,588)]
        ],(0,71,0),'Slate')
        ribbon([
            [(0,1066,562),(86,1054,563),(152,1065,571),(188,1092,587)],
            [(0,1045,603),(87,1055,605),(163,1081,633),(187,1109,681)],
            [(0,1082,727),(68,1086,731),(144,1090,733),(185,1132,783)]
        ],(0,117,-5),'Lacquer')
        facet([(0,1039,611),(51,1048,616),(65,1054,658),(41,1062,704),(0,1060,705)],(0,65,0),'gasket')
        for j in range(7):
            z=617+j*12.6
            beam(at_((0,1035+3*j,z)),at_((46+11*sin(j*.56),1041+3*j,z)),.093,'tooth',.116)
        facet([(106,1034,337),(149,1045,356),(196,1102,444),(105,1069,409)],(0,42,1),'gasket')
        for j in range(5):
            beam(at_((107,1034+5*j,352+12*j)),at_((149+6*j,1043+9*j,365+14*j)),.106,'iron')
        # Fillets and service lines. These are separate hard parts so the main bevel cannot collapse them.
        group(code+' 08   /   Seals and fasteners',0)
        line([(98,1062,268),(108,1199,267),(108,1406,285),(109,1538,328),(89,1633,402),(66,1693,432),(66,1747,518),(62,1769,606)],2.88)
        line([(0,1403,263),(55,1408,270),(79,1497,300),(43,1545,309),(36,1653,377),(62,1699,432)],1.77)
        line([(106,1537,328),(91,1611,392),(111,1665,477),(162,1630,498),(197,1592,488)],2.7)
        line([(36,1546,306),(33,1623,349),(36,1656,381)],1.96)
        line([(32,1779,542),(37,1775,584),(39,1777,625)],1.67,'iron')
        line([(110,1665,475),(157,1634,493),(180,1616,490)],1.55,'amber')
        line([(53,1772,562),(92,1759,563),(154,1709,543),(187,1648,529)],1.3)
        line([(224,1492,514),(206,1594,528),(169,1685,564),(102,1744,601),(38,1769,635),(0,1773,633)],2.67,'case')
        for j in range(6):
            v=1442+j*11.3
            line([(115,v,297+3.6*j),(165,v-17,302+4.8*j)],3.22,'gasket')
            line([(115,v+3,295.4+3.6*j),(165,v-14,300.4+4.8*j)],1.1,'tooth')
        line([(92,1701,812),(131,1628,774),(172,1587,738),(209,1510,704)],2.71)
        line([(103,1701,755),(121,1676,705),(161,1626,680),(184,1578,658),(200,1517,610)],3.1,'case')
        line([(70,1710,864),(41,1732,824),(28,1736,815),(0,1736,815)],2.46)
        line([(34,1739,710),(46,1736,790),(91,1696,863)],2.35,'case')
        line([(47,1703,975),(82,1661,955),(122,1622,944),(145,1564,914)],3)
        line([(335,1325,595),(337,1367,622)],1.92,'iron')
        for j in range(4):
            line([(225,1456+j*3,676+11*j),(228,1492+j*4,654+11*j)],2.79)
        for point in [(246,1408,367),(237,1381,428),(223,1151,519),(226,1193,587),(225,1151,614),(237,1434,481),(315,1305,564),(315,1291,607),(301,1332,683),(301,1358,543),(241,1178,354),(224,1512,792),(220,1153,714)]:
            if point[0]<230:riv(point,5.53)
        for point in [(65,1762,565),(99,1661,782),(45,1733,786),(125,1667,704),(136,1654,724),(31,1739,720),(63,1715,887),(175,1662,534),(13,1784,537),(175,1603,716)]:
            riv(point,3.8,-Y)
        for point in [(89,1059,530),(133,1077,539),(152,1093,622),(75,1061,591)]:
            riv(point,4.78,Y)
        # Neck detail drops deeply into the collar of the torso.
        for x,y in [(148,1193),(121,1161),(123,1474)]:
            a=at_((x,y,723));d=at_((x-27,y+37,1011))
            ram(a,d,.209)
            shaft(d,at_((x-54,1330,1001)),.22,'case',16)
        for j in range(3):
            a=at_((79+j*27,1129+j*12,701));d=at_((87+j*21,1151,1023))
            pipe([a,a-Z*.69,a-Z*2.21+X*side*.13,d],.125,'rubber')
        for j in range(4):
            hub(at_((0,1138,800+j*62)),X,.27,1.39,'case',20)
            hub(at_((67,1138,800+j*62)),X,.38,.29,'iron',24)
        # Offset hinge races, recessed routing and corrosion-resistant fasteners.
        for u,v,z in [(78,1712,766),(94,1700,778),(120,1684,742),(112,1673,788),(62,1724,834),(50,1734,544),(120,1732,559),(118,1637,448),(177,1667,538)]:
            riv((u,v,z),4.7,-Y)
        line([(104,1705,761),(116,1685,736),(158,1636,692)],2.28,'tooth')
        ring(at_((150,1644,704)),V((side*.71,-.71,0)),.113,.064,.108,'brass',24,.013)
        line([(204,1375,685),(221,1432,707),(228,1459,716)],2.79)
        line([(243,1394,397),(239,1427,402),(236,1444,414)],2.39,'black')
        line([(241,1186,432),(239,1248,466),(238,1280,478)],2.92,'gasket')
        line([(240,1189,429),(239,1249,461),(238,1280,473)],1.18,'steel')
        line([(126,1648,720),(142,1633,705),(163,1604,693)],2.33,'case')
        line([(130,1688,610),(131,1687,657),(126,1673,685),(91,1708,721)],2,'case')
        line([(33,1730,683),(52,1729,697),(84,1710,730),(128,1678,683)],2.2,'Pilot green')
        line([(189,1568,559),(187,1544,584)],2.71,'Pilot green')
        line([(171,1658,564),(173,1647,585)],3,'Pilot glass')
        line([(139,1706,589),(148,1696,584)],3.1,'Pilot green')
        line([(181,1653,562),(170,1647,610),(165,1621,660),(149,1644,676)],2.84,'case')
        # Cooling inlet follows the slope on each side of the crown.
        facet([(114,1419,293),(160,1413,297),(177,1487,334),(121,1514,332)],(0,-13,22),'gasket')
        for j in range(6):
            v=1424+13.46*j
            line([(118+j*.8,v,292+j*5.1),(158+j*2,v-10,298+j*5.3)],1.8,'tooth')
        sideplate(229,[(1123,574),(1177,535),(1219,560),(1248,581),(1226,640),(1189,627),(1147,612)],12,'Lacquer')
        for j in range(5):
            line([(231,1155,563+j*9.8),(231,1210,586+j*9.8)],2.5,'case')
        line([(224,1137,625),(224,1197,649),(226,1223,682)],2.57,'tooth')
        line([(201,1116,685),(219,1156,723),(211,1212,757)],2.87,'case')
        line([(231,1153,410),(234,1184,413),(238,1221,430)],2.61,'case')
        line([(206,1541,501),(193,1579,509),(177,1619,518)],2.3,'tooth')
        # Return the rear hydraulics to the armoured footing. All pipes terminate at this collar.
        for j in range(3):
            a=at_((87+j*21,1151,1023));d=at_((86+j*13,1265,1029))
            shaft(a,d,.168,'case',12)
        line([(147,1145,767),(166,1150,840),(164,1177,916),(145,1221,978),(96,1299,1015)],10,'iron')
    # Articulated throat shield under the visor.
    group('08b   /   Collar',.028)
    for j in range(3):
        z=899+41*j
        ribbon([
            [(-98,1539,z),(0,1596,z+17),(98,1539,z)],
            [(-94,1516,z+40),(0,1571,z+58),(94,1516,z+40)]],
            (0,-65,0),'Lacquer')
        hub(H(0,1338,z),Z,2.32,.432,'gasket',40)
    for i in [-1,1]:
        a=H(i*148,1445,796);d=H(i*85,1495,1014)
        ram(a,d,.213)
        ring(d-Z*.021,Z,.34,.141,.198,'iron',32)
    hub(H(0,1308,1021),Z,2.97,.384,'case',48,.061)
    ring(H(0,1308,1011),Z,2.62,2.23,.244,'tooth',48,.033)
    # One-piece brow cap, offset running light and central lip.
    side=1
    group('09   /   Bridge furniture',.023)
    facet([(-15,1743,460),(56,1734,460),(56,1755,498),(-12,1765,500),(-29,1755,481)],(0,-28,1),'case')
    facet([(-8,1746,467),(49,1738,466),(49,1756,491),(-8,1765,492),(-21,1757,479)],(0,-9,0),'Locator')
    facet([(-13,1557,308),(18,1558,311),(29,1682,396),(-9,1689,393)],(0,-29,20),'tooth')
    facet([(-9,1567,311),(12,1569,315),(16,1586,326),(-7,1583,321)],(0,-13,11),'black')
