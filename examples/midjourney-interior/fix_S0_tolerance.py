#! python3
"""Correction after S0 FAIL: set absolute tolerance to 0.001 m on this EMPTY, UNTITLED demo document.
Only allowed because the document holds no work of the person's; on a real file this waits for a person."""
import os, sys
PROJECT = os.environ.get("WISE_DEMO_DIR") or os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJECT, "wisestack"))
import scriptcontext as sc
from wise import ledger
n = len(list(sc.doc.Objects))
if sc.doc.Path or n:
    print("Not changing tolerance: this document has a path or objects. Ask the person.")
else:
    old = sc.doc.ModelAbsoluteTolerance
    sc.doc.ModelAbsoluteTolerance = 0.001
    ledger.add(PROJECT, "correction", "Absolute tolerance %s -> 0.001 m on an empty untitled demo document" % old, stage="S0_preflight", basis="measured")
    print("Tolerance %s -> 0.001 m. Re-running preflight next." % old)
