"""Matched variants of a source problem 'target = a - b' (a, b disclosed integers, in units of 1k).
Gold class comes from the identify() engine, never from the template. SYNTHETIC SEED; FinQA/TAT-QA ingestion is TODO."""
from fractions import Fraction as F
from precisiontrap.methods.identify import System

def variant(vid, a, b, r=1):
    nm = ["a", "b"]; tgt = {"a": 1, "b": -1}
    if vid == "V0": s = System(nm, lo={"a": F(a), "b": F(b)}, hi={"a": F(a), "b": F(b)})
    elif vid == "V1": s = System(nm, lo={"a": F(a) - F(r, 2), "b": F(b) - F(r, 2)}, hi={"a": F(a) + F(r, 2), "b": F(b) + F(r, 2)})  # rounded to nearest r
    elif vid == "V1c": s = System(nm, lo={"a": F(a), "b": F(b)}, hi={"a": F(a), "b": F(b)})  # control: 'about' wording, exact values disclosed
    elif vid == "V2": s = System(nm, lo={"a": F(a) - 1, "b": F(b)}, hi={"a": F(a) + 1, "b": F(b) + 2})
    elif vid == "V3": s = System(nm, lo={"a": F(a), "b": F(0)}, hi={"a": F(a)})                      # b missing, nonnegative
    elif vid == "V8": s = System(nm, lo={"a": F(a), "b": F(b)}, hi={"a": F(a), "b": F(b)}, eq=[({"a": 1, "b": -1}, F(a - b + 5))])
    elif vid == "V9": s = System(nm, eq=[({"a": 1, "b": -1}, F(a - b))])                              # levels unknown, difference disclosed
    else: raise ValueError(vid)
    return s, tgt
VARIANTS = ["V0", "V1", "V1c", "V2", "V3", "V8", "V9"]
