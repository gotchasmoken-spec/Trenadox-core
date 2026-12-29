# InkCheck 1.0
Michael Edward Hamersly · Trenadox · AI-assisted development

Does a detector recover more annotated ink when it is allowed the same number of false marks? InkCheck compares paired probability maps on the same registered pixels. It exports an offline HTML report with full labeled extents and a CSV with confusion counts, precision, recall, balanced accuracy, ROC AUC and changed decisions. Open example/InkCheck.html locally.

## Run with your predictions
Use Python 3.11 or newer in a fresh environment. Run these commands from this directory.

    python -m pip install -r requirements.txt
    python -m unittest
    python inkcheck.py region.npz --cut 0.45 --out report

Supply one or more NPZ paths with unique names, one per region. Use a boolean 2D mask of jointly covered, independently annotated pixels. Provide truth (binary), baseline and candidate (finite probabilities) on the same grid or flattened in mask row-major order. Registration must be checked upstream. Both classes must occur. Zero is a valid score. This runnable toy example creates region.npz.

    import numpy as np
    np.savez("region.npz", mask=np.ones((2,2), bool), truth=[0,0,1,1],
             baseline=[.1,.8,.3,.9], candidate=[.1,.7,.75,.8])

## Interpretation
At the common cutoff, count baseline false positives in each region. For the cap diagnostic, find the next negative score beyond this allowance in descending order and require a strictly higher candidate score. Exclude ties together. If every negative is allowed, use zero. An above-one threshold means no predictions. Precision is blank for empty predictions. This uses evaluation labels and may favor the candidate. It cannot establish a deployable threshold. Fit operating thresholds on separate calibration data before deployment. Pixel counts are spatially correlated.

## Real example
[ScrollPrize weights](https://huggingface.co/scrollprize/ink_9um) hybrid_3d2d seed43 step 060000. [Aligned annotations](https://huggingface.co/buckets/scrollprize/datasets/tree/ink_9um). [Smoothing procedure](https://github.com/gotchasmoken-spec/Trenadox-core/tree/vesuvius-progress-2026-12). Center 17 of 21 planes, 128 px tiles at stride 64 with Hann blending. Coverage-normalized Gaussian smoothing at sigma 10 px. Validation-mask-dependent tile coverage may affect edges. Exploratory, previously examined regions. No confirmed text.

| Region | Raw TP | Smoothed TP at cap | FP each |
|---|---:|---:|---:|
| PHerc 0814 46527 |39436|39131|8978|
| PHerc 0139 w016 |30235|30262|12231|
| PHerc 1667 w029 |71204|72162|31349|

At 0.45 smoothing adds 1793 true and 1503 false detections. At the cap, the net gain is 680 with one regression. Means weight regions equally. Counts pool pixels. The example includes outputs only. The optional replay.py adapter expects the extracted Trenadox-016 frozen arrays with region codes as filenames. The general CLI and tests require no private files.
