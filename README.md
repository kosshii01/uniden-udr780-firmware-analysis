# Uniden UDR780 firmware analysis

Read-only reverse engineering of the manufacturer-distributed UDR777HD / UDR780HD monitor update, `UDR77760.bin`. This is independent research, not an official Uniden project, not a modified firmware release, and **not proof of compatibility with the Japanese UCL9001**.

## Findings (2026-12-20)

- Sample build: `UDR780-FN-V0.07-160816`, SHA-256 `5c171fb5c907806a6f7cd5e0c62c817239644a2b3284ebb6ea7064281e0094e1`.
- Ghidra 12.2 identified 198,106 instructions and 2,738 functions. A first decompile pass succeeded on 2,734 functions; retry recovered 2 additional functions (2,736/2,738). A 300-second diagnostic retry confirmed both remaining failures were native decompiler crashes in under 0.1 seconds, not timeouts. Limiting jump-table recovery produced partial C text for both; all 13 dispatch cases were then independently reconstructed from ARM branch instructions for each (see Japanese report). Default pseudo-C coverage is 99.927%; C-text output with the fallback is 100%, but two functions have incomplete automatic control-flow recovery. This is coverage of the recognized functions, not proof that all executable code or semantics were recovered.
- Separate boot and main ARM vector tables are consistent with file offsets 0x100 and 0x2200, with base mappings 0x60000000 and 0x80000000 respectively. ARMv5T is an analysis choice, not a verified processor model.
- SD capacity classification includes boundaries near 64, 128, 256 and 512 GB. The function takes a different classification branch above the highest boundary; this does not establish that 512 GB or 1 TB cards work.
- An overwrite recording initialization routine attempts to retain about 500 MiB of free space before capture.
- Native H.264 resolution settings explicitly include 1920×1072 and 1280×720. The generated SPS uses profile_idc 66 (Baseline).
- The RF receive-to-ASF recording path shares a ring buffer between receiver and recorder. The traced path packetizes received video instead of directly invoking re-encoding. A separate TX encoder task contains adaptive size-based compression control; its connection to the recording source, exact rate units, and applicability to the domestic model are unverified.

- Ten domestic-model ASF recordings were inspected without transcoding: 6,120 slice headers, QP 24–31, all 210 IDR frames at QP 31, and near-30-frame GOPs. Average video bitrate is 4.111 Mbps. A fixed ASF header bitrate value (2,443,182 bps) matches two overseas firmware templates but is below the observed rate; it is not the encoder target. No private footage or file identifiers are included.

- Final audit: two indirectly registered codec task entries were manually defined and successfully decompiled (2,740 recognized functions total, 2,738 ordinary C outputs, two partial C outputs with manually verified branches). The TX task has a conditional 30-frame period and QP-like lower bound 24; it does not reproduce the exact observed IDR QP 31 and 4.111 Mbps. This read-only analysis phase is concluded; domestic firmware and physical compatibility tests remain pending.

## Phase 2 — camera control (2026-12-20)

- Reopened the 2,740-function Ghidra project read-only; 18 selected functions re-decompiled successfully. Traced resolution selection through shared per-camera state into RF control data construction, and identified the corresponding receive-side camera capability information.
- No explicit arbitrary bitrate/QP/GOP setting or camera OTA update chain was identified in the examined control paths. P2P quality-related behavior remains a candidate, not proof of SD recording bitrate control. See [Phase 2 Japanese report](PHASE2.ja.md).

## Files

- [Japanese technical report](REPORT.ja.md)
- [Read-only inspection script](inspect_firmware.py)
- [Ghidra setup and export instructions](REPRODUCE.md)
- [Final function index](function_index.csv)

The repository intentionally does **not** redistribute vendor firmware, full vendor-derived assembly/decompiled source, device credentials, personal recordings or private identifiers.

Obtain the original update from [Uniden support](https://www.uniden.info/download/index.cfm?s=ULC58). Do not flash this file onto a different model. No hardware flash, firmware patch, or live device test was performed.

## 日本語

メーカー配布の海外版ファームウェアを対象に、録画容量・SDカード・映像圧縮の動作を読み取り専用で調査したものです。国内版UCL9001との互換性は未確認です。詳しくは日本語レポートを参照してください。
