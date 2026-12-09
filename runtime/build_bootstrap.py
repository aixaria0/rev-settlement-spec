"""Generate the isolated lexical-bootstrap variant from the reviewed Nat prototype."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "prototype/issuer.rho"
OUTPUT = ROOT / "bootstrap/issuer.rho"

def build():
    source = SOURCE.read_text()
    changes = [
        ("// The kit export is a test fixture, NOT an authenticated deployment endpoint.",
         "// Isolated lexical bootstrap. No injected environment or native reserve authority."),
        ('  @"prototype-kit"!((bundle+{*issuer}, bundle+{*mint})) |',
         '''  // Initialization uses only lexical names, with no public mint export.
  new opened, funded in {
    issuer!("open", *opened) |
    for (@(true, p) <- opened) {
      mint!(p, 10, *funded) |
      for (@(true, 10) <- funded) {
        @"bootstrap-public"!(bundle+{*issuer}) |
        @"bootstrap-ready"!(true)
      }
    }
  } |
  contract issuer(@"mint", @p, @a, ret) = {
    ret!((false, "mint not exposed"))
  } |'''),
        ("  contract mint(@p, @a, ret) = {", "  for (@p, @a, ret <- mint) {"),
    ]
    for before, after in changes:
        if source.count(before) != 1:
            raise ValueError(f"expected one source anchor: {before!r}")
        source = source.replace(before, after)
    return source

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    result = build()
    if args.check:
        if OUTPUT.read_text() != result:
            raise SystemExit("bootstrap artifact differs from generated source")
    else:
        OUTPUT.write_text(result)
