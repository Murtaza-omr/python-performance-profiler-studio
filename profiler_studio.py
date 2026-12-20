#!/usr/bin/env python3
"""Python Performance Profiler Studio — CLI by Programmer Mortada / المبرمج مرتضى.

Real profiling with the standard library only (cProfile + pstats):
  python3 profiler_studio.py demo [--json out.json]
  python3 profiler_studio.py run script.py [--json out.json] [-- script args...]
  python3 profiler_studio.py analyze profile.txt [--top 15]
  python3 profiler_studio.py compare before.txt after.txt

The JSON output can be pasted/uploaded into the web studio (index.html).
Contact: Instagram @hd34 · +17633422732 · +447576061496
"""
import argparse, cProfile, io, json, pstats, re, runpy, sys

NUM = r"(\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)"
ROW = re.compile(r"^\s*(\d+)(?:/(\d+))?\s+" + NUM + r"\s+" + NUM + r"\s+" + NUM + r"\s+" + NUM + r"\s+(.+?)\s*$")
HEADER = re.compile(r"(\d+)\s+function calls(?:\s+\((\d+)\s+primitive calls\))?\s+in\s+([\d.]+)\s+seconds")


def parse_profile_text(text):
    """Parse `python -m cProfile` text output into real rows."""
    rows, header = [], {}
    m = HEADER.search(text)
    if m:
        header = {"total_calls": int(m.group(1)),
                  "primitive_calls": int(m.group(2)) if m.group(2) else int(m.group(1)),
                  "total_seconds": float(m.group(3))}
    for line in text.splitlines():
        m = ROW.match(line)
        if not m:
            continue
        ncalls, primitive = int(m.group(1)), int(m.group(2)) if m.group(2) else int(m.group(1))
        tottime, cumtime, where = float(m.group(3)), float(m.group(5)), m.group(7)
        file, line_no, func = where, None, where
        fm = re.match(r"^(.*):(\d+)\((.*)\)$", where)
        if fm:
            file, line_no, func = fm.group(1), int(fm.group(2)), fm.group(3)
        rows.append({"ncalls": ncalls, "primitive": primitive, "tottime": tottime,
                     "cumtime": cumtime, "file": file, "line": line_no, "function": func,
                     "percall_cum": cumtime / ncalls if ncalls else 0.0})
    return header, rows


def summarize(header, rows, top=10):
    total = header.get("total_seconds") or (max((r["cumtime"] for r in rows), default=0.0))
    ranked = sorted(rows, key=lambda r: r["cumtime"], reverse=True)
    self_ranked = sorted(rows, key=lambda r: r["tottime"], reverse=True)
    return {
        "total_seconds": total,
        "functions": len(rows),
        "total_calls": header.get("total_calls", sum(r["ncalls"] for r in rows)),
        "primitive_calls": header.get("primitive_calls", sum(r["primitive"] for r in rows)),
        "top_cumulative": [{**r, "share_pct": (100 * r["cumtime"] / total if total else 0)} for r in ranked[:top]],
        "top_self": [{**r, "share_pct": (100 * r["tottime"] / total if total else 0)} for r in self_ranked[:top]],
    }


def profile_callable(fn):
    """Profile fn; on crash still return the partial profile + the error."""
    pr = cProfile.Profile()
    pr.enable()
    error = None
    try:
        fn()
    except SystemExit as exc:
        if exc.code not in (0, None):
            error = exc
    except BaseException as exc:  # report partial profile, then fail honestly
        error = exc
    finally:
        pr.disable()
    stream = io.StringIO()
    pstats.Stats(pr, stream=stream).sort_stats("cumulative").print_stats()
    return stream.getvalue(), error


def demo_workload():
    import hashlib, math
    def fib(n):
        return n if n < 2 else fib(n - 1) + fib(n - 2)
    rows = [{"id": i, "score": i * 1.37} for i in range(3000)]
    hashes = [hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest() for r in rows]
    total = math.sqrt(sum(i * i for i in range(20000)))
    print(f"fib(22)={fib(22)} hashes={len(hashes)} rms={total:.2f}")


def emit(text, json_path, top, drop_wrapper=False):
    header, rows = parse_profile_text(text)
    if drop_wrapper:
        rows = [r for r in rows if not (
            (r["file"].endswith("profiler_studio.py") and r["function"] in ("target", "profile_callable"))
            or "runpy" in r["file"])]
    if not rows:
        print("No cProfile rows found. Run: python3 -m cProfile -s cumulative script.py", file=sys.stderr)
        return 2
    report = summarize(header, rows, top)
    print(f"Total: {report['total_seconds']:.3f}s · functions: {report['functions']} · "
          f"calls: {report['total_calls']} (primitive {report['primitive_calls']})")
    print(f"{'cumtime':>9} {'share%':>7} {'tottime':>9} {'ncalls':>9}  function")
    for r in report["top_cumulative"]:
        where = f"{r['file']}:{r['line']}({r['function']})" if r['line'] else r['file']
        print(f"{r['cumtime']:9.3f} {r['share_pct']:6.1f}% {r['tottime']:9.3f} {r['ncalls']:9d}  {where}")
    if json_path:
        payload = {"tool": "python-performance-profiler-studio", "header": header, "rows": rows, "report": report}
        with open(json_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
        print(f"JSON written: {json_path} (paste/upload it into the web studio)")
    return 0


def parse_run_args(rest):
    """run [--json out] [--top N] script.py [-- script args...]
    Tool options may also appear after the script, before a literal --."""
    json_path, top, script, script_args = None, 10, None, []
    i = 0
    while i < len(rest):
        a = rest[i]
        if a == "--":
            script_args.extend(rest[i + 1:])
            break
        if a == "--json" and i + 1 < len(rest):
            json_path = rest[i + 1]; i += 2; continue
        if a == "--top" and i + 1 < len(rest):
            top = int(rest[i + 1]); i += 2; continue
        if script is None:
            script = a; i += 1; continue
        script_args.append(a); i += 1
    return script, script_args, json_path, top


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "run":
        script, script_args, json_path, top = parse_run_args(argv[1:])
        if not script:
            print("usage: profiler_studio.py run [--json out.json] [--top N] script.py [-- args...]", file=sys.stderr)
            return 2
        def target():
            old = sys.argv
            sys.argv = [script] + script_args
            try:
                runpy.run_path(script, run_name="__main__")
            finally:
                sys.argv = old
        text, error = profile_callable(target)
        rc = emit(text, json_path, top, drop_wrapper=True)
        if error is not None:
            print(f"Script raised {type(error).__name__}: {error} (partial profile above)", file=sys.stderr)
            return 1
        return rc

    ap = argparse.ArgumentParser(description="Python Performance Profiler Studio — Programmer Mortada")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("demo", "analyze", "compare"):
        p = sub.add_parser(name)
        p.add_argument("--json", dest="json_path")
        p.add_argument("--top", type=int, default=10)
        if name == "analyze":
            p.add_argument("file")
        if name == "compare":
            p.add_argument("before"); p.add_argument("after")
    args = ap.parse_args(argv)

    try:
        if args.cmd == "demo":
            text, error = profile_callable(demo_workload)
            return emit(text, args.json_path, args.top)
        if args.cmd == "analyze":
            with open(args.file, encoding="utf-8", errors="replace") as fh:
                return emit(fh.read(), args.json_path, args.top)
        if args.cmd == "compare":
            def load(path):
                with open(path, encoding="utf-8", errors="replace") as fh:
                    header, rows = parse_profile_text(fh.read())
                agg = {}
                for r in rows:
                    key = f"{r['file']}:{r['line']}({r['function']})" if r['line'] else r['file']
                    if key in agg:
                        agg[key]["cumtime"] += r["cumtime"]
                    else:
                        agg[key] = dict(r)
                return header, agg
            hb, before = load(args.before)
            ha, after = load(args.after)
            if not before or not after:
                print("No cProfile rows found in one of the files.", file=sys.stderr)
                return 2
            deltas = []
            for key in set(before) | set(after):
                b = before.get(key, {}).get("cumtime", 0.0)
                a = after.get(key, {}).get("cumtime", 0.0)
                delta = a - b
                pct = (100 * delta / b) if b else None
                if key not in before:
                    flag = "NEW"
                elif key not in after:
                    flag = "GONE"
                elif delta > 0.001 and (pct is None or pct > 10 + 1e-9):
                    flag = "REGRESSION"
                elif delta < -0.001 and pct is not None and pct < -10 - 1e-9:
                    flag = "IMPROVED"
                else:
                    flag = "-"
                deltas.append({"function": key, "before": b, "after": a,
                               "delta": delta, "pct": pct, "flag": flag})
            deltas.sort(key=lambda d: abs(d["delta"]), reverse=True)
            regs = sum(1 for d in deltas if d["flag"] == "REGRESSION")
            imps = sum(1 for d in deltas if d["flag"] == "IMPROVED")
            if hb.get("total_seconds") and ha.get("total_seconds"):
                td = ha["total_seconds"] - hb["total_seconds"]
                print(f"Total: {hb['total_seconds']:.3f}s -> {ha['total_seconds']:.3f}s "
                      f"({td:+.3f}s, {100 * td / hb['total_seconds']:+.1f}%) · "
                      f"regressions: {regs} · improvements: {imps}")
            else:
                print(f"Regressions: {regs} · improvements: {imps} (no header total in one file)")
            for d in deltas[:args.top]:
                pct = f"{d['pct']:+.1f}%" if d["pct"] is not None else "n/a"
                print(f"{d['delta']:+9.3f}s ({pct})  {d['before']:.3f}s -> {d['after']:.3f}s  "
                      f"[{d['flag']}]  {d['function']}")
            if len(deltas) > args.top:
                print(f"(showing {args.top} of {len(deltas)} functions by |delta|)")
            if args.json_path:
                with open(args.json_path, "w", encoding="utf-8") as fh:
                    json.dump({"tool": "python-performance-profiler-studio",
                               "regressions": regs, "improvements": imps,
                               "deltas": deltas}, fh, ensure_ascii=False, indent=2)
                print(f"JSON written: {args.json_path}")
            return 0
    except FileNotFoundError as exc:
        print(f"File not found: {exc.filename}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
