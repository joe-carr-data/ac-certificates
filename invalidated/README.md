# INVALIDATED ARTIFACTS — do not cite

`enum_shell.py` and its outputs `enum_idx{0,1}_cap25.json` claim to be an
independent bounded-shell class-BFS enumeration. **The enumeration is
INCOMPLETE and its numbers are meaningless**: its class-BFS applied moves to
class representatives only, and was caught by its own validation gate (the
proven-equivalent symmetric presentation was absent from the enumerated
component). See RESULTS.md "Round-7 corrections". They are retained here only
as part of the correction record. The raw elementary BFS (`enum_raw.py`, kept
in the root) is honest but was never exhausted (32M states at budget).
Independent elementary-closure enumeration remains OPEN (round-5 Q2 design:
relative-conjugator class-BFS with |c| <= (C-1-L)/2 and 4 validation gates).
