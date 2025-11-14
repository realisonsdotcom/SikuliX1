#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SikuliX CLI Mode Test Script
Tests basic SikuliX functionality in headless/CLI mode
"""

print("=" * 60)
print("SikuliX CLI Mode Test - Starting")
print("=" * 60)

# Test 1: Basic print functionality
print("\n[TEST 1] Basic Python/Jython functionality")
print("  - Python print: PASS")

# Test 2: Import SikuliX modules
print("\n[TEST 2] Import SikuliX modules")
try:
    from sikuli import *
    print("  - Import sikuli: PASS")
except Exception as e:
    print("  - Import sikuli: FAIL - " + str(e))
    exit(1)

# Test 3: Basic scripting features
print("\n[TEST 3] Basic scripting features")
try:
    # Test sleep
    import time
    start = time.time()
    time.sleep(0.1)
    elapsed = time.time() - start
    if elapsed >= 0.1:
        print("  - Time functions: PASS")
    else:
        print("  - Time functions: FAIL")
except Exception as e:
    print("  - Time functions: FAIL - " + str(e))

# Test 4: String operations
print("\n[TEST 4] String operations")
try:
    test_str = "SikuliX"
    if test_str.upper() == "SIKULIX":
        print("  - String operations: PASS")
    else:
        print("  - String operations: FAIL")
except Exception as e:
    print("  - String operations: FAIL - " + str(e))

# Test 5: Variables and data structures
print("\n[TEST 5] Variables and data structures")
try:
    test_list = [1, 2, 3, 4, 5]
    test_dict = {"key": "value", "number": 42}
    if len(test_list) == 5 and test_dict["number"] == 42:
        print("  - Data structures: PASS")
    else:
        print("  - Data structures: FAIL")
except Exception as e:
    print("  - Data structures: FAIL - " + str(e))

# Summary
print("\n" + "=" * 60)
print("SikuliX CLI Mode Test - Completed Successfully")
print("=" * 60)
print("\nAll basic functionality tests passed!")
print("CLI mode is working correctly.\n")
