"""Smooth a single-channel probability TIFF while respecting missing coverage."""
import argparse
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

def smooth(scores,coverage=None):
    a=np.asarray(scores,dtype=np.float64)
    if a.ndim!=2 or not np.isfinite(a).all() or a.min()<0 or a.max()>1:
        raise ValueError("Expected a finite 2D probability image in [0,1]")
    mask=a>0 if coverage is None else np.asarray(coverage,dtype=bool)
    if mask.shape!=a.shape or not mask.any():
        raise ValueError("Coverage must match the image and contain valid pixels")
    denominator=gaussian_filter(mask.astype(float),10)
    numerator=gaussian_filter(a*mask,10)
    return np.divide(numerator,denominator,out=np.zeros_like(a),where=mask).astype('f')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    parser.add_argument('output')
    parser.add_argument('--coverage')
    args=parser.parse_args()
    if Path(args.output).exists():parser.error('Choose an unused output path')
    with Image.open(args.input) as image:
        if image.mode!='F' or image.n_frames!=1:parser.error('Use a single float32 TIFF')
        a=np.array(image)
    mask=None
    if args.coverage:
        with Image.open(args.coverage) as image:mask=np.array(image)>0
    Image.fromarray(smooth(a,mask)).save(args.output,format='TIFF')
