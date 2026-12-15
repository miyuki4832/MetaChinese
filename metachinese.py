"""Run the offline MetaChinese composition engine."""

import argparse
import json
import sys

from research_generator import ResearchGenerator


def main():
    parser = argparse.ArgumentParser(description="MetaChinese · 字根组合 / root composition")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("sequence", nargs="?", help="2–4 roots, e.g. 耳視 or 旦＋炙＋熯")
    mode.add_argument("--roots", action="store_true", help="list the 47 inputs")
    mode.add_argument("--examples", action="store_true", help="run the example batch")
    parser.add_argument("--reading", choices=["target", "sensory_channel"], default="target")
    parser.add_argument("--json", action="store_true", help="print full UTF-8 JSON")
    args = parser.parse_args()
    if not args.sequence and args.reading != "target":
        parser.error("--reading requires a sequence")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    engine = ResearchGenerator()
    if args.roots:
        rows = list(engine.input_roots.values())
    elif args.examples:
        rows = engine.batch()["items"]
    else:
        try:
            rows = [engine.compose(args.sequence, args.reading)]
        except ValueError as error:
            parser.error(str(error))

    if args.json:
        print(json.dumps(rows[0] if args.sequence else rows, ensure_ascii=False, indent=2))
        return
    for row in rows:
        if args.roots:
            print(row["character"], row["meta_class"], row["single_selected_sense"], sep="  ")
            continue
        print(row["display"], row["reading"], "·", row["status"])
        print(row["meaning"] or row["reason"])
        if args.sequence:
            for binding in row["bindings"]:
                print("  •", binding)
            if row["open_parameters"]:
                print("待定 / Open parameters —", "、".join(row["open_parameters"]))
            print(row["theory"]["summary"])


if __name__ == "__main__":
    main()
