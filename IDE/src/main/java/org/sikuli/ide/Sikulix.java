/*
 * Copyright (c) 2010-2021, sikuli.org, sikulix.com - MIT license
 */

package org.sikuli.ide;

import org.sikuli.basics.*;
import org.sikuli.support.FileManager;
import org.sikuli.support.runner.SikulixServer;
import org.sikuli.script.SikuliXception;
import org.sikuli.support.runner.IRunner;
import org.sikuli.support.ide.Runner;
import org.sikuli.support.Commons;
import org.sikuli.support.RunTime;
import org.sikuli.support.gui.SXDialog;
import org.sikuli.support.ide.SikuliIDEI18N;

import java.io.File;
import java.io.FileOutputStream;
import java.lang.reflect.Method;

import static org.sikuli.util.CommandArgsEnum.*;

public class Sikulix {

  static SXDialog ideSplash = null;
  static int waitStart = 0;

  /**
   * Check if display/GUI should be used
   * @return false if running in headless mode or --no-display flag is set
   */
  public static boolean shouldUseDisplay() {
    return !java.awt.GraphicsEnvironment.isHeadless()
        && !Commons.hasOption(NODISPLAY)
        && !Boolean.getBoolean("sikuli.DisableDisplay");
  }

  public static void stopSplash() {
    if (waitStart > 0) {
      try {
        Thread.sleep(waitStart * 1000);
      } catch (InterruptedException e) {
      }
    }

    if (ideSplash != null) {
      ideSplash.setVisible(false);
      ideSplash.dispose();
      ideSplash = null;
    }
  }

  public static void main(String[] args) {
    //region startup
    Commons.setStartClass(Sikulix.class);
    Commons.setStartArgs(args);

    if (Commons.hasArg("h")) {
      Commons.printHelp();
      System.exit(0);
    }

    // Enable JSON mode if requested
    if (Commons.hasArg("j") || Commons.hasArg("json")) {
      org.sikuli.util.JSONOutput.enableJSONMode();
    }

    Commons.initOptions();

    Commons.globals().setOption("SX_LOCALE", SikuliIDEI18N.getLocaleShow());

    if (Commons.hasOption(APPDATA)) {
      String argValue = Commons.globals().getOption(APPDATA);
      File path = Commons.setAppDataPath(argValue);
      Commons.setTempFolder(new File(path, "Temp"));
    } else {
      Commons.setTempFolder();
    }

    if (Commons.hasOption(VERBOSE)) {
      Commons.show();
      Commons.showOptions("ARG_");
      Debug.globalDebugOn();
    }

    if (Commons.hasOption(CONSOLE)) {
      System.setProperty("sikuli.console", "false");
    }

    if (Commons.hasOption(DEBUG)) {
      Commons.globals().getOptionInteger("ARG_DEBUG", 3);
      Debug.setDebugLevel(3);
    }

    //TODO autoCheckUpdate();

    if (Commons.hasOption(RUN)) {
      // Only register hotkey if display is enabled and hotkeys are not disabled
      // This allows CLI mode to work without X11/GUI dependencies
      boolean enableHotkeys = shouldUseDisplay()
          && !Boolean.getBoolean("sikuli.DisableHotkeys");

      if (enableHotkeys) {
        try {
          HotkeyManager.getInstance().addHotkey("Abort", new HotkeyListener() {
            @Override
            public void hotkeyPressed(HotkeyEvent e) {
              if (Commons.hasOption(RUN)) {
                Runner.abortAll();
                RunTime.terminate(254, "AbortKey was pressed: aborting all running scripts");
              }
            }
          });
        } catch (Exception e) {
          Debug.log(3, "HotkeyManager: Could not register abort hotkey: %s", e.getMessage());
        }
      }

      String[] scripts = Runner.resolveRelativeFiles(Commons.getArgs("r"));
      long startTime = System.currentTimeMillis();
      int exitCode = Runner.runScripts(scripts, Commons.getUserArgs(), new IRunner.Options());
      long duration = System.currentTimeMillis() - startTime;

      if (exitCode > 255) {
        exitCode = 254;
      }

      // Output JSON if requested
      if (org.sikuli.util.JSONOutput.isJSONMode()) {
        java.util.Map<String, Object> data = new java.util.HashMap<>();
        data.put("scripts", scripts);
        data.put("duration", duration);

        if (exitCode == 0) {
          String response = org.sikuli.util.JSONOutput.success("Script execution completed successfully", exitCode, data);
          org.sikuli.util.JSONOutput.printAndExit(response, exitCode);
        } else {
          data.put("failedScript", scripts.length > 0 ? scripts[0] : "unknown");
          String response = org.sikuli.util.JSONOutput.error("Script execution failed", exitCode, data);
          org.sikuli.util.JSONOutput.printAndExit(response, exitCode);
        }
      }

      RunTime.terminate(exitCode, "");
    }

    if (Commons.hasOption(SERVER)) {
      SikulixServer.run();
      RunTime.terminate();
    }

    // Only start IDE GUI if display is enabled
    if (!shouldUseDisplay()) {
      // CLI mode - terminate after completing RUN or SERVER commands
      RunTime.terminate(0, "");
    }

    Commons.startLog(1, "IDE starting (%4.1f)", Commons.getSinceStart());
    //endregion

    if (!Commons.hasOption(VERBOSE)) {
      ideSplash = new SXDialog("sxidestartup", SikulixIDE.getWindowTop(), SXDialog.POSITION.TOP);
      ideSplash.run();
    }

    if (!Commons.hasOption(MULTI)) {
      File isRunning;
      FileOutputStream isRunningFile;
      String isRunningFilename = "s_i_k_u_l_i-ide-isrunning";
      isRunning = new File(Commons.getTempFolder(), isRunningFilename);
      boolean shouldTerminate = false;
      try {
        isRunning.createNewFile();
        isRunningFile = new FileOutputStream(isRunning);
        if (null == isRunningFile.getChannel().tryLock()) {
          Class<?> classIDE = Class.forName("org.sikuli.ide.SikulixIDE");
          Method stopSplash = classIDE.getMethod("stopSplash", new Class[0]);
          stopSplash.invoke(null, new Object[0]);
          org.sikuli.script.Sikulix.popError("Terminating: IDE already running");
          shouldTerminate = true;
        } else {
          Commons.setIsRunning(isRunning, isRunningFile);
        }
      } catch (Exception ex) {
        org.sikuli.script.Sikulix.popError("Terminating on FatalError: cannot access IDE lock for/n" + isRunning);
        shouldTerminate = true;
      }
      if (shouldTerminate) {
        System.exit(1);
      }
      for (String aFile : Commons.getTempFolder().list()) {
        if ((aFile.startsWith("Sikulix"))
            || (aFile.startsWith("jffi") && aFile.endsWith(".tmp"))) {
          FileManager.deleteFileOrFolder(new File(Commons.getTempFolder(), aFile));
        }
      }
    }

    //region IDE temp folder
    File ideTemp = new File(Commons.getTempFolder(), String.format("Sikulix_%d", FileManager.getRandomInt()));
    ideTemp.mkdirs();
    try {
      File tempTest = new File(ideTemp, "tempTest.txt");
      FileManager.writeStringToFile("temp test", tempTest);
      boolean success = true;
      if (tempTest.exists()) {
        tempTest.delete();
        if (tempTest.exists()) {
          success = false;
        }
      } else {
        success = false;
      }
      if (!success) {
        throw new SikuliXception(String.format("init: temp folder not useable: %s", Commons.getTempFolder()));
      }
    } catch (Exception e) {
      throw new SikuliXception(String.format("init: temp folder not useable: %s", Commons.getTempFolder()));
    }
    Commons.setIDETemp(ideTemp);
    //endregion

    if (Commons.runningMac()) {
      try {
        System.setProperty("apple.laf.useScreenMenuBar", "true");
      } catch (Exception e) {
      }
    }

    SikulixIDE.start();

    //TODO start IDE in subprocess?
    //region IDE subprocess
    if (false) {
      /*
      if (false) {
        RunTime.terminate(999, "//TODO start IDE in subprocess?");
        List<String> cmd = new ArrayList<>();
        System.getProperty("java.home");
        if (Commons.runningWindows()) {
          cmd.add(System.getProperty("java.home") + "\\bin\\java.exe");
        } else {
          cmd.add(System.getProperty("java.home") + "/bin/java");
        }
        if (!Commons.isJava8()) {
      */
//      Suppress Java 9+ warnings
//      --add-opens
//      java.desktop/javax.swing.plaf.basic=ALL-UNNAMED
//      --add-opens
//      java.base/sun.nio.ch=ALL-UNNAMED
//      --add-opens
//      java.base/java.io=ALL-UNNAMED
/*

//TODO IDE start: --add-opens supress warnings
          cmd.add("--add-opens");
          cmd.add("java.desktop/javax.swing.plaf.basic=ALL-UNNAMED");
          cmd.add("--add-opens");
          cmd.add("java.base/sun.nio.ch=ALL-UNNAMED");
          cmd.add("--add-opens");
          cmd.add("java.base/java.io=ALL-UNNAMED");
        }

        cmd.add("-Dfile.encoding=UTF-8");
        cmd.add("-Dsikuli.IDE_should_run");

        if (!classPath.isEmpty()) {
          cmd.add("-cp");
          cmd.add(classPath);
        }

        cmd.add("org.sikuli.ide.SikulixIDE");
//      cmd.addAll(finalArgs);

        RunTime.startLog(3, "*********************** leaving start");
        //TODO detach IDE: for what does it make sense?
*/
/*
    if (shouldDetach()) {
      ProcessRunner.detach(cmd);
      System.exit(0);
    } else {
      int exitCode = ProcessRunner.runBlocking(cmd);
      System.exit(exitCode);
    }
*/
/*

        int exitCode = ProcessRunner.runBlocking(cmd);
        System.exit(exitCode);
      }
      //endregion
*/
    }
    //endregion
  }
}
