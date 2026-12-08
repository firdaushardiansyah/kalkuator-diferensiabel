"""Representasi dan operasi eksak polinomial atas bilangan rasional (Fraction)."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
from typing import Iterable, Union


class MathDomainError(ValueError):
    """Kesalahan matematika atau batasan domain/derajat."""


def _lcm(a: int, b: int) -> int:
    return abs(a * b) // math.gcd(a, b) if a and b else 0


def _factor_square(n: int) -> tuple[int, int]:
    """Memfaktorkan bilangan bulat positif n = k^2 * m dengan m bebas kuadrat."""
    if n <= 0:
        raise ValueError("n harus positif")
    k = 1
    m = n
    d = 2
    while d * d <= m:
        while m % (d * d) == 0:
            k *= d
            m //= d * d
        d += 1 if d == 2 else 2
    return k, m


@dataclass(frozen=True)
class QuadraticRadicalRoot:
    """Akar kuadrat eksak berbentuk (p + q * sqrt(m)) / d dengan m bebas kuadrat > 1."""

    p: int
    q: int  # bertanda (+/-)
    m: int
    d: int  # selalu > 0

    def to_float(self) -> float:
        return (self.p + self.q * math.sqrt(self.m)) / self.d

    def to_latex(self) -> str:
        rad = rf"\sqrt{{{self.m}}}"
        q_abs = abs(self.q)
        q_part = rad if q_abs == 1 else f"{q_abs}{rad}"
        sign = "+" if self.q > 0 else "-"
        if self.p == 0:
            num = q_part if self.q > 0 else f"-{q_part}"
        else:
            num = f"{self.p} {sign} {q_part}"
        if self.d == 1:
            return num
        return rf"\frac{{{num}}}{{{self.d}}}"

    def to_plain(self) -> str:
        rad = f"√{self.m}"
        q_abs = abs(self.q)
        q_part = rad if q_abs == 1 else f"{q_abs}{rad}"
        sign = "+" if self.q > 0 else "-"
        if self.p == 0:
            num = q_part if self.q > 0 else f"-{q_part}"
        else:
            num = f"{self.p} {sign} {q_part}"
        if self.d == 1:
            return num
        return f"({num})/{self.d}"


ExactRoot = Union[Fraction, QuadraticRadicalRoot]


@dataclass(frozen=True)
class RootAnalysis:
    """Hasil analisis akar real polinomial berderajat <= 2."""

    roots: tuple[ExactRoot, ...]
    has_real_roots: bool
    is_repeated: bool = False
    discriminant: Fraction | None = None


class Polynomial:
    """Polinomial eksak dengan koefisien Fraction (urutan pangkat menaik)."""

    def __init__(self, coeffs: Iterable[Union[Fraction, int, str]]) -> None:
        raw = [Fraction(c) for c in coeffs]
        while len(raw) > 1 and raw[-1] == 0:
            raw.pop()
        if not raw:
            raw = [Fraction(0)]
        self._coeffs: tuple[Fraction, ...] = tuple(raw)

    @classmethod
    def zero(cls) -> "Polynomial":
        return cls([Fraction(0)])

    @classmethod
    def constant(cls, val: Union[Fraction, int]) -> "Polynomial":
        return cls([Fraction(val)])

    @classmethod
    def x(cls) -> "Polynomial":
        return cls([Fraction(0), Fraction(1)])

    @property
    def coeffs(self) -> tuple[Fraction, ...]:
        return self._coeffs

    @property
    def is_zero(self) -> bool:
        return len(self._coeffs) == 1 and self._coeffs[0] == 0

    @property
    def is_constant(self) -> bool:
        return len(self._coeffs) == 1

    @property
    def degree(self) -> int:
        return len(self._coeffs) - 1

    @property
    def leading_coeff(self) -> Fraction:
        return self._coeffs[-1]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Polynomial):
            return NotImplemented
        return self._coeffs == other._coeffs

    def __hash__(self) -> int:
        return hash(self._coeffs)

    def __neg__(self) -> "Polynomial":
        return Polynomial([-c for c in self._coeffs])

    def __add__(self, other: "Polynomial") -> "Polynomial":
        n = max(len(self._coeffs), len(other._coeffs))
        res = [
            (self._coeffs[i] if i < len(self._coeffs) else Fraction(0))
            + (other._coeffs[i] if i < len(other._coeffs) else Fraction(0))
            for i in range(n)
        ]
        return Polynomial(res)

    def __sub__(self, other: "Polynomial") -> "Polynomial":
        n = max(len(self._coeffs), len(other._coeffs))
        res = [
            (self._coeffs[i] if i < len(self._coeffs) else Fraction(0))
            - (other._coeffs[i] if i < len(other._coeffs) else Fraction(0))
            for i in range(n)
        ]
        return Polynomial(res)

    def __mul__(self, other: "Polynomial") -> "Polynomial":
        if self.is_zero or other.is_zero:
            return Polynomial.zero()
        res = [Fraction(0)] * (len(self._coeffs) + len(other._coeffs) - 1)
        for i, a in enumerate(self._coeffs):
            if a == 0:
                continue
            for j, b in enumerate(other._coeffs):
                if b == 0:
                    continue
                res[i + j] += a * b
        return Polynomial(res)

    def scale(self, c: Fraction) -> "Polynomial":
        return Polynomial([coef * c for coef in self._coeffs])

    def div_const(self, c: Fraction) -> "Polynomial":
        if c == 0:
            raise MathDomainError("Pembagian dengan nol tidak terdefinisi.")
        return Polynomial([coef / c for coef in self._coeffs])

    def __pow__(self, exponent: int) -> "Polynomial":
        if exponent < 0:
            raise MathDomainError("Pangkat polinomial harus bilangan bulat non-negatif.")
        if exponent == 0:
            return Polynomial.constant(1)
        result = Polynomial.constant(1)
        base = self
        exp = exponent
        while exp > 0:
            if exp & 1:
                result = result * base
            exp >>= 1
            if exp > 0:
                base = base * base
        return result

    def evaluate(self, x_val: Fraction) -> Fraction:
        """Evaluasi nilai polinomial secara eksak menggunakan skema Horner."""
        acc = Fraction(0)
        for c in reversed(self._coeffs):
            acc = acc * x_val + c
        return acc

    def evaluate_float(self, x_val: float) -> float:
        acc = 0.0
        for c in reversed(self._coeffs):
            acc = acc * x_val + float(c)
        return acc

    def derivative(self) -> "Polynomial":
        if self.degree == 0:
            return Polynomial.zero()
        return Polynomial([self._coeffs[i] * i for i in range(1, len(self._coeffs))])

    def monic(self) -> "Polynomial":
        if self.is_zero:
            return self
        return self.div_const(self.leading_coeff)

    def divmod_poly(self, divisor: "Polynomial") -> tuple["Polynomial", "Polynomial"]:
        """Pembagian polinomial eksak atas Q[x]: mengembalikan (hasil_bagi, sisa)."""
        if divisor.is_zero:
            raise MathDomainError("Pembagian polinomial dengan polinomial nol tidak terdefinisi.")
        if self.is_zero or self.degree < divisor.degree:
            return Polynomial.zero(), self

        rem = list(self._coeffs)
        deg_div = divisor.degree
        lead_div = divisor.leading_coeff
        quot = [Fraction(0)] * (self.degree - deg_div + 1)

        for k in range(self.degree - deg_div, -1, -1):
            coeff = rem[k + deg_div] / lead_div
            quot[k] = coeff
            if coeff != 0:
                for j in range(deg_div + 1):
                    rem[k + j] -= coeff * divisor._coeffs[j]

        return Polynomial(quot), Polynomial(rem)

    def gcd(self, other: "Polynomial") -> "Polynomial":
        """FPB monik dari dua polinomial atas Q[x] via algoritma Euclid."""
        a = self
        b = other
        if a.is_zero and b.is_zero:
            return Polynomial.zero()
        while not b.is_zero:
            _, r = a.divmod_poly(b)
            a, b = b, r
        return a.monic()

    def nice_primitive(self) -> "Polynomial":
        """Menghilangkan penyebut pecahan dan FPB koefisien jika memungkinkan, mempertahankan tanda koefisien utama."""
        if self.is_zero:
            return self
        den_lcm = 1
        for c in self._coeffs:
            den_lcm = _lcm(den_lcm, c.denominator)
        ints = [int(c * den_lcm) for c in self._coeffs]
        g = 0
        for v in ints:
            g = math.gcd(g, abs(v))
        if g > 1:
            ints = [v // g for v in ints]
        return Polynomial([Fraction(v) for v in ints])


def find_real_roots(poly: Polynomial) -> RootAnalysis:
    """Mencari seluruh akar real eksak polinomial berderajat 0, 1, atau 2."""
    if poly.is_zero:
        raise MathDomainError("Polinomial bernilai nol identik di semua x.")
    if poly.degree == 0:
        return RootAnalysis(roots=(), has_real_roots=False)
    if poly.degree == 1:
        c, b = poly.coeffs[0], poly.coeffs[1]
        root = -c / b
        return RootAnalysis(roots=(root,), has_real_roots=True, is_repeated=False)
    if poly.degree == 2:
        c, b, a = poly.coeffs[0], poly.coeffs[1], poly.coeffs[2]
        disc = b * b - 4 * a * c
        # Ubah ke koefisien bulat A, B, C dengan A > 0
        den_lcm = _lcm(a.denominator, _lcm(b.denominator, c.denominator))
        A = int(a * den_lcm)
        B = int(b * den_lcm)
        C = int(c * den_lcm)
        g = math.gcd(abs(A), math.gcd(abs(B), abs(C)))
        if g > 1:
            A //= g
            B //= g
            C //= g
        if A < 0:
            A, B, C = -A, -B, -C

        D = B * B - 4 * A * C
        if D < 0:
            return RootAnalysis(roots=(), has_real_roots=False, discriminant=disc)
        if D == 0:
            r = Fraction(-B, 2 * A)
            return RootAnalysis(
                roots=(r,), has_real_roots=True, is_repeated=True, discriminant=disc
            )

        k, m = _factor_square(D)
        if m == 1:
            r1 = Fraction(-B - k, 2 * A)
            r2 = Fraction(-B + k, 2 * A)
            roots_sorted = tuple(sorted((r1, r2)))
            return RootAnalysis(
                roots=roots_sorted, has_real_roots=True, is_repeated=False, discriminant=disc
            )

        g2 = math.gcd(abs(B), math.gcd(k, 2 * A))
        p = -B // g2
        q_mag = k // g2
        d = (2 * A) // g2
        r1 = QuadraticRadicalRoot(p=p, q=-q_mag, m=m, d=d)
        r2 = QuadraticRadicalRoot(p=p, q=q_mag, m=m, d=d)
        return RootAnalysis(
            roots=(r1, r2), has_real_roots=True, is_repeated=False, discriminant=disc
        )

    raise MathDomainError("Pencarian akar eksak hanya mendukung polinomial berderajat <= 2.")
