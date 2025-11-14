/*
 * Copyright (c) 2010-2025, sikuli.org, sikulix.com - MIT license
 */
package org.sikuli.util;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.text.SimpleDateFormat;
import java.util.Date;

/**
 * JSON output formatter for AI-friendly CLI responses
 */
public class JSONOutput {

  private static final ObjectMapper mapper = new ObjectMapper();
  private static boolean jsonMode = false;

  static {
    mapper.enable(SerializationFeature.INDENT_OUTPUT);
    mapper.setDateFormat(new SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss.SSSXXX"));
  }

  /**
   * Enable JSON output mode
   */
  public static void enableJSONMode() {
    jsonMode = true;
  }

  /**
   * Disable JSON output mode
   */
  public static void disableJSONMode() {
    jsonMode = false;
  }

  /**
   * Check if JSON mode is enabled
   *
   * @return true if JSON mode is enabled
   */
  public static boolean isJSONMode() {
    return jsonMode;
  }

  /**
   * Create a success JSON response
   *
   * @param message Success message
   * @param exitCode Exit code
   * @return JSON string
   */
  public static String success(String message, int exitCode) {
    return createResponse("success", exitCode, message, null, null);
  }

  /**
   * Create a success JSON response with data
   *
   * @param message Success message
   * @param exitCode Exit code
   * @param data Additional data
   * @return JSON string
   */
  public static String success(String message, int exitCode, Object data) {
    return createResponse("success", exitCode, message, data, null);
  }

  /**
   * Create an error JSON response
   *
   * @param message Error message
   * @param exitCode Exit code
   * @return JSON string
   */
  public static String error(String message, int exitCode) {
    return createResponse("error", exitCode, null, null, message);
  }

  /**
   * Create an error JSON response with details
   *
   * @param message Error message
   * @param exitCode Exit code
   * @param errorDetails Error details
   * @return JSON string
   */
  public static String error(String message, int exitCode, Object errorDetails) {
    return createResponse("error", exitCode, null, errorDetails, message);
  }

  /**
   * Create a JSON response
   *
   * @param status Status: success, error, timeout
   * @param exitCode Exit code
   * @param message Message
   * @param data Additional data
   * @param error Error message
   * @return JSON string
   */
  public static String createResponse(String status, int exitCode, String message, Object data, String error) {
    try {
      ObjectNode response = mapper.createObjectNode();
      response.put("status", status);
      response.put("exitCode", exitCode);
      response.put("timestamp", new SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss.SSSXXX").format(new Date()));

      if (message != null) {
        response.put("message", message);
      }

      if (error != null) {
        response.put("error", error);
      }

      if (data != null) {
        response.set("data", mapper.valueToTree(data));
      }

      return mapper.writeValueAsString(response);
    } catch (Exception e) {
      // Fallback to simple JSON if serialization fails
      return String.format("{\"status\":\"error\",\"exitCode\":%d,\"error\":\"JSON serialization failed: %s\"}",
          exitCode, e.getMessage());
    }
  }

  /**
   * Print JSON response and exit
   *
   * @param response JSON response string
   * @param exitCode Exit code
   */
  public static void printAndExit(String response, int exitCode) {
    System.out.println(response);
    System.exit(exitCode);
  }

  /**
   * Print message (respects JSON mode)
   *
   * @param message Message to print
   */
  public static void print(String message) {
    if (!jsonMode) {
      System.out.println(message);
    }
  }

  /**
   * Print error message (respects JSON mode)
   *
   * @param message Error message
   */
  public static void printError(String message) {
    if (!jsonMode) {
      System.err.println(message);
    }
  }
}
