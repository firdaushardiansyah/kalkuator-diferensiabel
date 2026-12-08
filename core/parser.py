"""Tokenizer dan parser recursive-descent aman untuk ekspresi aljabar satu variabel (x)."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Union


class ParseError(ValueError):
    """Kesalahan parsing ekspresi matematika dengan pesan ramah berbahasa Indonesia."""


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    pos: int


# Definisi node AST
@dataclass(frozen=True)
class NumNode:
    value: Fraction


@dataclass(frozen=True)
class VarNode:
    name: str


@dataclass(frozen=True)
class NegNode:
    operand: "ExprNode"


@dataclass(frozen=True)
class BinOpNode:
    op: str  # '+', '-', '*', '/', '^'
    left: "ExprNode"
    right: "ExprNode"


ExprNode = Union[NumNode, VarNode, NegNode, BinOpNode]


def tokenize(text: str) -> list[Token]:
    """Mengubah string masukan menjadi daftar token yang valid."""
    if not isinstance(text, str) or not text.strip():
        raise ParseError("Masukan tidak boleh kosong.")

    tokens: list[Token] = []
    i = 0
    n = len(text)

    while i < n:
        ch = text[i]

        if ch.isspace():
            i += 1
            continue

        if ch == ",":
            raise ParseError(
                "Gunakan tanda titik (.) untuk bilangan desimal, bukan koma (,)."
            )

        if ch.isdigit() or ch == ".":
            start = i
            dot_count = 0
            while i < n and (text[i].isdigit() or text[i] == "."):
                if text[i] == ".":
                    dot_count += 1
                i += 1
            raw = text[start:i]
            if dot_count > 1 or raw == "." or raw.endswith("."):
                raise ParseError(
                    f"Format bilangan '{raw}' tidak valid pada posisi {start + 1}."
                )
            # Tolak huruf yang menempel langsung selain 'x', akan ditangani di iterasi berikutnya
            # Kecuali jika ada pola angka diikuti huruf bukan x, mis. 2y -> ditangani saat token IDENT
            tokens.append(Token("NUMBER", raw, start))
            continue

        if ch.isalpha() or ch == "_":
            start = i
            while i < n and (text[i].isalnum() or text[i] == "_"):
                i += 1
            ident = text[start:i]
            if ident == "x":
                tokens.append(Token("VAR", "x", start))
            elif ident == "X":
                raise ParseError(
                    "Gunakan huruf kecil 'x' untuk variabel, bukan 'X'."
                )
            else:
                raise ParseError(
                    f"Simbol atau kata '{ident}' tidak dikenali. "
                    "Hanya gunakan angka, variabel 'x', operator +, -, *, /, ^, dan tanda kurung."
                )
            continue

        if ch == "+":
            tokens.append(Token("PLUS", "+", i))
            i += 1
            continue

        if ch == "-":
            tokens.append(Token("MINUS", "-", i))
            i += 1
            continue

        if ch == "*":
            if i + 1 < n and text[i + 1] == "*":
                tokens.append(Token("POW", "**", i))
                i += 2
            else:
                tokens.append(Token("MUL", "*", i))
                i += 1
            continue

        if ch == "/":
            tokens.append(Token("DIV", "/", i))
            i += 1
            continue

        if ch == "^":
            tokens.append(Token("POW", "^", i))
            i += 1
            continue

        if ch == "(":
            tokens.append(Token("LPAREN", "(", i))
            i += 1
            continue

        if ch == ")":
            tokens.append(Token("RPAREN", ")", i))
            i += 1
            continue

        raise ParseError(
            f"Karakter '{ch}' tidak valid pada posisi {i + 1}. "
            "Hanya gunakan angka, variabel x, operator +, -, *, /, ^, dan tanda kurung."
        )

    tokens.append(Token("EOF", "", n))
    return tokens


class _RecursiveDescentParser:
    """Parser recursive-descent untuk tata bahasa ekspresi aljabar terbatas."""

    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.pos = 0

    def current(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse(self) -> ExprNode:
        node = self._parse_expr()
        if self.current().kind != "EOF":
            tok = self.current()
            if tok.kind == "RPAREN":
                raise ParseError(
                    f"Tanda kurung tutup ')' berlebih pada posisi {tok.pos + 1}."
                )
            raise ParseError(
                f"Token tidak terduga '{tok.value}' pada posisi {tok.pos + 1}."
            )
        return node

    def _parse_expr(self) -> ExprNode:
        node = self._parse_term()
        while self.current().kind in ("PLUS", "MINUS"):
            tok = self.advance()
            op = "+" if tok.kind == "PLUS" else "-"
            right = self._parse_term()
            node = BinOpNode(op, node, right)
        return node

    def _can_start_implicit_mul(self, prev_end_kind: str, next_tok: Token) -> bool:
        """Menentukan apakah token berikutnya memulai perkalian implisit."""
        if prev_end_kind in ("NUMBER", "VAR", "RPAREN"):
            if next_tok.kind in ("VAR", "LPAREN"):
                return True
            if prev_end_kind == "RPAREN" and next_tok.kind == "NUMBER":
                return True
        return False

    def _parse_term(self) -> ExprNode:
        node, end_kind = self._parse_unary()
        while True:
            tok = self.current()
            if tok.kind == "MUL":
                self.advance()
                right, end_kind = self._parse_unary()
                node = BinOpNode("*", node, right)
            elif tok.kind == "DIV":
                self.advance()
                right, right_end_kind = self._parse_unary()
                # Cegah penulisan ambigu seperti 1/2x atau 1/x(x+1)
                if self._can_start_implicit_mul(right_end_kind, self.current()):
                    raise ParseError(
                        "Penulisan pembagian diikuti perkalian implisit bersifat ambigu "
                        "(contoh: 1/2x). Gunakan tanda kurung, misalnya (1/2)x atau 1/(2x)."
                    )
                node = BinOpNode("/", node, right)
                end_kind = right_end_kind
            elif self._can_start_implicit_mul(end_kind, tok):
                right, end_kind = self._parse_unary()
                node = BinOpNode("*", node, right)
            elif end_kind == "VAR" and tok.kind == "NUMBER":
                raise ParseError(
                    "Penulisan variabel diikuti angka tanpa operator tidak valid. "
                    "Tulis angka di depan variabel (misal 2x) atau gunakan '*' (misal x*2) atau '^' (misal x^2)."
                )
            else:
                break
        return node

    def _parse_unary(self) -> tuple[ExprNode, str]:
        tok = self.current()
        if tok.kind == "PLUS":
            self.advance()
            return self._parse_unary()
        if tok.kind == "MINUS":
            self.advance()
            operand, end_kind = self._parse_unary()
            return NegNode(operand), end_kind
        return self._parse_power()

    def _parse_power(self) -> tuple[ExprNode, str]:
        base, end_kind = self._parse_atom()
        if self.current().kind == "POW":
            self.advance()
            exp, exp_end_kind = self._parse_unary()
            return BinOpNode("^", base, exp), exp_end_kind
        return base, end_kind

    def _parse_atom(self) -> tuple[ExprNode, str]:
        tok = self.current()
        if tok.kind == "NUMBER":
            self.advance()
            try:
                val = Fraction(tok.value)
            except ValueError as exc:
                raise ParseError(f"Bilangan '{tok.value}' tidak valid.") from exc
            return NumNode(val), "NUMBER"

        if tok.kind == "VAR":
            self.advance()
            return VarNode("x"), "VAR"

        if tok.kind == "LPAREN":
            open_pos = tok.pos
            self.advance()
            if self.current().kind == "RPAREN":
                raise ParseError(
                    f"Tanda kurung kosong '()' tidak valid pada posisi {open_pos + 1}."
                )
            inner = self._parse_expr()
            if self.current().kind != "RPAREN":
                raise ParseError(
                    f"Tanda kurung tidak seimbang: '(' pada posisi {open_pos + 1} belum ditutup."
                )
            self.advance()
            return inner, "RPAREN"

        if tok.kind == "EOF":
            raise ParseError("Ekspresi belum lengkap di akhir masukan.")

        raise ParseError(
            f"Ekspresi tidak valid di dekat '{tok.value}' pada posisi {tok.pos + 1}."
        )


def parse_expression(text: str) -> ExprNode:
    """Mem-parsing string ekspresi aljabar menjadi AST secara aman."""
    tokens = tokenize(text)
    parser = _RecursiveDescentParser(tokens)
    return parser.parse()


def _eval_constant_ast(node: ExprNode) -> Fraction:
    """Mengevaluasi AST yang tidak memuat variabel x menjadi Fraction eksak."""
    if isinstance(node, NumNode):
        return node.value
    if isinstance(node, VarNode):
        raise ParseError("Nilai konstanta tidak boleh memuat variabel 'x'.")
    if isinstance(node, NegNode):
        return -_eval_constant_ast(node.operand)
    if isinstance(node, BinOpNode):
        left = _eval_constant_ast(node.left)
        right = _eval_constant_ast(node.right)
        if node.op == "+":
            return left + right
        if node.op == "-":
            return left - right
        if node.op == "*":
            return left * right
        if node.op == "/":
            if right == 0:
                raise ParseError("Pembagian dengan nol pada nilai konstanta tidak valid.")
            return left / right
        if node.op == "^":
            if right.denominator != 1:
                raise ParseError("Pangkat konstanta harus berupa bilangan bulat.")
            exp_int = int(right)
            if abs(exp_int) > 20:
                raise ParseError("Pangkat terlalu besar.")
            if left == 0 and exp_int < 0:
                raise ParseError("Nol berpangkat negatif tidak terdefinisi.")
            return left ** exp_int
    raise ParseError("Bentuk konstanta tidak valid.")


def parse_constant_fraction(text: str, label: str = "Nilai") -> Fraction:
    """Mem-parsing input konstanta (bulat, desimal, pecahan seperti 1/2) menjadi Fraction."""
    if not isinstance(text, str) or not text.strip():
        raise ParseError(f"{label} tidak boleh kosong.")
    ast = parse_expression(text)
    return _eval_constant_ast(ast)


def ast_to_latex(node: ExprNode, parent_prec: int = 0) -> str:
    """Mengubah AST menjadi representasi LaTeX yang sesuai bentuk input pengguna."""
    if isinstance(node, NumNode):
        val = node.value
        if val.denominator == 1:
            return str(val.numerator)
        if val.numerator < 0:
            return rf"-\frac{{{abs(val.numerator)}}}{{{val.denominator}}}"
        return rf"\frac{{{val.numerator}}}{{{val.denominator}}}"

    if isinstance(node, VarNode):
        return node.name

    if isinstance(node, NegNode):
        inner = ast_to_latex(node.operand, 3)
        s = f"-{inner}"
        return f"({s})" if parent_prec > 2 else s

    if isinstance(node, BinOpNode):
        if node.op == "+":
            s = f"{ast_to_latex(node.left, 1)} + {ast_to_latex(node.right, 1)}"
            return f"({s})" if parent_prec > 1 else s
        if node.op == "-":
            s = f"{ast_to_latex(node.left, 1)} - {ast_to_latex(node.right, 2)}"
            return f"({s})" if parent_prec > 1 else s
        if node.op == "*":
            left_s = ast_to_latex(node.left, 2)
            right_s = ast_to_latex(node.right, 2)
            # Gunakan titik kali jika angka bertemu angka atau pecahan
            if isinstance(node.left, NumNode) and isinstance(node.right, VarNode):
                s = f"{left_s}{right_s}"
            elif isinstance(node.left, NumNode) and isinstance(node.right, BinOpNode) and node.right.op == "^" and isinstance(node.right.left, VarNode):
                s = f"{left_s}{right_s}"
            elif isinstance(node.right, BinOpNode) and node.right.op in ("+", "-"):
                s = f"{left_s}({ast_to_latex(node.right, 0)})"
            elif isinstance(node.left, BinOpNode) and node.left.op in ("+", "-") and isinstance(node.right, VarNode):
                s = f"({ast_to_latex(node.left, 0)}){right_s}"
            elif isinstance(node.left, BinOpNode) and node.left.op in ("+", "-") and isinstance(node.right, BinOpNode) and node.right.op in ("+", "-"):
                s = f"({ast_to_latex(node.left, 0)})({ast_to_latex(node.right, 0)})"
            else:
                s = rf"{left_s} \cdot {right_s}"
            return f"({s})" if parent_prec > 2 else s
        if node.op == "/":
            num_s = ast_to_latex(node.left, 0)
            den_s = ast_to_latex(node.right, 0)
            return rf"\frac{{{num_s}}}{{{den_s}}}"
        if node.op == "^":
            base_s = ast_to_latex(node.left, 4)
            if isinstance(node.left, (NegNode, BinOpNode)) and node.left.op != "/":
                base_s = f"({ast_to_latex(node.left, 0)})"
            elif isinstance(node.left, BinOpNode) and node.left.op == "/":
                base_s = rf"\left({ast_to_latex(node.left, 0)}\right)"
            elif isinstance(node.left, NumNode) and node.left.value < 0:
                base_s = f"({ast_to_latex(node.left, 0)})"
            exp_s = ast_to_latex(node.right, 0)
            return f"{{{base_s}}}^{{{exp_s}}}"
    return ""
