"""Oversight-ready telemetry: attribute-group ablation over AdequacyBench.

Imports the AdequacyBench corpus generator and domain model unchanged from
../AdequacyBenchartifact so that both papers share one source of truth.
"""
import os, sys
_ADQ = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                    "AdequacyBenchartifact")
if _ADQ not in sys.path:
    sys.path.insert(0, _ADQ)
