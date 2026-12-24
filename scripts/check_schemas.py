#!/usr/bin/env python3
"""Check every published data file against its JSON Schema in schemas/ (#28).

Fails (exit 1) when a file no longer matches: a documented, always-present field disappeared
or a field changed type. New fields are allowed. JSONL files are checked line by line
(the first 20,000 lines plus the last line). Run after scripts/build.py.
"""
import glob, json, os, sys
import jsonschema

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    bad = 0
    for sf in sorted(glob.glob(os.path.join(ROOT, "schemas", "*.schema.json"))):
        sch = json.load(open(sf)); name = os.path.basename(sf)[:-12]
        files = sorted(glob.glob(os.path.join(ROOT, sch["x-file"])))
        if not files:
            print(f"skip {name}: {sch['x-file']} not built"); continue
        if sch["x-format"] == "jsonl":
            v = jsonschema.Draft202012Validator(sch["items"])
            targets = files[-1:]
            n = errs = 0
            for f in targets:
                lines = open(f).read().splitlines()
                sample = lines[:20000] + lines[-1:]
                for i, l in enumerate(sample):
                    if not l.strip(): continue
                    n += 1
                    for e in v.iter_errors(json.loads(l)):
                        errs += 1
                        if errs <= 5: print(f"FAIL {name} {os.path.basename(f)} line {i + 1}: {'/'.join(map(str, e.path))} {e.message[:160]}")
            print(f"{'ok  ' if not errs else 'FAIL'} {name}: {n} lines, {errs} errors")
            bad += bool(errs)
        else:
            d = json.load(open(files[-1]))
            errs = list(jsonschema.Draft202012Validator(sch).iter_errors(d))
            for e in errs[:5]: print(f"FAIL {name}: {'/'.join(map(str, e.path))} {e.message[:160]}")
            print(f"{'ok  ' if not errs else 'FAIL'} {name}")
            bad += bool(errs)
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
