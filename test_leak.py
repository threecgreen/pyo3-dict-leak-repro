"""
Demonstrates a memory leak in PyO3's #[pyclass(dict)] dealloc.

When setattr populates __dict__ on a #[pyclass(dict)] object, the dict
object (64 bytes) is never freed on dealloc. PyClassDictSlot::clear_dict()
calls PyDict_Clear (empties contents) but never Py_DECREFs the dict itself.

Build:  pip install maturin && maturin develop
Run:    python test_leak.py
"""

import gc
import tracemalloc
from pyo3_dict_leak import Leaky

N = 200_000

# Test 1: no setattr so no __dict__
# Warm-up
for _ in range(1_000):
    obj = Leaky(42)
    del obj
gc.collect()

tracemalloc.start()
baseline = tracemalloc.get_traced_memory()[0]
for _ in range(N):
    obj = Leaky(42)
    del obj
gc.collect()
current = tracemalloc.get_traced_memory()[0]
tracemalloc.stop()
growth_no_dict = current - baseline
print(f"Without setattr:  {growth_no_dict:>12,} bytes  ({growth_no_dict / N:.1f} B/obj)")

# Test 2: setattr populates __dict__
# Warm-up
for _ in range(1_000):
    obj = Leaky(42)
    obj.extra = 1
    del obj
gc.collect()

tracemalloc.start()
baseline = tracemalloc.get_traced_memory()[0]
for _ in range(N):
    obj = Leaky(42)
    # trigger __dict__ creation
    obj.extra = 1        
    del obj
gc.collect()
current = tracemalloc.get_traced_memory()[0]
tracemalloc.stop()
growth_with_dict = current - baseline
print(f"With setattr:     {growth_with_dict:>12,} bytes  ({growth_with_dict / N:.1f} B/obj)")
print(f"Delta:            {growth_with_dict - growth_no_dict:>12,} bytes")
print("Expected: ~0 bytes leaked in both cases.")
print("Actual:   ~64 bytes leaked per object when __dict__ is populated.")
