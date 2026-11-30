"""Unit tests for the two-pass Hack assembler (assembler.py)."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

CAPSTONE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE_DIR))

import assembler  # noqa: E402


class TestHackAssembler(unittest.TestCase):
    def test_a_instructions_and_predefined_symbols(self):
        src = [
            "// Predefined symbols test",
            "@0",
            "@21",
            "@32767",
            "@SP",
            "@R15",
            "@SCREEN",
            "@KBD",
        ]
        code, _ = assembler.assemble_lines(src)
        self.assertEqual(
            code,
            [
                "0000000000000000",  # @0
                "0000000000010101",  # @21
                "0111111111111111",  # @32767
                "0000000000000000",  # @SP (0)
                "0000000000001111",  # @R15 (15)
                "0100000000000000",  # @SCREEN (16384)
                "0110000000000000",  # @KBD (24576)
            ],
        )

    def test_c_instructions(self):
        src = [
            "D=A",
            "M=D+1;JGT",
            "0;JMP",
            "AMD=D-M;JNE",
        ]
        code, _ = assembler.assemble_lines(src)
        self.assertEqual(
            code,
            [
                "1110110000010000",  # D=A
                "1110011111001001",  # M=D+1;JGT
                "1110101010000111",  # 0;JMP
                "1111010011111101",  # AMD=D-M;JNE
            ],
        )

    def test_labels_and_variables(self):
        src = [
            "   // Forward jump",
            "   @END",
            "   0;JMP",
            "(LOOP)",
            "   @count   // First variable -> RAM[16]",
            "   M=M+1",
            "   @total   // Second variable -> RAM[17]",
            "   M=D",
            "   @count   // Reuses RAM[16]",
            "   D=M",
            "   @LOOP    // Backward jump -> ROM[2]",
            "   0;JMP",
            "(END)",
            "   @END",
            "   0;JMP",
        ]
        code, symtab = assembler.assemble_lines(src)
        self.assertEqual(symtab["LOOP"], 2)
        self.assertEqual(symtab["END"], 10)
        self.assertEqual(symtab["count"], 16)
        self.assertEqual(symtab["total"], 17)
        self.assertEqual(len(code), 12)
        for line in code:
            self.assertEqual(len(line), 16)
            self.assertTrue(set(line).issubset({"0", "1"}))

    def test_case1_invalid_instructions_report_line_number(self):
        invalid_cases = [
            ("@", "Line 1: invalid instruction"),
            ("@40000", "Line 1: invalid instruction"),
            ("@-5", "Line 1: invalid instruction"),
            ("(UNCLOSED", "Line 1: invalid instruction"),
            ("=D", "Line 1: invalid instruction"),
            ("D;", "Line 1: invalid instruction"),
            ("M=M+D", "Line 1: invalid instruction"),
        ]
        for bad_line, expected_prefix in invalid_cases:
            with self.subTest(bad_line=bad_line):
                with self.assertRaises(assembler.AssemblerError) as ctx:
                    assembler.assemble_lines([bad_line])
                self.assertIn(expected_prefix, str(ctx.exception))

    def test_case1_cli_preserves_line_number_without_crashing(self):
        src = "\n".join(
            [
                "// Header comment",
                "",
                "@10",
                "D=A",
                "(LOOP)",
                "// Another comment",
                "D=INVALID   // line 7",
                "0;JMP",
            ]
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            asm_path = Path(tmpdir) / "bad.asm"
            hack_path = Path(tmpdir) / "bad.hack"
            asm_path.write_text(src, encoding="utf-8")
            err_buf = io.StringIO()
            with contextlib.redirect_stderr(err_buf):
                rc = assembler.main([str(asm_path), str(hack_path)])
            self.assertEqual(rc, 1)
            self.assertFalse(hack_path.exists())
            err_msg = err_buf.getvalue().strip()
            self.assertTrue(err_msg.startswith("Line 7: invalid instruction"), err_msg)


if __name__ == "__main__":
    unittest.main()
