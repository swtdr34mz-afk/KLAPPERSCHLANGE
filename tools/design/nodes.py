"""node helpers, short"""
import bpy
class N:      # nodes, short
    def __init__(s,m): s.m=m; s.t=m.node_tree; s.b=s.t.nodes.get('Principled BSDF')
    def new(s,k,**a):
        q=s.t.nodes.new('ShaderNode'+k)
        for n,v in a.items(): setattr(q,n,v)
        return q
    def put(s,q,i,v):
        if hasattr(v,'is_output'): s.t.links.new(v,q.inputs[i])
        else: q.inputs[i].default_value=v
    def ma(s,op,a,b=0.,c=None,clamp=False):
        q=s.new('Math',operation=op,use_clamp=clamp); s.put(q,0,a); s.put(q,1,b)
        if c is not None: s.put(q,2,c)
        return q.outputs[0]
    def obj(s): return s.new('TexCoord').outputs['Object']
    def uv(s): return s.new('TexCoord').outputs['UV']
    def noise(s,v,sc,det=5,rough=.55,dist=0.,out='Fac'): q=s.new('TexNoise'); s.put(q,'Vector',v); s.put(q,'Scale',sc); s.put(q,'Detail',det); s.put(q,'Roughness',rough); s.put(q,'Distortion',dist); return q.outputs[out]
    def ramp(s,f,*st):
        q=s.new('ValToRGB'); s.put(q,0,f); e=q.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for x,(p,c) in zip(e,st): x.position=p; x.color=(*c,1) if len(c)==3 else c
        return q.outputs[0]
    def rng(s,f,a,b,c,d,smooth=False): q=s.new('MapRange',interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'); [s.put(q,i,v) for i,v in enumerate((f,a,b,c,d))]; return q.outputs[0]
    def mix(s,f,a,b,mode='MIX'): q=s.new('MixRGB',blend_type=mode); s.put(q,0,f); s.put(q,1,a if hasattr(a,'is_output') else (*a,1)); s.put(q,2,b if hasattr(b,'is_output') else (*b,1)); return q.outputs[0]
    def bump(s,h,st,dist,prev=None):
        q=s.new('Bump'); s.put(q,'Height',h); s.put(q,'Strength',st); s.put(q,'Distance',dist)
        if prev is not None: s.put(q,'Normal',prev)
        return q.outputs[0]
    def scale(s,v,k): q=s.new('VectorMath',operation='MULTIPLY'); s.put(q,0,v); s.put(q,1,k); return q.outputs[0]
    def xyz(s,v): q=s.new('SeparateXYZ'); s.put(q,0,v); return q.outputs
    def set(s,**a):
        for k,v in a.items(): s.put(s.b,k.replace('_',' '),v if not (isinstance(v,tuple) and len(v)==3) else (*v,1))
def M(name): m=bpy.data.materials.new(name); m.use_nodes=True; return N(m)
