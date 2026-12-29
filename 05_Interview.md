# Volume 5 | Interview preparation

Source baseline: main and RELEASE-1, uploaded Git snapshots; Dev3 commit 4a05958.

## 1. What did you build?

A local orchestration and deployment layer for two pretrained TTS engines, including browser UI, profiles, narration jobs, model integrity and platform installers.

## 2. Why two engines?

Language coverage and incompatible dependency environments are separated; Docker isolates each engine.

## 3. Why three containers?

Mixed edition has one Studio and two engines; single-language editions need only Studio and one engine.

## 4. Why HTTP rather than docker exec?

Portable Studio can request inference without Docker socket access.

## 5. How is a job validated?

Validate JSON shape, section fields, voice paths, edition and audio settings; engine API also enforces request size and section count.

## 6. How do you avoid GPU contention?

Serialize Studio jobs and engine inference; run each inference in a subprocess.

## 7. What does health mean?

The server is ready to accept requests, not that synthesis has passed.

## 8. What is a bind mount?

A host path exposed in a container; it preserves data independently of container lifetime.

## 9. What is SHA256 used for?

Detect artifact or model changes against expected digests.

## 10. Why pin versions?

Reduce dependency drift and make builds repeatable, although full bitwise reproducibility is not guaranteed.

## 11. How is mixed narration implemented?

Group contiguous language sections, call each engine sequentially, assemble compatible WAV frames.

## 12. What is WSL2?

A Linux environment using a lightweight VM on Windows; it runs the Linux Docker engine.

## 13. What is rollback?

Restore previous app/settings/launcher and image tag after controlled failure.

## 14. What bug did Dev3 fix?

Studio files extracted with restrictive permissions were unreadable by nonroot runtime; Docker COPY --chmod=644 addresses this.

## 15. What is still missing?

Graphical uninstall, automatic closure/retry during upgrade, native restart and clean-machine acceptance, licensing clearance.

## 16. Is the system offline?

Inference is designed for offline operation after dependencies and models are prepared; initial installation may need internet.

## 17. Did you train the models?

No. The project integrates pretrained Chatterbox Turbo and IndicF5.

## 18. How would you scale it?

Separate worker queues, explicit resource scheduling, authentication and durable job storage; these are proposals, not implemented features.
