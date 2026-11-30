# ETCCNT301 – Nand to Tetris I: Capstone Project Report

**Project Title:** Make the Computer Draw a Box  
**Student Name:** Yash Kaushik  
**University Roll Number:** `2501010246`  
**Personal Number ($K$):** `46`  
**Institution:** School of Engineering & Technology, K.R. Mangalam University  

---

## 1. Personalization & Box Geometry

From the university roll number `2501010246`, the personal parameter is $K = 46$ (the last two digits). All project-specific parameters are derived deterministically from $K$:

- **Starting Row:** $\text{BOX\_START\_ROW} = K = 46$
- **Box Height:** $\text{BOX\_HEIGHT} = 20$ pixels (rows `46` through `65` inclusive)
- **Box Width:** $\text{BOX\_WIDTH} = 16 \times ((46 \bmod 4) + 1) = 16 \times 3 = 48$ pixels ($3$ consecutive 16-bit words per row, aligned to the left edge)
- **Starting Screen Address:** $16384 + (32 \times 46) = 16384 + 1472 = 17856$
- **Assembler Feature ($K \bmod 3$):** $46 \bmod 3 = 1$ → **Case 1: Line-Numbered Invalid Instruction Message** (prints a clear message with the line number, e.g., `Line 7: invalid instruction ...`, instead of crashing)

---

## 2. Part A – Hack Computer Architecture (HDL)

The Hack computer was implemented across three hierarchical HDL modules:

1. **`CPU.hdl`**: Decodes 16-bit instructions using `instruction[15]` as the opcode (`0` for A-instruction, `1` for C-instruction). During a C-instruction, `instruction[12]` selects between `ARegister` and `inM`, `instruction[11..6]` drives the `ALU` (`zx, nx, zy, ny, f, no`), `instruction[5..3]` controls destination loading (`loadA`, `loadD`, `writeM`), and `instruction[2..0]` evaluates jump conditions against `ALU` status flags `ng` and `zr` to control the `PC`.
2. **`Memory.hdl`**: Maps the 15-bit address bus using `address[13..14]` via `DMux4Way` (write enable) and `Mux4Way16` (read selection) across `RAM16K` (`0x0000–0x3FFF`), `Screen` (`0x4000–0x5FFF`), and `Keyboard` (`0x6000`).
3. **`Computer.hdl`**: Integrates `ROM32K`, `CPU`, and `Memory`, wiring `pc` to `ROM32K`, `instruction` to `CPU`, and `outM`/`writeM`/`addressM`/`inM` between `CPU` and `Memory`, with `reset` propagated to `CPU`.

> **Built-in Chip Note:** Standard built-in Nand2Tetris helper chips (`Not`, `And`, `Or`, `Mux16`, `DMux4Way`, `Mux4Way16`, `ALU`, `ARegister`, `DRegister`, `PC`, `RAM16K`, `ROM32K`, `Screen`, `Keyboard`) were used in the Hardware Simulator alongside the implemented `CPU.hdl`, `Memory.hdl`, and `Computer.hdl`.

### Official Hardware Simulator Test Results

- **`CPU.tst`** (`Project Files/evidence/CPU_test.png`) — *Passed (`Simulation successful: The output file is identical to the compare file`)*:

  ![CPU.tst Simulation Output](Project%20Files/evidence/CPU_test.png)

- **`Memory.tst`** (`Project Files/evidence/Memory_test.png`) — *Passed (`Simulation successful: The output file is identical to the compare file`)*:

  ![Memory.tst Simulation Output](Project%20Files/evidence/Memory_test.png)

- **`ComputerAdd.tst`** (`Project Files/evidence/ComputerAdd_test.png`) — *Passed (`Simulation successful: The output file is identical to the compare file`)*:

  ![ComputerAdd.tst Simulation Output](Project%20Files/evidence/ComputerAdd_test.png)

- **`ComputerMax.tst`** (`Project Files/evidence/ComputerMax_test.png`) — *Passed (`Simulation successful: The output file is identical to the compare file`)*:

  ![ComputerMax.tst Simulation Output](Project%20Files/evidence/ComputerMax_test.png)

- **`ComputerRect.tst`** (`Project Files/evidence/ComputerRect_test.png`) — *Passed (`Simulation successful: The output file is identical to the compare file`)*:

  ![ComputerRect.tst Simulation Output](Project%20Files/evidence/ComputerRect_test.png)

---

## 3. Part B – Two-Pass Hack Assembler (`assembler.py`)

A standalone two-pass Hack assembler was implemented in Python without `eval()`, using explicit parsing and validated lookup tables (`DEST_TABLE`, `COMP_TABLE`, `JUMP_TABLE`, `PREDEFINED_SYMBOLS`):

- **Pass 1 (`first_pass`)**: Strips `//` comments and whitespace, preserves original 1-based source line numbers, records `(LABEL)` ROM addresses without consuming instruction addresses, and rejects malformed or duplicate/reserved label declarations with a line-numbered error.
- **Pass 2 (`second_pass`)**: Translates A-instructions (`0` + 15-bit binary, allocating new variables sequentially from RAM address `16`) and C-instructions (`111` + 7-bit `comp` + 3-bit `dest` + 3-bit `jump`).
- **Case 1 Extra Feature ($46 \bmod 3 = 1$)**: For any wrong line (invalid A-instruction such as empty `@` or constant `> 32767`, malformed label, empty `dest`/`jump`, or invalid C-instruction mnemonic), `assembler.py` catches `AssemblerError`, prints a clear line-numbered message (`Line <N>: invalid instruction ...`) to `stderr` instead of crashing with a Python traceback, exits with status `1`, and avoids writing a partial `.hack` file.

### Verification Results
- **Unit Tests (`Project Files/tests/test_assembler.py`)**: All 5 tests passed (`test_a_instructions_and_predefined_symbols`, `test_c_instructions`, `test_labels_and_variables`, `test_case1_invalid_instructions_report_line_number`, `test_case1_cli_preserves_line_number_without_crashing`).
- **Official Assembler Comparison (`Project Files/tests/compare_outputs.py`)**: Script ready to compare `Add.asm`, `Max.asm`, `Rect.asm`, and `Pong.asm` line-by-line against the official Nand2Tetris assembler.

---

## 4. Part C – Interactive Box Program (`Box.asm` & `Box.hack`)

`Box.asm` continuously monitors `KBD` (`RAM[24576]`) in `MAIN_LOOP`:
- When `KBD != 0`, `DRAW_BOX` sets `fill_val = -1` (`0xFFFF`, 16 black pixels).
- When `KBD == 0`, `CLEAR_BOX` sets `fill_val = 0` (`0x0000`, 16 white pixels).
- `FILL_BOX` initializes `row_addr = 17856` and `row_count = 20`. `ROW_LOOP` iterates over the 20 rows, `COL_LOOP` writes `fill_val` to 3 consecutive words (`48` pixels), and `NEXT_ROW` advances `row_addr` by `32` words. Only the `60` words belonging to the rectangle are modified.

`Box.hack` was assembled directly using `python assembler.py Box.asm Box.hack` and verified programmatically with `tests/test_box_simulation.py` (`test_draw_and_clear_box`: passed).

### CPU Emulator Output Screenshot
- **`Box.hack` running in CPU Emulator** (`Project Files/evidence/Box_output.png`) — *Displays the 48 × 20 black box at row 46 (`RAM[17856]`):*

  ![Box.hack Screen Output](Project%20Files/evidence/Box_output.png)

---

## 5. Development Mistake & Fix

During the implementation of `Box.asm`, the row-advance step in `NEXT_ROW` initially used `M=M+D` to add `32` (`D`) to `row_addr` (`M`). When `assembler.py` was executed on `Box.asm`, the Case 1 error handler cleanly rejected the instruction without crashing and printed `Line 78: invalid instruction 'M=M+D' (invalid comp 'M+D')`. In the Hack ALU specification, addition between `D` and `M` is only encoded as `D+M` (`1000010`); `M+D` is not a valid mnemonic in the Hack C-instruction `comp` table. Replacing `M=M+D` with `M=D+M` resolved the error immediately, and `Box.asm` assembled cleanly into `Box.hack` and passed the `test_box_simulation.py` verification.
