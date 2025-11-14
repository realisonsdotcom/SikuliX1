# SikuliX CLI Mode - Status Report

**Date**: 2025-01-14
**Version**: 2.1.0-SNAPSHOT

## What Has Been Accomplished

### ✅ Successfully Working:

1. **Pure CLI Mode (No Graphics)**
   - Running scripts without GUI/display requirements
   - Exit code: 0 (Success)
   - Command: `java -Djava.awt.headless=true -jar sikulixide.jar --no-display -r script.sikuli -c`

2. **Display Choice Capability**
   - New `--no-display` / `-n` flag added
   - Multiple ways to control display (see HEADLESS_CLI_IMPROVEMENTS.md)
   - `shouldUseDisplay()` centralized helper method

3. **IDE Prevention**
   - IDE GUI no longer starts in CLI mode
   - Hotkey registration skipped when appropriate
   - Clean exit after script completion

4. **Code Improvements**
   - 5 files modified with headless checks
   - Backward compatible
   - GUI mode fully preserved

## ⚠️ Remaining Issue: Graphic Automation with Xvfb

### The Problem:

**User Requirement**: Run graphic automation (screenshots, click, type) in CLI mode
**Current Status**: Hangs with xvfb due to JXGrabKey library

### Root Cause:

`LinuxHotkeyManager` uses `JXGrabKey` library which:
- Requires X11 connection
- Attempts to register global hotkeys
- Hangs when used with xvfb virtual display
- Location: `API/src/main/java/org/sikuli/basics/LinuxHotkeyManager.java`

### What Doesn't Work:

```bash
# Hangs after Jython initialization
xvfb-run java -jar sikulixide.jar -r graphic_script.sikuli -c
xvfb-run java -Dsikuli.DisableHotkeys=true -jar sikulixide.jar -r script.sikuli -c
```

## Solutions to Consider

### Option 1: Fix JXGrabKey Initialization (Recommended)

Modify `LinuxHotkeyManager` to:
1. Detect xvfb/virtual display
2. Skip JXGrabKey initialization in virtual display mode
3. Allow graphic automation without global hotkeys

**Files to modify**:
- `API/src/main/java/org/sikuli/basics/LinuxHotkeyManager.java`
- Add xvfb detection logic

### Option 2: Use GenericHotkeyManager for Linux

Force use of `GenericHotkeyManager` instead of `LinuxHotkeyManager` when in CLI mode:
- Modify `HotkeyManager.getInstance()` logic
- Skip JXGrabKey completely in CLI mode

### Option 3: Lazy Initialization

Don't initialize HotkeyManager until actually needed:
- Move from eager to lazy initialization
- Only create instance when hotkey is actually registered
- Skip entirely if no hotkeys requested

### Option 4: Use Real Display

For production use:
```bash
# With real X display
DISPLAY=:0 java -jar sikulixide.jar --no-display -r script.sikuli -c
```

## Testing Commands

### ✅ Working (Pure CLI, No Graphics):
```bash
java -Djava.awt.headless=true -jar sikulixide.jar --no-display -r script.sikuli -c
```

### ⚠️ Hangs (Graphics with Xvfb):
```bash
xvfb-run java -jar sikulixide.jar --no-display -r script.sikuli -c
```

### 🔄 To Test (Real Display):
```bash
DISPLAY=:0 java -jar sikulixide.jar --no-display -r script.sikuli -c
```

## Files Modified in This Session

1. `API/src/main/java/org/sikuli/util/CommandArgsEnum.java` - Added NODISPLAY
2. `IDE/src/main/java/org/sikuli/ide/Sikulix.java` - Display control
3. `IDE/src/main/java/org/sikuli/support/runner/AbstractLocalFileScriptRunner.java` - Console fix
4. `IDE/src/main/java/org/sikuli/support/runner/JythonRunner.java` - IDE display fix
5. `API/src/main/java/org/sikuli/util/Highlight.java` - Cleanup fix

## Documentation Created

1. `HEADLESS_CLI_IMPROVEMENTS.md` - Complete implementation details
2. `CLI_MODE_STATUS.md` - This file
3. `tmp_scripts/test_cli.sikuli/test_cli.py` - Basic test script
4. `tmp_scripts/test_graphics.sikuli/test_graphics.py` - Graphics test script

## Recommendations

### For Immediate Use:
- Use `--no-display` for non-graphic scripts (✅ Working)
- Use real DISPLAY for graphic automation
- Accept JXGrabKey limitation with xvfb

### For Complete Solution:
- Implement Option 1 or 2 above to fix JXGrabKey issue
- Test graphic automation with xvfb
- Validate all SikuliX features (click, type, capture, find)

## Summary

**What Works**: CLI mode without GUI, display choice capability
**What Needs Work**: Graphic automation with xvfb (JXGrabKey issue)
**Ready to Commit**: Yes - current improvements are valuable
**Next Step**: Fix JXGrabKey or document workaround

---

**Status**: Partial Success - CLI mode works for non-graphic scripts
**Recommendation**: Commit current changes, file JXGrabKey issue for future work
