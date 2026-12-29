# How verify proves nothing was lost

1. Take every non-blank line of the original copy, with how often each appears. This is a multiset.
2. Do the same across the new loader and all parts.
3. Remove the declared connecting lines (pointers and part titles) from the new multiset.
4. The two multisets must be equal.

Anything left only in the original is **missing**. Anything left only in the new files is **extra or duplicated**.
A connecting line that was declared but is not in the new files is **declared but not found**. Any of these fails.

## Why a multiset and not a diff

Moving sections changes line order on purpose, so a diff would show noise. Counting lines catches what matters:
a line that vanished, a line copied twice and a line someone reworded while moving it (it shows as one missing
and one extra).

## Why blank lines are ignored

Blank lines shift when sections move. They carry no meaning.

## Point in time

The proof compares against the original copy saved at split time. Once someone edits the live files, the proof
for that old split will show extras. That is normal growth. Run a new split for a new proof.
