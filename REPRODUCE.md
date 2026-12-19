# Reproducing the read-only analysis

Use Ghidra 12.2 with 64-bit JDK 25, and obtain UDR77760.bin separately from the manufacturer. Verify the SHA-256 printed by:

    python inspect_firmware.py UDR77760.bin

In Ghidra, import as Raw Binary, language ARM:LE:32:v5t default compiler. Choose base 0x60000000. Split the memory block at 0x60002200, move the main block to 0x80000000, and make the file header non-executable. The region after the first JPEG resource (file offset 0x10D000) was treated as non-executable in the analysis. Seed the reset entry points 0x60001750 and 0x800DF038, then use automatic analysis. Ghidra's function identification and decompiler may yield slightly different results with different settings.

Export an instruction listing and function inventory locally. The included Python script verifies sample identity and reads the known fields; it does not modify the binary. Full vendor-derived assembly/pseudocode is not included.

No installation on a recorder is needed for this analysis.
