# Smoothing ink scores on three Herculaneum scroll regions

Michael Edward Hamersly, Trenadox. Exploratory work with AI-assisted coding and analysis.

This tool takes an existing model's probability map and averages nearby scores with a Gaussian kernel of standard deviation 10 pixels. Dividing by the filtered coverage mask prevents missing tiles from acting like background. This is a standard filtering operation. The contribution is a practical test of when it helps on these scrolls.

## Run

Install Python 3, NumPy, SciPy and Pillow with `python -m pip install numpy scipy pillow`. Run `python smooth.py input.tif output.tif` on a single float32 probability TIFF with values between 0 and 1. Zero denotes missing coverage by default, as in this experiment. If zero is a valid prediction, add `--coverage valid.png` with nonzero pixels marking available predictions. Output is float32 TIFF. Keep the raw map for comparison. For tiled processing use a 40-pixel halo before trimming.

## Comparison

The [public checkpoint](https://huggingface.co/scrollprize/ink_9um) is hybrid_3d2d-seed43 step-060000. We used a CPU implementation on [public 9 µm labels](https://huggingface.co/buckets/scrollprize/datasets/tree/ink_9um), segments pherc0139-w016, pherc0814-46527 and pherc1667-w029. See the [published benchmark](https://github.com/DomRusso2/ink9um-dense). Center 17 of 21 planes, 128-pixel tiles, 64-pixel stride, Hann blending. Predict on tiles touching the validation mask, smooth before scoring, and evaluate only the middle-plane validation pixels. Mask-dependent tile coverage may influence edge results. The full-volume effect remains untested.

In comparison.csv, CPU means raw scores and Smooth means filtered scores. Balanced accuracy averages sensitivity and specificity. AUC measures ranking. Precision reports the fraction of predicted ink that matches labels. Recall reports the fraction of labeled ink recovered. FP and FN count false positives and false negatives.

Mean AUC rose from 0.8960 to 0.9105. At the same 0.45 cutoff, mean balanced accuracy rose from 81.88% to 82.17%, with 1,793 additional true positives and 1,503 additional false positives in total. At 0.50, mean balanced accuracy fell from 80.90% to 80.52%. Much of the extra recovery comes from lowering the cutoff. Nearby strokes can merge. No independent test, newly deciphered text or improvement in expert legibility is claimed.
