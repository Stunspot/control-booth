"""Preserve token declarations; resolve aliases as a separate derived view."""
from __future__ import annotations
import argparse
import sys
import copy
import hashlib
import json
import math
import re
from pathlib import Path

REF = re.compile(r"\{([^{}]+)\}")
class TokenError(ValueError): pass

def load(path):
    raw = Path(path).read_bytes()
    if len(raw) > 10_000_000: raise TokenError("token document exceeds 10 MB")
    def pairs(items):
        out={}
        for key,value in items:
            if key in out: raise TokenError("duplicate object member")
            out[key]=value
        return out
    def invalid(value): raise TokenError("non-finite JSON value")
    document=json.loads(raw.decode("utf-8-sig"),object_pairs_hook=pairs,parse_constant=invalid)
    json.dumps(document,allow_nan=False)
    if not isinstance(document,dict): raise TokenError("token document must be an object")
    return document,hashlib.sha256(raw).hexdigest()

def flatten(group, prefix=(), inherited_type=None, depth=0):
    if depth > 64: raise TokenError("token nesting exceeds 64 levels")
    if not isinstance(group,dict): raise TokenError("token group must be an object")
    result={}
    for key,node in group.items():
        if key.startswith("$"): continue
        if not key or "." in key or "{" in key or "}" in key: raise TokenError("ambiguous token path segment")
        if not isinstance(node,dict): raise TokenError("token/group members must be objects")
        path=prefix+(key,)
        kind=node.get("$type",group.get("$type",inherited_type))
        if "$value" in node:
            if any(not field.startswith("$") for field in node): raise TokenError("token declaration also contains child members")
            result[".".join(path)]={"declared_value":copy.deepcopy(node["$value"]),"declared_type":kind}
        else:
            result.update(flatten(node,path,kind,depth+1))
    return result

def references(value):
    if isinstance(value,str): return set(REF.findall(value))
    if isinstance(value,list): return set().union(*(references(v) for v in value)) if value else set()
    if isinstance(value,dict): return set().union(*(references(v) for v in value.values())) if value else set()
    return set()

def inspect(document, source_sha256=None, selected_sets=None, theme=None):
    declarations={}
    active=[]
    if document.get("format") == "cd-token-handoff/v1":
        sets=document.get("sets")
        if not isinstance(sets,dict): raise TokenError("handoff sets must be an object")
        if selected_sets:
            active=list(selected_sets)
        elif theme:
            themes=document.get("themes",{})
            if not isinstance(themes,dict) or theme not in themes: raise TokenError("unknown theme")
            active=themes[theme]
        else:
            active=document.get("active_set_order",list(sets))
        if not isinstance(active,list) or not all(isinstance(v,str) for v in active) or len(set(active)) != len(active): raise TokenError("active set order must be a unique list of names")
        for name in active:
            if name not in sets: raise TokenError("unknown selected token set")
            for key,token in flatten(sets[name]).items():
                declarations[key]={**token,"source_set":name}
    else:
        if selected_sets or theme: raise TokenError("sets/themes require a cd-token-handoff/v1 envelope")
        declarations=flatten(document)
    if not declarations: raise TokenError("no token declarations in selected input")
    resolved={}
    problems=[]
    def resolve_value(value, stack):
        if isinstance(value,str):
            full=REF.fullmatch(value)
            if full: return resolve(full.group(1),stack)
            if REF.search(value):
                for dependency in references(value): resolve(dependency,stack)
                raise TokenError("embedded expression requires target compiler")
            return value
        if isinstance(value,list): return [resolve_value(v,stack) for v in value]
        if isinstance(value,dict): return {k:resolve_value(v,stack) for k,v in value.items()}
        if isinstance(value,float) and not math.isfinite(value): raise TokenError("non-finite token value")
        return value
    def resolve(name,stack=()):
        if name in resolved: return copy.deepcopy(resolved[name])
        if name not in declarations: raise TokenError("missing reference: "+name)
        if name in stack: raise TokenError("cyclic reference: "+" -> ".join(stack+(name,)))
        if len(stack) > 128: raise TokenError("alias chain exceeds 128 links")
        result=resolve_value(declarations[name]["declared_value"],stack+(name,))
        resolved[name]=result
        return copy.deepcopy(result)
    tokens={}
    for name,token in declarations.items():
        item={**copy.deepcopy(token),"reference_ids":sorted(references(token["declared_value"]))}
        try:
            item["resolved_value"]=resolve(name)
            item["resolution_status"]="resolved"
        except TokenError as exc:
            item["resolved_value"]=None
            item["resolution_status"]="unresolved"
            item["reason"]=str(exc)
            problems.append({"token_id":name,"reason":str(exc)})
        tokens[name]=item
    return {"format":"cd-token-graph-result/v1","source_sha256":source_sha256,"source_revision":document.get("source_revision"),"theme":theme,"active_set_order":active,"document":copy.deepcopy(document),"tokens":tokens,"graph_status":"not_ready" if problems else "resolved","implementation_status":"unverified","problems":problems,"boundary":"Alias-graph resolution only; target type validity, CSS compilation, rendering and accessibility require separate checks."}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("--set",dest="sets",action="append")
    parser.add_argument("--theme")
    parser.add_argument("--output",type=Path)
    parser.add_argument("--roundtrip",type=Path,help="Write the original declarations, without replacing aliases")
    args=parser.parse_args(argv)
    try:
        for target in (args.output,args.roundtrip):
            if target and (target.resolve()==args.input.resolve() or target.exists()): raise TokenError("output must be a new file distinct from input")
        if args.output and args.roundtrip and args.output.resolve()==args.roundtrip.resolve(): raise TokenError("output and roundtrip paths must differ")
        document,digest=load(args.input)
        result=inspect(document,digest,args.sets,args.theme)
        if args.roundtrip: args.roundtrip.write_text(json.dumps(document,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
        text=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n"
        if args.output: args.output.write_text(text,encoding="utf-8")
        print(json.dumps(result,ensure_ascii=True,indent=2,allow_nan=False))
        return 0 if result["graph_status"]=="resolved" else 2
    except (OSError,ValueError,RecursionError) as exc:
        print(json.dumps({"status":"invalid_input","error":str(exc)}))
        return 2
if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
