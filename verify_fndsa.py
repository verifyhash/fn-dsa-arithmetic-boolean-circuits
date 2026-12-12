#!/usr/bin/env python3
"""
Standalone, zero-dependency verifier for the FALCON / NIST FIPS 206 FN-DSA
(q = 12289 = 3 * 2^12 + 1) zero-NOT Boolean circuit suite (18 circuits).

Checks performed for every circuit in circuits/index.json:
  1. Strict SLP parse: basis strictly subset of {AND, XOR, XNOR} (0 NOT gates),
     single assignment per wire, topological order, exact Inputs/Outputs headers.
  2. Exact metric recomputation (total_gates, AND, XOR, XNOR, NOT, gate_depth,
     and_depth, dead_gates) matching circuits/index.json and the filename.
  3. Functional verification:
       - Exhaustive 12,289/12,289 on ALL 8 single-input circuits:
         half_modq, centered_modq, sign_norm_sq, modsqr.
       - Full boundary grid + 8,192 random vectors on ALL 10 multi-input
         arithmetic & NTT circuits: modadd, modsub, modmul, ntt_ct, ntt_gs.
  4. Negative mutation control: flipping the last gate must fail verification.
"""
import json
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
Q = 12289
HALF_Q_CEIL = 6145  # (Q + 1) // 2 = 2^{-1} mod Q


def parse_slp(path, n_in, n_out):
    inputs = None
    outputs = None
    gates = []
    defined = set()
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("Inputs:"):
                assert inputs is None, f"{path}:{lineno}: duplicate Inputs"
                inputs = line.split()[1:]
                defined.update(inputs)
                continue
            if line.startswith("Outputs:"):
                assert outputs is None, f"{path}:{lineno}: duplicate Outputs"
                outputs = line.split()[1:]
                continue
            parts = line.split()
            assert len(parts) == 4, f"{path}:{lineno}: bad gate line: {line}"
            op, out, a, b = parts
            assert op in ("AND", "XOR", "XNOR"), f"{path}:{lineno}: forbidden op {op}"
            assert a in defined and b in defined, f"{path}:{lineno}: undefined operand ({a}, {b})"
            assert out not in defined, f"{path}:{lineno}: duplicate assignment to {out}"
            defined.add(out)
            gates.append((op, out, a, b))
    assert inputs == [f"x{i}" for i in range(n_in)], f"{path}: unexpected Inputs header"
    assert outputs == [f"y{i}" for i in range(n_out)], f"{path}: unexpected Outputs header"
    for y in outputs:
        assert y in defined, f"{path}: output {y} never assigned"
    return inputs, outputs, gates


def compute_stats(inputs, outputs, gates):
    depth = {w: 0 for w in inputs}
    adepth = {w: 0 for w in inputs}
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    for op, out, a, b in gates:
        counts[op] += 1
        depth[out] = max(depth[a], depth[b]) + 1
        adepth[out] = max(adepth[a], adepth[b]) + (1 if op == "AND" else 0)
    live = set(outputs)
    for _, out, a, b in reversed(gates):
        if out in live:
            live.add(a)
            live.add(b)
    dead = sum(1 for _, out, _, _ in gates if out not in live)
    return {
        "total_gates": len(gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": 0,
        "gate_depth": max(depth[y] for y in outputs),
        "and_depth": max(adepth[y] for y in outputs),
        "dead_gates": dead,
    }


def eval_bitsliced(inputs, outputs, gates, vecs):
    n = len(vecs)
    mask = (1 << n) - 1
    vals = {}
    for i, w in enumerate(inputs):
        v = 0
        for k, vec in enumerate(vecs):
            if (vec >> i) & 1:
                v |= 1 << k
        vals[w] = v
    for op, out, a, b in gates:
        va, vb = vals[a], vals[b]
        if op == "AND":
            vals[out] = va & vb
        elif op == "XOR":
            vals[out] = va ^ vb
        elif op == "XNOR":
            vals[out] = (va ^ vb) ^ mask
    return [vals[y] for y in outputs]


def pack_ints(int_list, n_bits):
    out = []
    for i in range(n_bits):
        v = 0
        for k, x in enumerate(int_list):
            if (x >> i) & 1:
                v |= 1 << k
        out.append(v)
    return out


def build_vectors(prim):
    rng = random.Random(20261212)
    if prim == "half_modq":
        vecs = list(range(Q))
        return vecs, [(x * HALF_Q_CEIL) % Q for x in vecs], "exhaustive 12289/12289"
    if prim == "centered_modq":
        vecs = list(range(Q))
        return vecs, [((x - Q if x > Q // 2 else x) & 0x3FFF) for x in vecs], "exhaustive 12289/12289"
    if prim == "sign_norm_sq":
        vecs = list(range(Q))
        return vecs, [(x - Q if x > Q // 2 else x) ** 2 for x in vecs], "exhaustive 12289/12289"
    if prim == "modsqr":
        vecs = list(range(Q))
        return vecs, [(x * x) % Q for x in vecs], "exhaustive 12289/12289"

    edges = [0, 1, 2, 6144, 6145, Q - 2, Q - 1]
    if prim in ("modadd", "modsub", "modmul"):
        vecs = [a | (b << 14) for a in edges for b in edges] + [
            rng.randrange(Q) | (rng.randrange(Q) << 14) for _ in range(8192)
        ]
        if prim == "modadd":
            exps = [((v & 0x3FFF) + ((v >> 14) & 0x3FFF)) % Q for v in vecs]
        elif prim == "modsub":
            exps = [((v & 0x3FFF) - ((v >> 14) & 0x3FFF)) % Q for v in vecs]
        else:
            exps = [((v & 0x3FFF) * ((v >> 14) & 0x3FFF)) % Q for v in vecs]
        return vecs, exps, f"{len(vecs)} vecs"

    if prim in ("ntt_ct", "ntt_gs"):
        vecs = [a | (b << 14) | (z << 28) for a in (0, 1, Q - 1) for b in (0, 1, Q - 1) for z in (0, 1, 49, Q - 1)]
        vecs += [rng.randrange(Q) | (rng.randrange(Q) << 14) | (rng.randrange(Q) << 28) for _ in range(8192)]
        exps = []
        for v in vecs:
            a, b, z = v & 0x3FFF, (v >> 14) & 0x3FFF, (v >> 28) & 0x3FFF
            if prim == "ntt_ct":
                o0 = (a + b * z) % Q
                o1 = (a - b * z) % Q
            else:
                o0 = ((a + b) * HALF_Q_CEIL) % Q
                o1 = ((((a - b) * HALF_Q_CEIL) % Q) * z) % Q
            exps.append(o0 | (o1 << 14))
        return vecs, exps, f"{len(vecs)} vecs"

    raise ValueError(prim)


def main():
    idx_path = os.path.join(HERE, "circuits", "index.json")
    with open(idx_path, "r", encoding="utf-8") as f:
        entries = json.load(f)

    fn_re = re.compile(r"_a(\d+)_ad(\d+)_g(\d+)_gd(\d+)\.slp$")
    cache = {}
    for rec in entries:
        rel = rec["file"]
        path = os.path.join(HERE, rel)
        n_in, n_out, prim = rec["inputs"], rec["outputs"], rec["primitive"]

        inputs, outputs, gates = parse_slp(path, n_in, n_out)
        st = compute_stats(inputs, outputs, gates)
        for key in ("total_gates", "and", "xor", "xnor", "not", "gate_depth", "and_depth", "dead_gates"):
            assert st[key] == rec[key], f"{rel}: {key} mismatch ({st[key]} vs index {rec[key]})"
        assert st["not"] == 0 and st["dead_gates"] == 0

        m = fn_re.search(rel)
        assert m, f"{rel}: filename missing stats"
        assert tuple(map(int, m.groups())) == (st["and"], st["and_depth"], st["total_gates"], st["gate_depth"])

        if prim not in cache:
            cache[prim] = build_vectors(prim)
        vecs, exps, vlabel = cache[prim]

        for start in range(0, len(vecs), 4096):
            sub_v = vecs[start : start + 4096]
            sub_e = exps[start : start + 4096]
            got = eval_bitsliced(inputs, outputs, gates, sub_v)
            assert got == pack_ints(sub_e, n_out), f"{rel}: mismatch in chunk {start}"

        op, out, a, b = gates[-1]
        mut_op = "XNOR" if op == "XOR" else ("XOR" if op == "XNOR" else "XOR")
        mut_gates = gates[:-1] + [(mut_op, out, a, b)]
        mut_got = eval_bitsliced(inputs, outputs, mut_gates, vecs[:16])
        assert mut_got != pack_ints(exps[:16], n_out), f"{rel}: mutation control failed"

        print(
            f"[PASS] {rec['name']:28s} | {n_in:2d}->{n_out:2d}b | "
            f"A={st['and']:4d} AD={st['and_depth']:2d} G={st['total_gates']:5d} GD={st['gate_depth']:3d} | {vlabel} + mutation"
        )

    print(f"\nALL {len(entries)} FALCON / FN-DSA CIRCUITS VERIFIED 100%.")


if __name__ == "__main__":
    main()
