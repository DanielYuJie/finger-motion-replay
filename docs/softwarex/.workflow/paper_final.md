# FingerMotionReplay: Offline hand-motion capture and multi-target replay for robotic-hand prototyping

## Abstract

Monocular hand tracking makes camera-based teleoperation accessible, but converting landmark streams into reusable robot commands still requires consistent geometry, signal stabilization, protocol adapters, and testable failure behavior. FingerMotionReplay addresses this integration problem with publicly available browser and mobile software for offline hand-motion capture, three-dimensional replay, and multi-target robotic-hand control. The browser frontend uses a locally bundled MediaPipe Hand Landmarker model, while a WeChat mini-program provides VisionKit-based mobile acquisition and an optional PC inference route. A common frame contract carries per-finger flexion values and joint angles to a Three.js replay, a five-servo underactuated hand over Bluetooth Low Energy, a Minecraft/Create mechanism through a standard-library Python relay, and ORCA Hand targets through direct joint mapping or an optional gRPC retargeting interface. Implementation safeguards include range-of-motion clipping, per-frame command limiting, latest-frame queuing, stale-input handling, and extension or neutral poses after tracking loss. Synthetic drivers, mocks, simulation paths, and regression scripts support reproduction without a physical robot. The public mobile test suite was rerun for this manuscript and passed all 60 assertions. Other reported checks cover ORCA mapping, transport, and end-to-end simulation; these are software verification results rather than claims of anatomical tracking accuracy. FingerMotionReplay is intended for education, interface prototyping, and reusable teleoperation experiments where inspectability and low setup cost matter.

**Keywords:** hand tracking; teleoperation; robotic hand; MediaPipe; Bluetooth Low Energy; MuJoCo

## Code metadata

| Nr. | Code metadata description | Value |
|---|---|---|
| C1 | Current code version | Commit `839156a5e611b348e17d5371109b4ce21974272c`; a versioned submission tag remains to be created |
| C2 | Permanent link to code/repository used for this code version | https://github.com/DanielYuJie/finger-motion-replay/tree/839156a5e611b348e17d5371109b4ce21974272c |
| C3 | Permanent link to reproducible capsule | Not yet archived |
| C4 | Legal code license | No root license was present in the reviewed snapshot; a license must be added before submission |
| C5 | Code versioning system used | Git |
| C6 | Software code languages, tools, and services used | JavaScript, Python, Lua, HTML/CSS, WebAssembly, WebGL, Three.js, MediaPipe, VisionKit, HTTP, BLE GATT, gRPC, and MuJoCo |
| C7 | Compilation requirements, operating environments, and dependencies | Modern camera-capable browser; Python 3.9+ for the standard-library relay; Node.js for mini-program tests; WeChat Developer Tools for mobile deployment; optional PC inference uses MediaPipe; optional ORCA paths use Python 3.12 and external ORCA dependencies |
| C8 | Support email for questions | [Corresponding author's email] |

## 1. Motivation and significance

Camera-based hand tracking is attractive for robotic-hand teleoperation because it removes gloves and specialized motion-capture hardware. MediaPipe provides real-time, on-device hand-landmark estimation from a single RGB camera (Zhang et al., 2020). Between such perception output and a robotic hand, however, a practical prototype still needs joint conventions, jitter suppression, target-specific mappings, communication services, visualization, and safe behavior when tracking fails. These integration tasks are often repeated in project-specific scripts, making them difficult to inspect and reuse across targets.

FingerMotionReplay was developed to make this intermediate layer explicit. Its purpose is not to introduce a new hand-pose estimator or retargeting algorithm. Instead, it connects existing perception and robotics components through a small data contract and supplies reference implementations for browser-based three-dimensional replay, a low-cost physical hand, a Minecraft mechanism, and ORCA hardware or simulation (Christoph et al., 2025). The same acquisition frontend can therefore support teaching, visual inspection, protocol debugging, and teleoperation prototyping without replacing the complete pipeline.

The software contributes four reusable engineering features. Browser and mobile frontends perform local inference and expose a common per-frame representation. Display stabilization is separated from downstream control values so that cosmetic deadbands do not block robot updates. Each target adapter encapsulates its mechanical and protocol constraints, including calibration, range limits, and tracking-loss behavior. Synthetic drivers, mock devices, and simulation support integration testing before hardware is connected. These features address a recurring software-reuse problem rather than claiming superiority in tracking accuracy or manipulation performance.

## 2. Software description

### 2.1 Architecture and data contract

Figure 1 summarizes the architecture. Acquisition produces 21 hand landmarks and derives three anatomical joint angles per finger. A frame contains `hand`, `source`, and a `fingers` object; each finger carries a normalized `flex` value and `mcp`, `pip`, and `dip` fields in degrees. For the thumb, these three transport keys represent CMC, MCP, and IP, respectively. The ORCA mapper explicitly corrects this semantic exception rather than treating the key names as universal anatomy. Browser frames can additionally contain `world_landmarks` as a 21-by-3 array for the optional gRPC retargeting path.

The normalized `flex` value is deliberately distinct from joint angles in degrees. This prevents a 0–100 command index from being interpreted as an anatomical angle. Consumers select either normalized flexion or individual joint angles according to their mechanical interface. The supplied bridges consume local HTTP or BLE data, and the primary camera-inference routes do not require a cloud service. Each target output can be exercised independently, so a developer can debug one path without loading the others.

**Figure 1**  
*Software Architecture and Multi-target Data Flow*

![Software architecture and multi-target data flow](../figures/figure1-architecture.png)

*Note.* Solid arrows show per-frame hand data. BLE = Bluetooth Low Energy; ROM = range of motion. The optional gRPC retargeting path additionally consumes world landmarks.

### 2.2 Acquisition, geometry, and stabilization

The browser application bundles MediaPipe Hand Landmarker, its WebAssembly runtime, and Three.js locally. It can therefore run from a localhost static server without downloading a model at runtime. For three consecutive landmarks, the internal angle at the middle landmark is converted to flexion using θ = 180° − interior angle, with zero denoting extension. The proximal joint uses the wrist as its reference where required by the landmark topology.

Two One Euro filter stages smooth the landmark coordinates and the derived joint angles. The filter uses a speed-dependent cutoff to balance jitter suppression and responsiveness (Casiez et al., 2012). A separate display layer applies 0.4-degree hysteresis and a 250 ms loss-of-presence grace period. The display deadband is not applied to downstream control values. Interface readability and actuator responsiveness can consequently be tuned independently.

**Figure 2**  
*Mobile Acquisition and Qualitative Gesture Examples*

![Mobile acquisition and qualitative gesture examples](../figures/figure2-mobile-acquisition.png)

*Note.* Original phone screenshots are preserved within the panels. The interface shows 21 landmarks, local VisionKit inference, BLE controls, and qualitative open-hand, fist, and index/middle-extension states. These images do not provide ground-truth angle measurements.

The mini-program uses the system VisionKit hand detector and normalizes its 21-point output. The mobile implementation complements joint angles with a scale-independent path-curl ratio, defined as root-to-tip distance divided by the length of the finger polyline. It combines angle-based and curl-based flexion with weights of 0.6 and 0.4, applies a soft transition at 8% and 92%, and quantizes normalized flexion in 5% steps. The thumb CMC contribution receives a lower weight because its short reference segment amplifies angular noise. Optional depth is merged from the SDK's 21-point output when a numeric depth value is available; missing depth values are set to zero. The browser retains an independent implementation rather than sharing this exact mobile fusion code.

A second mobile route captures camera frames at 5 Hz and sends them to a local PC MediaPipe service on port 8767. The service validates image dimensions, serializes inference with a lock, and returns the same flexion and angle conventions. This option trades additional network traffic for a common MediaPipe backend while retaining the same BLE adapter. Figure 2 presents real mobile captures with landmark overlays and three qualitative gestures. The displayed 30 fps is an acquisition readout, not an end-to-end robot control frequency.

### 2.3 Replay and target adapters

The Three.js replay renders both the landmark skeleton and parameterized fingers driven by filtered joint angles. An orbit camera supports inspection from different viewpoints. This module acts as a visual debugger because users can compare the input hand, numerical values, and reconstructed motion before enabling an actuator.

The physical-hand adapter maps normalized flexion to calibrated servo angles using `s_i = round(open_i + flex_i × (closed_i − open_i) / 100)`. The BLE module discovers the configured device, resolves its service and write characteristic, serializes ASCII commands of the form `servo_i=angle`, and retains only the latest pending frame. Writes are throttled to 10 Hz, and repeated changes within one degree are suppressed. Tracking loss returns the servos to their calibrated open positions, and the mobile frontend also parks the hand when acquisition stops. Figure 3 documents the physical five-servo underactuated hand and its control electronics. Five independently commanded actuators should not be confused with independent control of every mechanical joint.

**Figure 3**  
*Physical Prototype and Control Electronics on a White Background*

![Physical prototype and control electronics on a white background](../figures/figure3-hardware-white.png)

*Note.* Background removal was used only to isolate the photographed subjects; mechanical components, wiring, and interface evidence were not synthetically changed. The photographs document construction and do not establish range, force, precision, or repeatability.

For Minecraft, a zero-dependency Python service listens on port 8765 and exposes the latest frame to a CC:Tweaked Lua controller. Because the Create mechanism lacks an angle sensor in this setup, the Lua program stores accumulated per-finger increments and emits only the remaining redstone-pulse difference. The service marks input stale after one second without an update.

The ORCA adapter listens on port 8766 and provides `print`, `orca`, and `grpc` sinks. Direct mapping produces targets in the 17-joint ORCA order. Eleven joints receive visual flexion inputs: three thumb joints and two joints for each other finger. Four-finger DIP values are not written to nonexistent ORCA v2 joints, while the wrist and five abduction joints remain at configured neutral values by default. Commands are clipped to range of motion and limited to a configurable 25-degree change per frame. When joint angles are absent, normalized flexion can be distributed across the mapped joints. The alternative gRPC path forwards MediaPipe's metric world landmarks to the upstream ORCA teleoperation ingress and retargeter. That upstream optimization is an external capability, not a contribution claimed by this software. A separate direct-joint MuJoCo path (Todorov et al., 2012) reduces dependencies for hardware-free demonstrations.

## 3. Illustrative examples

### 3.1 Minimal reproducible paths

A minimal browser session requires `python -m http.server 8000`, followed by opening `capture.html` on localhost. The Minecraft relay is started with `python bridge_server.py`, and mobile regression checks with `node miniprogram/test/verify.js`. Synthetic ORCA drivers exercise the adapters without a camera or robot. Acquisition, transport, mapping, and failure behavior can therefore be debugged independently. The documented direct-joint simulation route avoids the heavier optional retargeting stack, whereas the full ORCA route uses separately installed upstream packages.

### 3.2 Verification evidence

Table 1 distinguishes fresh verification from results recorded in the repository. For this manuscript, the public mobile suite was rerun on the reviewed snapshot and passed all 60 assertions, and the source snapshot used for verification matched the linked commit byte for byte. These assertions combine deterministic processing tests with mocked page-lifecycle, payload, throttling, and tracking-loss checks. The ORCA suite covers mapping semantics, range limits, neutral behavior, gRPC transport, and mock-hand delivery, but it was not rerun here because its external `orca_core` dependency was unavailable. The 63-float gRPC result measures serialization fidelity; it is not a hand-pose error. Successful mock or simulation execution likewise does not demonstrate physical tracking accuracy.

**Table 1**  
*Software Verification Evidence and Interpretation*

| Check | Reported result | Evidence status and interpretation |
|---|---:|---|
| Mini-program algorithm and page-contract assertions | 60/60 passed | Rerun on the reviewed public snapshot for this manuscript |
| ORCA mapping, gRPC, and mock-hand checks | 28/28 passed | Repository-documented adapter verification; not independently rerun |
| gRPC landmark transport | Maximum absolute difference of 1.85 × 10⁻⁹ over 63 floats | Repository-documented serialization fidelity only |
| Synthetic full-chain retargeting checks | 10/10 passed | Repository-documented integration with the upstream retargeter |
| Synthetic three-process teleoperation run | 270/270 frames delivered at 30 Hz | Transport continuity for one repository-documented run |
| Direct-joint MuJoCo pulse run | 120/120 frames acquired from bridge | Repository-documented hardware-free simulation execution |

*Note.* gRPC = remote procedure call framework. Software assertions and transport continuity are not measurements of anatomical accuracy, end-to-end latency, or physical robot performance.

### 3.3 Physical and simulated demonstrations

The phone screenshots and construction photographs document the mobile acquisition interface and the physical target. They do not show a synchronized motion trial and provide no ground-truth measurements. The software evidence instead comes from mocked contracts, deterministic assertions, and transport tests with clearly stated scopes.

Figure 4 provides a qualitative webcam-to-MuJoCo example using an asymmetric V gesture. Extended index and middle fingers coexist with flexed ring and little fingers, demonstrating that the direct-mapping path is not restricted to binary open/close states. This example uses direct joint mapping rather than validating the upstream world-landmark retargeter.

**Figure 4**  
*Webcam-driven ORCA Pose in MuJoCo*

![Webcam-driven ORCA pose in MuJoCo](../figures/figure4-orca-webcam-mujoco.png)

*Note.* The paired views retain the original camera and simulation content; only the panel titles were replaced with English labels. No ground-truth retargeting error is inferred from this qualitative example.

## 4. Impact

FingerMotionReplay lowers the integration cost of camera-based robotic-hand experiments. Educators can begin with local visualization and synthetic targets before introducing electronics. Researchers can reuse the frame contract and replace only the adapter for a different hand, while hobbyists can inspect a complete path from camera input to an inexpensive physical prototype. Local inference avoids uploading camera frames for the primary browser and VisionKit routes, and mock or simulation sinks reduce the need to debug software on moving hardware.

The project also supplies reusable engineering documentation: calibration semantics, payload conventions, startup procedures, Windows dependency workarounds, and explicit distinctions between transport tests and robot-performance measurements. These materials make the software useful as a reference implementation even when only selected modules are adopted. In particular, the contract permits incremental adoption: a developer may retain the browser visualization while replacing the physical adapter, or reuse the BLE calibration and fail-open behavior with a different acquisition frontend.

The present evidence does not establish synchronized joint-angle accuracy, end-to-end latency, physical range of motion, grasp force, repeatability, or long-term reliability. Monocular occlusion and incompatible landmark conventions remain important limitations. The direct ORCA map intentionally leaves wrist and abduction degrees of freedom neutral unless an experimental landmark-based option is enabled. Production mini-program deployment also requires an HTTPS domain rather than the development-only local-network configuration. Optional ORCA components retain their upstream terms: `orca_core` was MIT-licensed at the time of writing, whereas the upstream `orca_teleop` repository carried no license file, so its code should not be redistributed until those terms are clarified.

## 5. Conclusions

FingerMotionReplay provides an inspectable bridge from local monocular hand acquisition to digital replay and several robotic-hand targets. Its main value lies in a shared data contract, target-specific adapters, explicit tracking-loss behavior, and hardware-free verification paths. The supplied examples demonstrate functional integration while separating software checks from unmeasured physical performance. A licensed release and archived reproducible capsule are the next steps for submission, followed by calibrated evaluation of accuracy, latency, and repeatability on physical targets.

## Acknowledgements

[Funding and acknowledgements to be confirmed.]

## Declaration of competing interest

[Author declaration to be confirmed.]

## References

Casiez, G., Roussel, N., & Vogel, D. (2012). 1€ filter: A simple speed-based low-pass filter for noisy input in interactive systems. *Proceedings of the SIGCHI Conference on Human Factors in Computing Systems*, 2527–2530. https://doi.org/10.1145/2207676.2208639

Christoph, C. C., Eberlein, M., Katsimalis, F., Roberti, A., Sympetheros, A., Vogt, M. R., Liconti, D., Yang, C., Cangan, B. G., Hinchet, R. J., & Katzschmann, R. K. (2025). ORCA: An open-source, reliable, cost-effective, anthropomorphic robotic hand for uninterrupted dexterous task learning. In *2025 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)*. https://doi.org/10.1109/IROS60139.2025.11246681

Todorov, E., Erez, T., & Tassa, Y. (2012). MuJoCo: A physics engine for model-based control. In *2012 IEEE/RSJ International Conference on Intelligent Robots and Systems*. https://doi.org/10.1109/IROS.2012.6386109

Zhang, F., Bazarevsky, V., Vakunov, A., Tkachenka, A., Sung, G., Chang, C.-L., & Grundmann, M. (2020). MediaPipe Hands: On-device real-time hand tracking. *arXiv*. https://doi.org/10.48550/arXiv.2006.10214
