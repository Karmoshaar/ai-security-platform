# Measured results (23 December 2026)

Produced by `evaluation/evaluate.py` with the same code the API runs. "Caught" is the share of fake / phishing items
flagged; "false alarms" is the share of genuine items wrongly flagged.

## Images

Held-out half of our sample, not used for choosing models or fitting the combination.

| Test | Fake / real | Accuracy | Caught | False alarms |
|---|---|---|---|---|
| **AI-generated vs real, all sources** | 259 / 165 | **86.1%** | 86.1% | 13.9% |
| OpenFake core (recent generators) | 81 / 69 | 83.3% | 77.8% | 10.1% |
| OpenFake Reddit (pictures shared online) | 118 / 36 | 82.5% | 84.7% | 25.0% |
| Stable Diffusion 1.5 faces (DeepFakeFace) | 60 / – | – | 100% | – |
| Real faces (DeepFakeFace) | – / 60 | – | – | 11.7% |
| **Face swaps (InsightFace), out of scope** | 60 / – | – | **13.3%** | – |

AUC for the first row is 0.933. Face swaps are caught about as often as real faces are falsely flagged, so the system
does not detect them.

Stress test outside that sample: of 40 stock pictures shipped with macOS, 24 were flagged as AI-generated at their
original size. Many are studio cut-outs on white or plain graphics. Do not rely on the detector for this kind of image.

## Text

| Test | Phishing / genuine | Accuracy | Caught | False alarms |
|---|---|---|---|---|
| English e-mails (zefang-liu/phishing-email-dataset) | 300 / 300 | 93.2% | 96.0% | 9.7% |
| Arabic SMS, machine-translated (dbarbedillo/SMS_Spam_Multilingual) | 300 / 300 | 89.5% | 89.3% | 10.3% |
| Our own Arabic messages (`arabic_messages.csv`) | 25 / 25 | 100% | 100% | 0% |

The two public sets label unwanted messages in general, so "Spam" counts as caught there. Our own 50 messages are
clear-cut and too few to support an accuracy claim; quote the public sets instead.

## Caveats

- The image and text networks are pre-trained by others. We cannot rule out that they saw some of these public
  images or messages during training, which would make the results look better than on new data.
- Samples are small: expect a few points of uncertainty either way.
