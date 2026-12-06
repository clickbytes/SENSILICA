# Candidate datasets: licence audit

Result of I-0006 under D-0007, 2026-12-06. This is the project's own record of what was read, not legal advice. *Eligible* means a licence was quoted from a primary page (reading level extract); *provisional* means only secondary pages were read; *not eligible* means no licence stated for the data, or an agreement and fee, or not read.

| Dataset | Modality | Licence found | Where read | Status | Source |
| --- | --- | --- | --- | --- | --- |
| VisTouch | vision, touch, audio, synchronised | CC BY 4.0 on the data files, MIT on the code | README and `DATA_LICENSE` | **eligible by licence; access not established**: data on Baidu Netdisk, which needs an account | [S-0023](../sources/S-0023.md) |
| Speech Commands v0.02 | audio | CC BY 4.0 (README and LICENSE inside the archive); no attempt to identify speakers (Hugging Face card) | the archive itself, sha256 `af14739e...ff58` | **eligible** | [S-0017](../sources/S-0017.md) |
| Common Phone 1.0 | audio, six languages | CC0 on the Zenodo record; also the Common Voice Legal Terms; no identification of speakers | Zenodo record | provisional (Legal Terms unread) | [S-0019](../sources/S-0019.md) |
| VoxPopuli | audio | CC0 per a mirror card; raw audio under the European Parliament notice; code reported non-commercial | search summaries | provisional | [S-0020](../sources/S-0020.md) |
| Touch and Go | vision, touch | CC BY 4.0 attached to the paper; none stated for the data files | project page | not eligible until the data licence is read | [S-0021](../sources/S-0021.md) |
| TVL | vision, touch, language | none stated for the data (code and checkpoints Apache 2.0) | dataset card | not eligible | [S-0022](../sources/S-0022.md) |
| TIMIT (LDC93S1) | audio | LDC User Agreement for Non-Members; fee not confirmed | search summary | not eligible without the author's decision | [S-0018](../sources/S-0018.md) |
| CLARIN-PL speech | audio, Polish | differs by corpus | search summaries | not eligible until a corpus record is read | [S-0024](../sources/S-0024.md) |
| MLPerf Tiny | tasks and reference code | repository and dataset licences not read | none | not read | [S-0008](../sources/S-0008.md) |
| ObjectFolder Real | vision, audio, touch (not simultaneous) | not found | none | not read | [S-0009](../sources/S-0009.md) |
| Hoi!, AV-HuBERT | | not searched | none | not read | none |

The set that serves [Q-0015](../questions/Q-0015.md) now: Speech Commands v0.02 for audio, downloaded and read. VisTouch for synchronised vision, touch and audio is eligible by licence but its data sit on Baidu Netdisk and have not been obtained; vision and touch wait for that or for another dataset. Whether either has the labels, the splits by speaker, object and session, and the synchronisation that BENCHMARKS.md requires is not established.

Patents, freedom to operate and competing systems are not covered and are not asserted here (T-0004).
