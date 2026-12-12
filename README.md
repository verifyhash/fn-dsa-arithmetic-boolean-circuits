# FALCON / NIST FIPS 206 FN-DSA (q = 12289) Zero-NOT Boolean Circuits

Eighteen verified, zero-NOT, zero-dead-gate straight-line Boolean circuits over `{AND, XOR, XNOR}` implementing the core modular arithmetic, NTT/iNTT butterfly, centering, and squared-norm verification primitives of **FALCON / NIST FIPS 206 (FN-DSA)** ($q = 12289 = 3 \cdot 2^{12} + 1$), targeting threshold/MPC signing, masked verification, and FHE post-quantum protocols.

## Summary of Verified Circuits

All 18 circuits operate strictly over `{AND, XOR, XNOR}` with `0` NOT gates and `0` dead gates. Every single-input circuit (`HalfModQ`, `CenteredModQ`, `SignNormSq`, `ModSqr`) is verified **exhaustively across all `12,289` elements of $\mathbb{Z}_{12289}$**; every multi-input arithmetic and NTT circuit is verified on the boundary grid plus 8,192 random inputs:

- **`HalfModQ` (`(x / 2) mod 12289`, `14 -> 14` bits, exhaustive `12,289/12,289`):** **`13` AND** (`min_and`) / **`AD = 5`, `GD = 7`, `44` gates** (`min_ad`, `26` AND).
- **`CenteredModQ` (`x mod± 12289` in `[-6144, +6144]`, `14 -> 14` bits, exhaustive `12,289/12,289`):** **`28` AND** (`min_and`) / **`AD = 5`, `GD = 14`** (`min_ad`, `46` AND).
- **`SignNormSq` (`(x mod± 12289)^2`, `14 -> 26` bits unsigned squared norm, exhaustive `12,289/12,289`):** **`212` AND** (`min_and`, `611` gates) / **`AD = 15`, `GD = 35`** (`min_ad`, `291` AND).
- **`ModSqr` (`x^2 mod 12289`, `14 -> 14` bits dedicated squarer, exhaustive `12,289/12,289`):** **`362` AND** (`min_and`, `186` fewer ANDs / `33.9%` smaller than `fndsa_modmul_min_and`) / **`AD = 22`, `GD = 54`** (`min_ad`, `701` AND — a `3.27x` AND-depth reduction within this release).
- **`ModAdd` / `ModSub` (`28 -> 14` bits):** **`41` / `39` AND** (`min_and`) and **`AD = 6`** (`min_ad`, `GD = 14` / `15`).
- **`ModMul` (`28 -> 14` bits):** **`548` AND** (`min_and`, 7+7 Karatsuba + signed-NAF reduction, `AD = 73`) vs **`AD = 26`, `GD = 61`** (`min_ad`, `1,035` AND — a `2.81x` AND-depth reduction within this release).
- **`NTT CT` (Cooley–Tukey forward butterfly `(a + z·b, a - z·b) mod 12289`, `42 -> 28` bits):** **`627` AND** (`min_and`) / **`AD = 32`, `GD = 76`** (`min_ad`).
- **`NTT GS` (Gentleman–Sande scaled inverse butterfly `((a + b)/2, ((a - b)/2)·z) mod 12289`, `42 -> 28` bits):** **`653` AND** (`min_and`) / **`AD = 37`, `GD = 82`** (`min_ad`).

## Complete Circuit Table

All metrics below are computed directly from `circuits/index.json`:

| Circuit | I/O Bits | Profile | `#AND` | `AD` | Total Gates | `#XOR` | `#XNOR` | `#NOT` | `GD` | Verification |
| --- | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `fndsa_half_modq_min_and` | `14 -> 14` | `min_and` | **`13`** | **`13`** | `52` | `39` | `0` | `0` | `37` | exhaustive 12289/12289 |
| `fndsa_half_modq_min_ad` | `14 -> 14` | `min_ad` | **`26`** | **`5`** | `44` | `18` | `0` | `0` | `7` | exhaustive 12289/12289 |
| `fndsa_centered_modq_min_and` | `14 -> 14` | `min_and` | **`28`** | **`14`** | `98` | `36` | `34` | `0` | `42` | exhaustive 12289/12289 |
| `fndsa_centered_modq_min_ad` | `14 -> 14` | `min_ad` | **`46`** | **`5`** | `136` | `62` | `28` | `0` | `14` | exhaustive 12289/12289 |
| `fndsa_sign_norm_sq_min_and` | `14 -> 26` | `min_and` | **`212`** | **`37`** | `611` | `373` | `26` | `0` | `111` | exhaustive 12289/12289 |
| `fndsa_sign_norm_sq_min_ad` | `14 -> 26` | `min_ad` | **`291`** | **`15`** | `710` | `345` | `74` | `0` | `35` | exhaustive 12289/12289 |
| `fndsa_modsqr_min_and` | `14 -> 14` | `min_and` | **`362`** | **`72`** | `1,217` | `728` | `127` | `0` | `215` | exhaustive 12289/12289 |
| `fndsa_modsqr_min_ad` | `14 -> 14` | `min_ad` | **`701`** | **`22`** | `2,333` | `1,380` | `252` | `0` | `54` | exhaustive 12289/12289 |
| `fndsa_modadd_min_and` | `28 -> 14` | `min_and` | **`41`** | **`16`** | `162` | `86` | `35` | `0` | `47` | 8241 vecs |
| `fndsa_modadd_min_ad` | `28 -> 14` | `min_ad` | **`110`** | **`6`** | `271` | `129` | `32` | `0` | `14` | 8241 vecs |
| `fndsa_modsub_min_and` | `28 -> 14` | `min_and` | **`39`** | **`15`** | `159` | `104` | `16` | `0` | `44` | 8241 vecs |
| `fndsa_modsub_min_ad` | `28 -> 14` | `min_ad` | **`102`** | **`6`** | `269` | `127` | `40` | `0` | `15` | 8241 vecs |
| `fndsa_modmul_min_and` | `28 -> 14` | `min_and` | **`548`** | **`73`** | `1,824` | `1,129` | `147` | `0` | `221` | 8241 vecs |
| `fndsa_modmul_min_ad` | `28 -> 14` | `min_ad` | **`1,035`** | **`26`** | `3,514` | `2,132` | `347` | `0` | `61` | 8241 vecs |
| `fndsa_ntt_ct_min_and` | `42 -> 28` | `min_and` | **`627`** | **`88`** | `2,156` | `1,309` | `220` | `0` | `267` | 8228 vecs |
| `fndsa_ntt_ct_min_ad` | `42 -> 28` | `min_ad` | **`1,261`** | **`32`** | `4,044` | `2,376` | `407` | `0` | `76` | 8228 vecs |
| `fndsa_ntt_gs_min_and` | `42 -> 28` | `min_and` | **`653`** | **`89`** | `2,238` | `1,376` | `209` | `0` | `276` | 8228 vecs |
| `fndsa_ntt_gs_min_ad` | `42 -> 28` | `min_ad` | **`1,286`** | **`37`** | `4,106` | `2,417` | `403` | `0` | `82` | 8228 vecs |

> **Bit-ordering convention:** Every unsigned integer field is encoded LSB-first (bit `0` is LSB). `fndsa_centered_modq` outputs a 14-bit signed two's complement integer in `[-6144, +6144]`. Multi-operand inputs and outputs are concatenated in order:
> - `fndsa_modadd`, `fndsa_modsub`, `fndsa_modmul`: `a[0..13] || b[0..13]` -> `c[0..13]`
> - `fndsa_ntt_ct`: `a[0..13] || b[0..13] || z[0..13]` -> `(a + z·b)[0..13] || (a - z·b)[0..13]`
> - `fndsa_ntt_gs`: `a[0..13] || b[0..13] || z[0..13]` -> `((a + b)/2)[0..13] || (((a - b)/2)·z)[0..13]`

## Algebraic Constructions

> **Scope and attribution note:** The circuits below instantiate well-known arithmetic techniques—dedicated binary squaring ($x_i^2 = x_i$, $2 x_i x_j$), Karatsuba multiplication (1962), Wallace carry-save trees (1964), Sklansky parallel-prefix adders (1960), canonical signed-digit / NAF constant folding (Reitwiesner 1960), Cooley–Tukey (1965) and Gentleman–Sande (1966) NTT butterflies—as concrete, self-contained zero-NOT straight-line Boolean netlists over `{AND, XOR, XNOR}`. Prior masked FALCON arithmetic work includes Berthet et al. (2024). Our contribution is the concrete verified 18-circuit netlist suite and `(AND, AD, Gates, GD)` trade-off frontier.

1. **Exact Halving Modulo `12289` (`HalfModQ`):** Since $2^{-1} \equiv 6145 = 2^{12} + 2^{11} + 1 \pmod{12289}$ (weight 3), `(x / 2) mod 12289 = (x >> 1) + x_0 · (2^12 + 2^11 + 1)` never exceeds `12,288` and requires zero conditional subtraction (`13` AND `min_and` / `AD = 5, GD = 7` `min_ad`).
2. **Dedicated Squarers (`SignNormSq` and `ModSqr`):** Exploiting $x_i \land x_i = x_i$ and $x_i x_j + x_j x_i = 2 x_i x_j$ cuts partial-product AND gates from `196` ($14 	imes 14$) to `91` for `ModSqr` (`362` AND total, `AD = 22` `min_ad`) and to `78` ($\binom{13}{2}$) for the 13-bit absolute centered residue in `SignNormSq` (`212` AND total, `AD = 15` `min_ad`).
3. **Signed-NAF Constant-Folded Reduction Modulo `12289` (Zero Barrett/Montgomery Multiplications):** Using minimal signed NAF residues of $2^k mod 12289$ ($2^{14} \equiv 4095 = 2^{12} - 1$, $2^{15} \equiv 2^{13} - 2$, $2^{16} \equiv 2^{12} - 4 - 1$, etc.) reduces total residue bit weight from `129` (unsigned) to `66`. `min_and` pairs 7+7 Karatsuba (`162` partial-product ANDs vs `196`) with ripple NAF folding (`548` AND); `min_ad` folds all upper partial products (`i + j >= 14`) directly into one Wallace tree at `AD = 1`, followed by one carry-save fold, one Sklansky adder, and parallel multi-multiple subtraction (`AD = 26`, `GD = 61`).

## Verification

Run the standalone, zero-dependency verifier:

```bash
python3 verify_fndsa.py
sha256sum -c SHA256SUMS
```

## References

- P.-A. Fouque, J. Hoffstein, P. Kirchner, V. Lyubashevsky, T. Pornin, T. Prest, T. Ricosset, G. Seiler, W. Whyte, Z. Zhang, *FALCON: Fast-Fourier Lattice-based Compact Signatures over NTRU*, NIST PQC Standardization Submission (2020; being standardized as NIST FIPS 206 / FN-DSA).
- P.-A. Berthet, J. Paillet, C. Tavernier, L. Bossuet, B. Colombier, *Masked Computation of the Floor Function and Its Application to the FALCON Signature* (2024).
- J. W. Cooley, J. W. Tukey, *An Algorithm for the Machine Calculation of Complex Fourier Series*, Math. Comp. 19 (1965); W. M. Gentleman, G. Sande, *Fast Fourier Transforms—for Fun and Profit*, AFIPS FJCC 1966.
- A. Karatsuba, Y. Ofman (1962); C. S. Wallace (1964); J. Sklansky (1960); G. W. Reitwiesner (1960).

## License

MIT License — see [LICENSE](LICENSE).
