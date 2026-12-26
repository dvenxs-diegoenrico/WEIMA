import sys; B0,S=sys.argv[1:3]; t=open('poses.py').read(); i=t.index("o=Image.new"); sys.argv=['x',B0,S]; exec(t[:i])
o=Image.new('RGB',(1800,600),(205,198,192))
for i,(fn,a,cx,cz) in enumerate(((lambda:None,30,330,940),(arriba,0,350,460),(puno,20,390,740))):
    limpia(); fn(); bpy.context.view_layer.update(); h=A.matrix_world@B['mano.I'].tail; import math as m_; r=(m_.cos(m_.radians(a))*h.x-m_.sin(m_.radians(a))*h.y)*1302; q=foto(a,4,r,40+(1-h.z)*1302,260,600,600); o.paste(q,(i*600,0),q)
o.save(S)
