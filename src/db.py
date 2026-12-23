""".sql file ko statements mein todne ka helper."""
from .config import ROOT


def statements(filename: str):
    text = (ROOT / "sql" / filename).read_text(encoding="utf-8")
    code = "\n".join(l for l in text.splitlines() if not l.strip().startswith("--"))
    return [s.strip() for s in code.split(";") if s.strip()]
