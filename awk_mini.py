#!/usr/bin/env python3
"""Minimal AWK interpreter."""
import re,sys
def run(program,input_lines):
    rules=parse_program(program); output=[]
    for nr,line in enumerate(input_lines,1):
        fields=line.split(); record={"NR":nr,"NF":len(fields),"$0":line}
        for i,f in enumerate(fields,1): record[f"${i}"]=f
        for pattern,action in rules:
            if matches(pattern,record): output.extend(execute(action,record))
    return output
def parse_program(prog):
    rules=[]; parts=re.findall(r"(/[^/]*/|BEGIN|END|\$\w+\s*[><=!]+\s*\S+)?\s*\{([^}]*)\}",prog)
    for pat,act in parts: rules.append((pat.strip() if pat else "",act.strip()))
    return rules
def matches(pattern,rec):
    if not pattern: return True
    if pattern.startswith("/") and pattern.endswith("/"): return bool(re.search(pattern[1:-1],rec["$0"]))
    m=re.match(r"(\$\w+)\s*([><=!]+)\s*(\S+)",pattern)
    if m:
        val=rec.get(m.group(1),""); op=m.group(2); cmp=m.group(3)
        try: val=float(val); cmp=float(cmp)
        except: pass
        if op=="==": return val==cmp
        if op=="!=": return val!=cmp
        if op==">": return val>cmp
        if op=="<": return val<cmp
        if op==">=": return val>=cmp
        if op=="<=": return val<=cmp
    return False
def execute(action,rec):
    out=[]
    for stmt in action.split(";"):
        stmt=stmt.strip()
        if not stmt: continue
        if stmt.startswith("print"):
            args=stmt[5:].strip()
            if not args: out.append(rec["$0"])
            else:
                parts=[]
                for a in args.split(","):
                    a=a.strip()
                    if a.startswith('"') and a.endswith('"'): parts.append(a[1:-1])
                    elif a.startswith("$"): parts.append(rec.get(a,""))
                    elif a=="NR": parts.append(str(rec["NR"]))
                    elif a=="NF": parts.append(str(rec["NF"]))
                    else: parts.append(a)
                out.append(" ".join(parts))
    return out
if __name__=="__main__":
    lines=["alice 90","bob 85","carol 95","dave 70"]
    r=run('{print $1, $2}',lines)
    assert len(r)==4
    r=run('$2>88{print $1, "passed"}',lines)
    assert len(r)==2 and "alice" in r[0]
    r=run('/ob/{print}',lines)
    assert len(r)==1 and "bob" in r[0]
    print("All AWK mini tests passed")
    for o in run('{print NR, $0}',lines): print(o)
