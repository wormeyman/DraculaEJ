"""Tests for tweaks/clipclean. Run: python3 -I tweaks/test_clipclean.py

The link and redirect cases need the ClearURLs rules (clipclean --update-rules).
"""

import importlib.machinery
import importlib.util
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of tweaks/

SCRIPT = Path(__file__).resolve().parent / "clipclean"
loader = importlib.machinery.SourceFileLoader("clipclean", str(SCRIPT))
spec = importlib.util.spec_from_loader("clipclean", loader)
assert spec is not None
cc = importlib.util.module_from_spec(spec)
loader.exec_module(cc)

CASES = [
    # whitespace
    ("  hello world \n\n", "hello world"),
    ("line one   \nline two\t", "line one\nline two"),
    # new lines
    ("a\r\nb\rc\u2028d", "a\nb\nc\nd"),
    # invisible characters
    ("in\u200bvis\ufeffible\u00ad", "invisible"),
    ("no\u00a0break\u202fthin", "no break thin"),
    ("family \U0001f468\u200d\U0001f469\u200d\U0001f467 stays",
     "family \U0001f468\u200d\U0001f469\u200d\U0001f467 stays"),
    # quotes
    ("“Hi,” she said. It’s ‘fine’.", "\"Hi,\" she said. It's 'fine'."),
    # lists
    ("• one\n  ◦ two\n▪\tthree\n* four\n– five", "- one\n  - two\n- three\n- four\n- five"),
    ("5 * 3 = 15", "5 * 3 = 15"),
    ("well – that dash stays", "well – that dash stays"),
    # mailto
    ("mailto:jane@example.com", "jane@example.com"),
    ("Write to mailto:jane@example.com.", "Write to jane@example.com."),
    ("mailto:jane@example.com?subject=Hi", "mailto:jane@example.com?subject=Hi"),
    # tracking parameters
    ("https://example.com/page?utm_source=x&utm_medium=y&id=7", "https://example.com/page?id=7"),
    ("https://example.com/?fbclid=abc", "https://example.com/"),
    ("https://example.com/page?id=7&gclid=abc#section", "https://example.com/page?id=7#section"),
    ("See https://example.com/a?utm_campaign=z.", "See https://example.com/a."),
    ("(https://example.com/a?utm_source=x)", "(https://example.com/a)"),
    ("https://en.wikipedia.org/wiki/Foo_(bar)?utm_source=x", "https://en.wikipedia.org/wiki/Foo_(bar)"),
    ("https://example.com/search?q=a%20b&utm_source=x", "https://example.com/search?q=a%20b"),
    # redirect unwrapping
    ("https://www.google.com/url?q=https%3A%2F%2Fexample.com%2Fp%3Futm_source%3Dx&sa=D", "https://example.com/p"),
    # referral marketing kept (affiliate tags)
    ("https://www.amazon.com/dp/B000123?tag=myblog-20", "https://www.amazon.com/dp/B000123?tag=myblog-20"),
    # plain text untouched
    ("nothing to do here", "nothing to do here"),
]

failed = 0
for given, want in CASES:
    got = cc.clean_text(given)
    if got != want:
        failed += 1
        print(f"FAIL\n  given: {given!r}\n  want:  {want!r}\n  got:   {got!r}")

# As Klipper runs it: text as one shell-quoted argument, output on stdout.
tricky = "it's $HOME `id` \"q\" https://x.com/a?utm_source=1"
out = subprocess.run([sys.executable, str(SCRIPT), tricky], capture_output=True, text=True, check=True).stdout
if out != "it's $HOME `id` \"q\" https://x.com/a":
    failed += 1
    print(f"FAIL subprocess: {out!r}")

# --from-clipboard, with a stand-in wl-paste so the real clipboard is untouched.
with tempfile.TemporaryDirectory() as tmp:
    fake = Path(tmp) / "wl-paste"
    fake.write_text("#!/bin/sh\nprintf '%s' '  \u201chi\u201d https://x.com/a?utm_source=1  '\n", encoding="utf-8")
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    env = dict(os.environ, PATH=f"{tmp}:{os.environ['PATH']}")
    out = subprocess.run([sys.executable, str(SCRIPT), "--from-clipboard"], capture_output=True,
                         text=True, check=True, env=env).stdout
if out != '"hi" https://x.com/a':
    failed += 1
    print(f"FAIL --from-clipboard: {out!r}")

print(f"{len(CASES) + 2 - failed} passed, {failed} failed; {len(cc.providers())} providers loaded")
sys.exit(1 if failed else 0)
