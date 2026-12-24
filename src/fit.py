"""Pictures -> GNM face.  GNM venv: python src/fit.py head  -> work/head/fit3.npz (skipped if it exists; delete it to refit). Needs about 9 GB of memory and 4 to 9 minutes.
One picture or several of the same person; work/head/man.json lists them, next to it."""
import sys, os, json, functools, numpy as np, PIL.Image as I
HERE=os.path.dirname(os.path.abspath(__file__)); PH=os.path.join(HERE,'../work/head'); W,HH=951,1189
def load(p):
    im=I.open(os.path.join(PH,p)).convert('RGB'); s=min(W/im.width,HH/im.height); im=im.resize((round(im.width*s),round(im.height*s)),I.LANCZOS)
    c=I.new('RGB',(W,HH),(128,128,128)); c.paste(im,((W-im.width)//2,(HH-im.height)//2)); return np.asarray(c)
@functools.cache
def models():
    from gnm.prediction import gnm_loader
    from gnm.prediction.models import catalog
    from gnm.prediction.predictors import gmr, landmarks
    from gnm.shape import gnm_jax, gnm_numpy
    V,H=gnm_numpy.GNMMajorVersion.V4,gnm_numpy.GNMVariant.HEAD
    lm=landmarks.LandmarkModel.from_remote(version=V,variant=H,preset=catalog.LandmarkModelPreset.VIT_LARGE)
    gm=gmr.GMRModel.from_remote(version=V,variant=H,preset=catalog.GMRModelPreset.VIT_LARGE,signature='inference_with_camera_to_image')
    g=gnm_loader.load_gnm_from_remote(gnm_numpy.GNM,version=V,variant=H); return lm,gm,g,gnm_jax.GNM.from_gnm(g)
def head(path):
    """The one head in a photo: (box x0,y0,x1,y1 in its pixels, confidence), or None."""
    from gnm.prediction.predictors.detectors import iterative_detector
    r=iterative_detector.IterativeDetector(model=models()[0],max_prediction_steps=6).predict_from_image(np.asarray(I.open(path).convert('RGB')))
    return (np.asarray(r[0].xyxy).tolist(),float(r[0].confidence)) if r else None
def fit(S,focal=8,idprior=1e-3,exprior=5e-2):
    """Fits one person as if photographed through a long lens (focal = 8 picture sizes, so they stand about 3 m off). GNM's own default is a camera 40 cm away, which bends a studio portrait's skull to match.
    fit3.npz holds the shape, and for each photo its expression, camera, posed vertices and landmarks: head.py and over.py read it."""
    D=os.path.join(HERE,'../work',S); out=f'{D}/fit3.npz'
    if os.path.exists(out): print('FIT kept',out); return
    ims=[load(p) for p in json.load(open(f'{D}/man.json'))['photos']]
    from gnm.prediction.fitter import collection as Co, parameters as P, first_order_fitter as F, forward
    from gnm.prediction.fitter.losses import face_losses
    from gnm.prediction.fitter.processors import (box, gmr as gp, image_io, intrinsics, landmark_weights as lw, landmarks as lp, pipeline, pnp_initializer as pnp)
    from gnm.prediction.fitter.scenarios import collection_builder as cb, scenario as Sc, presets
    from gnm.prediction.predictors.detectors import iterative_detector
    lm,gm,g,gj=models(); sc=Sc.Scenario.SINGLE_PERSON_IMAGE if len(ims)==1 else Sc.Scenario.SINGLE_PERSON_IMAGES; b=cb.CollectionBuilder.from_scenario(sc,gnm_np=g,image_processor=image_io.ImageProcessor.from_images(ims)); fwd=lambda parameters,collection: forward.landmark_fitting_forward(gnm_jnp=gj,parameters=parameters,collection=collection)
    ft=F.FirstOrderFitter(stages=presets.presets_for_scenario(sc),losses=face_losses.build_face_loss(gnm_np=g,overrides={'identity_prior.weight':idprior,'expression_prior.weight':exprior}),verbose=False,forward_fn=fwd)
    pipe=pipeline.ProcessorPipeline(processors=(b.processors[0],box.IndependentImageBoxProcessor(detector=iterative_detector.IterativeDetector(model=lm)),
        lp.DenseLandmarksProcessor(model=lm,refinement_steps=1),*b.processors[1:],lw.OutOfFrameWeightsProcessor(),
        intrinsics.IntrinsicsFromImageSizeProcessor(focal_scale=focal),gp.GMRProcessor(model=gm,gnm_np=g),pnp.GNMPnPInitializer(gnm_np=g),ft))
    col,par=pipe.process(Co.Collection(),P.FittingParameters()); q=par.gnm; d={n:np.asarray(getattr(q,n).value) for n in('identity','expression','rotations','translation')}; fo=fwd(par,col); L=col.landmarks
    d.update(verts=np.asarray(fo.vertices),lm2=np.asarray(L.points),lw=np.asarray(L.weights),fit2=np.asarray(fo.landmarks_2d),lm3=np.asarray(fo.landmarks_3d),focal=np.asarray(par.camera.focal_length.value),pp=np.asarray(par.camera.principal_point.value)); np.savez(out,**d,ims=np.array(ims))
    print('FIT',S,'identity rms %.2f max %.1f (good: about 1.2 to 1.6)'%(np.sqrt((d['identity']**2).mean()),np.abs(d['identity']).max()),'landmarks off by px',np.linalg.norm(d['fit2']-d['lm2'],axis=-1).mean(-1).ravel().round(2),flush=True)
if __name__=='__main__':
    fit(sys.argv[1])

