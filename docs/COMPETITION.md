# Prior-art and competitor map

Research queue, not a verified product comparison. Historical leads retained; verify versions, availability, power measurement boundaries, licenses, and claims against original documentation before registering evidence. No claim of novelty or freedom to operate.

| Area | Leads | Differentiation to test |
| --- | --- | --- |
| Audio ASIC | Syntiant NDP, SynSense Xylo Audio, POLYN, Ambiq, Infineon, PersASR, U-Sparta | Task-specific energy, phonetic representation |
| Embedded speech | Whisper, whisper.cpp, Vosk, sherpa-onnx, Picovoice, Sensory, Oído | Can MCU/DSP already meet our target? |
| Phonetics | Allosaurus, AlloVera, Allophant, PhoneticXEUS, PanPhon, PHOIBLE | Language transfer, IPA versus attributes |
| Speech tokens | HuBERT, Mimi/Moshi, SpeechTokenizer | Streaming fidelity and compatibility |
| Audio/video | AV-HuBERT, XMOS, Prophesee/Sony, SynSense Speck | Cross-modal gating |
| Neuromorphic | Innatera, SynSense, Intel Loihi, NIR, NeuroBench | Event-native versus dense/hybrid |
| Robotics | NVIDIA Jetson/Isaac, Qualcomm, Bosch sensor hubs, ST ISPU | Local sensing complementing general AI |
| Touch | GelSight, DIGIT, DIGIT 360, Sparsh, Digit Plexus, XELA uSkin, ReSkin, TacTip, NeuroTac | Sensor-independent primitives and safety |
| Physical properties | ObjectFolder, ImageBind, UniTouch, Touch and Go, TVL, TacX, active perception literature | Explicit uncertainty/provenance versus embeddings |
| Delta processing | DeltaCNN, MotionDeltaCNN, temporal sparsity | Real savings with noise and overhead |
| Architecture search | Timeloop/Accelergy, MAESTRO, ZigZag, HAQ, NAAS, Eyeriss, Chipyard, ESP, PULP, OpenROAD AutoTuner, DSO.ai | Joint sensory algorithm, circuit and physical search |
| Standards | IEEE 1451/TEDS, I3C, AER, SensorThings, NIR, ISO machinery safety | Adopt existing layers |

Potential evolution (scenario, not announcements): edge inference moves closer to receptors; multimodal accelerators may integrate event streams and local state; tactile systems may require distributed computation and fast protective responses; architecture generators increasingly optimize system data movement.

Patent leads to audit: US4624010A, US4852170A, US5027408A, US5168524A, US7725319B2, US8831947B2, EP4231283A1, US20250214255A1. Titles, claims, families, jurisdictions and status must be checked.

Rechecked leads: [DeltaCNN](https://openaccess.thecvf.com/content/CVPR2022/html/Parger_DeltaCNN_End-to-End_CNN_Inference_of_Sparse_Frame_Differences_in_Videos_CVPR_2022_paper.html) describes sparse frame updates; [NeuroBench](https://www.nature.com/articles/s41467-025-56739-4) provides algorithm and system benchmarking methodology. Only public extracts/abstracts consulted; no quantitative result imported.
