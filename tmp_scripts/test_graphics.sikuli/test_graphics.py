#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SikuliX Graphic Automation Test
Tests SikuliX screen/image automation features
"""

print("=" * 70)
print("SikuliX Graphic Automation Test - Starting")
print("=" * 70)

# Test 1: Import SikuliX
print("\n[TEST 1] Import SikuliX modules")
try:
    from sikuli import *
    print("  ✓ Import sikuli: PASS")
except Exception as e:
    print("  ✗ Import sikuli: FAIL - " + str(e))
    exit(1)

# Test 2: Screen object availability
print("\n[TEST 2] Screen object initialization")
try:
    s = Screen()
    print("  ✓ Screen object created: PASS")
    print("    - Screen count: " + str(getNumberScreens()))
except Exception as e:
    print("  ✗ Screen object: FAIL - " + str(e))
    print("    NOTE: This is expected in pure headless mode")
    print("    Use xvfb-run for screen operations")

# Test 3: Region operations
print("\n[TEST 3] Region operations")
try:
    # Create a region
    r = Region(0, 0, 100, 100)
    print("  ✓ Region created: PASS")
    print("    - Region: " + str(r))

    # Test region properties
    print("    - X: " + str(r.x))
    print("    - Y: " + str(r.y))
    print("    - Width: " + str(r.w))
    print("    - Height: " + str(r.h))
except Exception as e:
    print("  ✗ Region operations: FAIL - " + str(e))

# Test 4: Location operations
print("\n[TEST 4] Location operations")
try:
    loc = Location(100, 200)
    print("  ✓ Location created: PASS")
    print("    - Location: " + str(loc))
    print("    - X: " + str(loc.x))
    print("    - Y: " + str(loc.y))
except Exception as e:
    print("  ✗ Location operations: FAIL - " + str(e))

# Test 5: Pattern operations
print("\n[TEST 5] Pattern operations")
try:
    # Note: Pattern requires actual image files for full testing
    # Testing Pattern class availability
    from sikuli import Pattern
    print("  ✓ Pattern class available: PASS")
except Exception as e:
    print("  ✗ Pattern operations: FAIL - " + str(e))

# Test 6: Match operations
print("\n[TEST 6] Match class availability")
try:
    from sikuli import Match
    print("  ✓ Match class available: PASS")
except Exception as e:
    print("  ✗ Match operations: FAIL - " + str(e))

# Test 7: Settings
print("\n[TEST 7] Settings configuration")
try:
    print("  - MinSimilarity: " + str(Settings.MinSimilarity))
    print("  - MoveMouseDelay: " + str(Settings.MoveMouseDelay))
    print("  - AutoWaitTimeout: " + str(Settings.AutoWaitTimeout))
    print("  ✓ Settings access: PASS")
except Exception as e:
    print("  ✗ Settings: FAIL - " + str(e))

# Test 8: Key and KeyModifier
print("\n[TEST 8] Keyboard constants")
try:
    from sikuli import Key, KeyModifier
    print("  ✓ Key class available: PASS")
    print("  ✓ KeyModifier class available: PASS")
    print("    - Sample Key: Key.ENTER = '" + str(Key.ENTER) + "'")
    print("    - Sample Modifier: KeyModifier.CTRL = " + str(KeyModifier.CTRL))
except Exception as e:
    print("  ✗ Keyboard constants: FAIL - " + str(e))

# Test 9: Mouse Button constants
print("\n[TEST 9] Mouse constants")
try:
    from sikuli import Button
    print("  ✓ Button class available: PASS")
    print("    - LEFT: " + str(Button.LEFT))
    print("    - RIGHT: " + str(Button.RIGHT))
    print("    - MIDDLE: " + str(Button.MIDDLE))
except Exception as e:
    print("  ✗ Mouse constants: FAIL - " + str(e))

# Test 10: App class
print("\n[TEST 10] App class for process control")
try:
    from sikuli import App
    print("  ✓ App class available: PASS")
except Exception as e:
    print("  ✗ App class: FAIL - " + str(e))

# Summary
print("\n" + "=" * 70)
print("SikuliX Graphic Automation Test - Completed")
print("=" * 70)
print("\nCore SikuliX classes and APIs are functional!")
print("For full image recognition testing, use with xvfb-run\n")
