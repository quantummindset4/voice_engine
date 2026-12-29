# Volume 4 | AI and audio foundations

Source baseline: main and RELEASE-1, uploaded Git snapshots; Dev3 commit 4a05958.

## Inference versus training

Training updates weights from examples; inference uses existing weights to synthesize output. This project performs inference and reference conditioning, not model training or fine-tuning. Voice cloning uses reference speech to condition the generated voice; consent and model limitations matter.

## English engine

ChatterboxTurboTTS is imported from chatterbox.tts_turbo. The English studio script uses 160-character sentence-aware chunks and preserves bracketed expression tags. Reference conditioning can be reused for consecutive sections. FFmpeg atempo changes speed without deliberately shifting pitch. The Turbo model is integrated, not authored here.

## Telugu engine

IndicF5 uses reference audio and corresponding transcript. The project wraps torch.compile with eager backend and configures inference steps for fast and quality modes. F5-style flow matching and Vocos vocoding are upstream concepts: flow matching learns a transformation toward speech representations, and a vocoder converts acoustic features to waveform. The supplied repository does not include the full upstream training implementation.

## Tensor and device

A tensor is a multidimensional numerical array. PyTorch executes tensor operations on CPU or CUDA GPU. CUDA requires compatible hardware, driver and runtime. GPU memory holds weights and intermediate tensors; reserved allocator memory differs from allocated tensor memory. CPU fallback is slower but avoids GPU dependence. The launcher probes actual CUDA computation rather than relying only on GPU names.

## Audio fundamentals

Sample rate is samples per second; 24 kHz means 24,000 samples each second. Mono has one channel. PCM16 uses two bytes per sample, so raw output is 48,000 bytes per second plus WAV headers. A spectrogram describes frequency content over time; a mel spectrogram uses perceptually spaced frequency bands. Gain in dB converts to amplitude factor 10^(dB/20). Silence can be appended as zero samples. Peak limiting avoids clipping; it is not full loudness normalization.

## Evaluation

Measure duration, wall-clock inference time, real-time factor (time divided by audio duration), peak GPU memory and output quality. RTF below 1 means faster than real time. Subjective voice similarity and pronunciation need listening tests; health endpoint success is not a quality metric. Do not claim objective MOS or speaker similarity scores without measured data.
