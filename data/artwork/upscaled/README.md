# Upscaled cover art

Enlarged copies of cover images that are too small for 300 dpi. The originals stay untouched
at their old paths. Signatures are kept; nothing is redrawn or cropped.

Resolution is for the print box in `cover.toml` (front 140.8 x 223.3 mm, back 140.8 x 88 mm, zoom 1.0).

| File | Source | Method | Size | dpi | Recommended | Note |
|------|--------|--------|------|-----|-------------|------|
| `ariirf-skitter--nomos8ksc.jpg` | `../ariirf/skitter.jpg` (1200x1920, 217 dpi) | 4xNomos8kSC 80 %, grain | 1940x3104 | 350 | **yes** | Front I. Cleaner hair and brush strokes, very close to the original |
| `ariirf-skitter--lsdirplusc.jpg` | same | 4xLSDIRplusC 80 %, grain | 1940x3104 | 350 | no (taste) | Crisper, more contrast; some strokes get hard edges |
| `sandara-behemoth--nomos8ksc.jpg` | `../../worm___endbringer_behemoth_by_sandara-d9n1huj.jpg` (850x1110, 126 dpi) | 4xNomos8kSC 80 %, grain | 2356x3077 | 350 | **yes** | Front V. Sharp plates and lightning, the sky stays soft |
| `sandara-behemoth--lsdirplusc.jpg` | same | 4xLSDIRplusC 80 %, grain | 2356x3077 | 350 | no (taste) | More bite in the armour, harder edges |
| `sandara-simurgh--nomos8ksc.jpg` | `../../worm___the_simurgh_by_sandara-d9nzjkl.jpg` (850x1081, 123 dpi) | 4xNomos8kSC 75 %, grain | 2419x3077 | 350 | **yes** | Front VII. The face is only about 35 px wide in the source, so it stays simple |
| `sandara-taylor--nomos8ksc.jpg` | `../../worm___taylor_by_sandara-d9kb143.jpg` (850x970, 110 dpi) | 4xNomos8kSC 75 %, grain | 2696x3077 | 350 | **yes** | Front VIII. Skin stays painterly; the soft parts of the face stay soft |
| `aerryi-green-eyes--nomos8ksc.jpg` | `../aerryi/green-eyes.png` (540x762, 87 dpi) | 4xNomos8kSC 100 % | 2160x3048 | 347 | **yes** | Front III. Clean lines; the finest scribbles are simplified. Background stays pure white |
| `v-wind-simurgh-2025--nomos8ksc.jpg` | `../v-wind/the-simurgh-2025.jpg` (1280x906, 231 dpi) | 4xNomos8kSC 80 % | 1940x1373 | 350 | **yes** | Back VII. Canvas and brush texture kept, small visible change |

Back VIII needs no upscaling: `../spaghettiandart/taylor-butterflies-wings-2047.jpg` (2047x1439, 369 dpi)
is a larger original of `../spaghettiandart/taylor-butterflies-wings.jpg` from
<https://www.tumblr.com/spaghettiandart/796981757031350273/i-wonder-if-people-can-tell-shes-my-favorite>.

`compare/` has 100 % crops: source enlarged with plain bicubic on the left, result on the right.

## Method

1. 4x with `realesrgan-ncnn-vulkan` 0.2.5.0 (<https://github.com/xinntao/Real-ESRGAN>) and the models from
   <https://github.com/upscayl/custom-models>, then Lanczos down to the target size.
2. Colours from the source: the low frequencies (Gaussian, 6 source pixels) are replaced with those of the
   source, because the models shift skin and grey tones slightly.
3. Blend with a plain Lanczos enlargement; the table gives the share of the model.
4. "Grain": luminance noise with a standard deviation of 1.5 of 255, against smooth, plastic areas.

Rejected: `realesrgan-x4plus` (smears fine texture), `realesrgan-x4plus-anime` (invents dark outlines in
green-eyes), `ultramix-balanced` (speckled brush texture), `4xHFA2k` (adds fine strokes to the clouds behind
Skitter), `4xLSDIRplusC` for the Simurgh (dark notch at the mouth).
