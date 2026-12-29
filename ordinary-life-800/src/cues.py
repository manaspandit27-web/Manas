import numpy as np
def hits1(tl):
    h=[(x,1.) for x in np.arange(.6,tl.e("c2"),1.)]
    h+=[(x,.55) for x in np.arange(tl.t0("c4"),tl.t0("title")-.2,1.)]
    h+=[(tl.t0("b2")+x,1.) for x in (4.6,)]+[(tl.t0("b6")+.2,.9)]
    h+=[(x,.8) for x in np.arange(tl.w("d1","one"),tl.w("d1","one")+.1,1)]
    h+=[(x,.62) for x in np.arange(tl.t0("d2"),tl.t1("d4"),1.)]+[(x,.62) for x in np.arange(tl.t0("d5"),tl.t0("d5")+6.5,2.)]
    h+=[(x,.5) for x in np.arange(tl.t0("e1")+.6,tl.t1("e2"),1.)]+[(x,.6) for x in np.arange(tl.t1("e5")-.9,tl.e("e5"),1.)]
    h+=[(tl.t1("i2")+x,q) for x,q in ((.7,1.),(1.9,.55),(2.7,.3))]
    z=tl.w("i2","drum",0,True); h+=[(z+.15,.8)]
    return sorted(h)
