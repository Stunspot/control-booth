"""Strict JSON shared by local evidence and service boundaries; no I/O at import."""
import json
import math

def loads(text):
    def pairs(items):
        out={}
        for key,value in items:
            if key in out: raise ValueError('duplicate JSON key: '+key)
            out[key]=value
        return out
    def number(raw):
        value=float(raw)
        if not math.isfinite(value): raise ValueError('nonfinite JSON number')
        return value
    def constant(raw): raise ValueError('nonfinite JSON constant: '+raw)
    return json.loads(text,object_pairs_hook=pairs,parse_float=number,parse_constant=constant)
