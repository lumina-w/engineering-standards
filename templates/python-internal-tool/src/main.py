import argparse


def main(argv=None):
    parser = argparse.ArgumentParser(description="Internal tool starter")
    parser.add_argument("--version", action="version", version="0.1.0")
    parser.parse_args(argv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
