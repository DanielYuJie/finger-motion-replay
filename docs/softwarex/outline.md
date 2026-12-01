# Outline

Title: FingerMotionReplay: Offline hand-motion capture and multi-target replay for robotic-hand prototyping

1. Abstract and keywords: integration problem, local acquisition, shared frame contract, four targets, verification scope.
2. Code metadata: exact public commit, environments, missing submission requirements stated honestly.
3. Motivation and significance: reusable integration layer rather than a new estimator or retargeting algorithm.
4. Software description:
   - Architecture and hand-frame contract; Figure 1.
   - Browser/mobile acquisition, geometry, stabilization, and PC inference option; Figure 2.
   - Three.js replay, calibrated BLE hand, Minecraft relay, and ORCA direct/gRPC paths; Figure 3.
5. Illustrative examples:
   - Minimal commands and hardware-free routes.
   - Fresh mobile 60/60 result and repository-reported ORCA checks in Table 1.
   - Webcam-to-MuJoCo V gesture; Figure 4.
6. Impact: education, prototyping, adapter reuse, local inference, and explicit evidence limits.
7. Conclusions: software contribution and next reproducibility steps without new claims.
8. References: only verified A/B sources, APA author-date style.
