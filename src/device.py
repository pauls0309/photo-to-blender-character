"""Cycles on the graphics card when there is one, else on the processor. Set CYCLES_CPU=1 to force the processor."""
import bpy,os
def use(sc):
    if not os.environ.get('CYCLES_CPU'):
        p=bpy.context.preferences.addons['cycles'].preferences
        for t in('OPTIX','CUDA','HIP','METAL'):
            try: p.compute_device_type=t
            except TypeError: continue
            p.get_devices(); on=[d for d in p.devices if d.type==t]
            if on:
                for d in p.devices: d.use=d.type==t
                sc.cycles.device='GPU'; print('GPU',t,on[0].name); return
    sc.cycles.device='CPU'
