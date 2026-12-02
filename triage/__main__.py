"""Try one ticket:  python -m triage "my vpn won't connect" --router rules"""
import argparse
import json

from . import get_router


def main() -> None:
    p = argparse.ArgumentParser(description="Route a single IT ticket.")
    p.add_argument("text")
    p.add_argument("--router", default="rules", choices=["rules", "llm", "hybrid"])
    p.add_argument("--model", default=None)
    args = p.parse_args()
    pred = get_router(args.router, args.model).route(args.text)
    print(json.dumps(pred.to_dict(), indent=2))


if __name__ == "__main__":
    main()
