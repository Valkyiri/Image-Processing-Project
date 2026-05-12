import argparse
from pathlib import Path

from improc import ops, registry


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("input", type=str)
    p.add_argument("filter", type=str)
    p.add_argument("output", type=str)
    p.add_argument("--p1", type=float, default=0.0)
    p.add_argument("--p2", type=float, default=0.0)
    p.add_argument("--input2", type=str, default=None)
    args = p.parse_args()

    img = ops.load_image(args.input, mode="RGB")
    img2 = ops.load_image(args.input2, mode="RGB") if args.input2 else None

    out = registry.apply_filter(args.filter, img, img2=img2, p1=args.p1, p2=args.p2)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ops.save_image(out, str(out_path))


if __name__ == "__main__":
    main()

