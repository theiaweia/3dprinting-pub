// Desk fan controller: Seeed XIAO ESP32-S3, Noctua NF-A20 5V PWM, one 10k pot (target temperature), BME280 (I2C), Wi-Fi web page and JSON API.
// UNTESTED on hardware. Bring-up order: board alone, then BME280, then pot, then fan (see the serial printout), then Wi-Fi.
//
// Wiring (3.3 V logic on the ESP32 side), matches wiring.html:
//   D0 -> 330 ohm -> fan PWM (blue), direct drive (NF-A20 5V PWM spec: high = 3.3-6 V, low = 0-0.4 V, 18-30 kHz, 20-100% duty)
//   D1 <- fan tach (green), 2.2 k pull-up to 3V3 (Noctua spec: open collector, 1-5 mA, 5.5 V max)
//   D3 <- pot wiper (outer lugs on 3V3 and GND), 0.1 uF wiper to GND. D3 is GPIO4 on ADC1, so it works with Wi-Fi on.
//   D4 = SDA, D5 = SCL to the BME280 (address 0x76 with SDO to GND)
//   Power: USB-C into the XIAO; the fan's +5 V (yellow) from the 5V pad, GND (black) to GND, 100-470 uF across it.
//
// Control: the pot sets the fan speed directly (fully counter-clockwise = off, then 20..100%). A web or API call takes over
//   until the pot is turned again, or until its hold_s runs out. AUTO (temperature-based) is selected from the web page or API.
//   AUTO: the fan starts when the smoothed temperature reaches the target, ramps from MIN_RUN_PCT to 100% over RAMP_F
//   degrees above it, and stops again below target - HYST_F. MANUAL: a fixed percentage. OFF: stopped.
// Nothing is saved across a reboot except the Wi-Fi login: after power-up the knob is in charge.
//
// Wi-Fi: no password in the code. First boot (or after "wifireset") the fan opens its own network "DeskFan-Setup"; join it
// from a phone, a setup page opens, pick your network and password, and it restarts onto your Wi-Fi at http://desk-fan.local/.
// API: GET /api/status, GET /api/history, POST /api/control {"mode":"auto|manual|off","fan_pct":40,"target_f":78,"hold_s":600}.
// No authentication: keep it on a trusted home network.
//
// Serial (115200): "f40" forces the fan to 40% (bench test), "a" returns to normal, "wifireset" clears the Wi-Fi login, "ssid <name>" then "pass <password>" store it without the phone page, "ip".
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#if __has_include("secrets.h")
#include "secrets.h"   // optional, git-ignored: #define WIFI_SSID / WIFI_PASS
#endif
#include <ArduinoJson.h>
#include "page.h"

// ---- Pins ----
const int PIN_PWM = D0;
const int PIN_TACH = D1;
const int PIN_POT = D3;             // GPIO4. Not D2: that is GPIO3, a strapping pin (sets the JTAG source at boot)
const uint8_t BME_ADDR = 0x76;      // 0x77 on some modules

// ---- Fan / PWM ----
const uint32_t PWM_HZ = 25000;      // Noctua: 25 kHz target (21-28 kHz supported)
const uint8_t PWM_BITS = 8;
const bool PWM_INVERTED = false;    // false: the pin drives the fan's PWM wire directly; true only with an inverting stage
const int TACH_PULSES_PER_REV = 2;  // 4-pole motor (spec: 4/4/1) = 2 pulses per rev; confirm: 100% should print about 800 rpm

// ---- Speed limits (percent) ----
const int MIN_RUN_PCT = 40;         // spec: PWM range 20-100%, but the rpm table starts at 40% (300 rpm; 60% = 510, 80% = 675, 100% = 800). Try 20 on the bench.
const int MAX_PCT = 100;
const int MULT_FLOOR_PCT = 20;      // lowest speed the pot asks for (Noctua PWM range starts at 20%)
const int SENSOR_FAIL_PCT = 40;     // fan speed when the BME280 does not answer (never leave the fan off blind)

// ---- Pot and target temperature (degrees F; tune on the desk) ----
const float POT_OFF = 0.03f;        // pot below this fraction of its travel = fan off
const float POT_TAKEOVER = 0.03f;   // pot movement (fraction of travel) that takes control back from the network
const float T_SET_MIN_F = 68.0f;    // target at the low end of the pot's range
const float T_SET_MAX_F = 92.0f;    // target at the full-clockwise end
const float T_LIMIT_MIN_F = 50.0f;  // targets set over the network are clamped to this range
const float T_LIMIT_MAX_F = 110.0f;
const float RAMP_F = 8.0f;          // fan reaches 100% this many degrees above the target
const float HYST_F = 2.0f;          // fan stops below target - HYST_F
const float TEMP_SMOOTH = 0.4f;     // 1 Hz low-pass on the temperature used for control (1 = no smoothing)

// ---- Network ----
const char *HOSTNAME = "desk-fan";
const char *AP_NAME = "DeskFan-Setup";
const uint32_t WIFI_TIMEOUT_MS = 20000;     // give up on the saved network after this and open the setup network
const uint32_t AP_RETRY_MS = 300000;        // in setup mode with a saved login and nobody connected: reboot and try again
const int HIST_N = 240;                     // history samples
const uint32_t HIST_MS = 30000;             // one sample every 30 s = 2 hours

enum Mode { M_AUTO, M_MANUAL, M_OFF };
enum Source { SRC_POT, SRC_WEB };
enum WifiState { W_CONNECTING, W_STA, W_AP };

Adafruit_BME280 bme;
bool bmeOk = false;
Preferences prefs;
WebServer server(80);
DNSServer dns;

volatile uint32_t tachPulses = 0;
void IRAM_ATTR onTach() { tachPulses = tachPulses + 1; }

// ---- State ----
int fanPct = 0;
int forcePct = -1;                  // >= 0: bench override from the serial port
int rpmNow = 0;
bool running = false;
float tempF = NAN;                  // raw reading
float tempS = NAN;                  // smoothed, used for control
float humidity = NAN, pressure = NAN;
float potNow = 0.0f, potAnchor = 0.0f;
Mode mode = M_AUTO;
Source source = SRC_POT;
float targetF = 78.0f;
int manualPct = 50;
uint32_t holdUntil = 0;             // millis() when a web hold ends; 0 = no hold
WifiState wstate = W_CONNECTING;
uint32_t wifiStart = 0;
String savedSsid, savedPass;

struct Sample { int16_t t10; uint8_t fan; };
Sample hist[HIST_N];
int histCount = 0, histHead = 0;

// ---- PWM ----
void pwmBegin() {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(PIN_PWM, PWM_HZ, PWM_BITS);
#else
  ledcSetup(0, PWM_HZ, PWM_BITS);
  ledcAttachPin(PIN_PWM, 0);
#endif
}

void pwmWrite(uint32_t duty) {
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(PIN_PWM, duty);
#else
  ledcWrite(0, duty);
#endif
}

void setFan(int pct) {
  pct = constrain(pct, 0, 100);
  fanPct = pct;
  uint32_t duty = (uint32_t)pct * ((1u << PWM_BITS) - 1) / 100;
  if (PWM_INVERTED) duty = ((1u << PWM_BITS) - 1) - duty;
  pwmWrite(duty);
}

// ---- Pot and control ----
// Pot position 0..1: 16-sample average, then a light low-pass so the target does not jitter.
float readPot() {
  static float smooth = -1.0f;
  uint32_t sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(PIN_POT);
  float v = (sum / 16.0f) / 4095.0f;
  smooth = (smooth < 0.0f) ? v : smooth + 0.2f * (v - smooth);
  return smooth;
}

float targetFromPot(float pot) {
  float f = constrain((pot - POT_OFF) / (1.0f - POT_OFF), 0.0f, 1.0f);
  return T_SET_MIN_F + f * (T_SET_MAX_F - T_SET_MIN_F);
}

// The pot sets the fan speed directly: off at the bottom, then MULT_FLOOR_PCT..100%. A web or API call takes over until the
// pot is turned again (or hold_s runs out); AUTO (temperature-based) is a web/API mode.
void updateControl() {
  if (holdUntil && (int32_t)(millis() - holdUntil) >= 0) { holdUntil = 0; source = SRC_POT; potAnchor = potNow; }   // hold over: knob again
  if (fabsf(potNow - potAnchor) > POT_TAKEOVER) { source = SRC_POT; holdUntil = 0; potAnchor = potNow; }
  if (source == SRC_POT) {
    if (potNow < POT_OFF) mode = M_OFF;
    else {
      mode = M_MANUAL;
      float f = constrain((potNow - POT_OFF) / (1.0f - POT_OFF), 0.0f, 1.0f);
      manualPct = MULT_FLOOR_PCT + (int)(f * (MAX_PCT - MULT_FLOOR_PCT) + 0.5f);
    }
  }
}

int autoPct() {
  if (isnan(tempS)) return SENSOR_FAIL_PCT;
  if (running && tempS < targetF - HYST_F) running = false;
  if (!running && tempS >= targetF) running = true;
  if (!running) return 0;
  float f = constrain((tempS - targetF) / RAMP_F, 0.0f, 1.0f);
  return MIN_RUN_PCT + (int)(f * (MAX_PCT - MIN_RUN_PCT));
}

int wantPct() {
  if (forcePct >= 0) return forcePct;
  if (mode == M_OFF) return 0;
  if (mode == M_MANUAL) return manualPct;
  return autoPct();
}

// ---- Wi-Fi ----
void startAp() {
  WiFi.mode(WIFI_AP_STA);
  WiFi.softAP(AP_NAME);
  dns.start(53, "*", WiFi.softAPIP());       // captive portal: every name goes to the setup page
  wstate = W_AP;
  wifiStart = millis();
  Serial.printf("setup network \"%s\" is up: join it and open http://%s/\n", AP_NAME, WiFi.softAPIP().toString().c_str());
}

void wifiBegin() {
  prefs.begin("wifi", true);
  savedSsid = prefs.getString("ssid", "");
  savedPass = prefs.getString("pass", "");
  prefs.end();
#ifdef WIFI_SSID
  if (!savedSsid.length()) { savedSsid = WIFI_SSID; savedPass = WIFI_PASS; }   // from src/secrets.h (not committed)
#endif
  if (savedSsid.length()) {
    WiFi.mode(WIFI_STA);
    WiFi.setHostname(HOSTNAME);
    WiFi.begin(savedSsid.c_str(), savedPass.c_str());
    wstate = W_CONNECTING;
    wifiStart = millis();
    Serial.printf("joining \"%s\"...\n", savedSsid.c_str());
  } else {
    startAp();
  }
}

void wifiLoop() {
  if (wstate == W_CONNECTING) {
    if (WiFi.status() == WL_CONNECTED) {
      wstate = W_STA;
      MDNS.begin(HOSTNAME);
      MDNS.addService("http", "tcp", 80);
      Serial.printf("on Wi-Fi: http://%s/  or  http://%s.local/\n", WiFi.localIP().toString().c_str(), HOSTNAME);
    } else if (millis() - wifiStart > WIFI_TIMEOUT_MS) {
      // Say why: status 1 = network not seen (name wrong, 5 GHz only, too far), 4 = connect failed (usually wrong password).
      Serial.printf("could not join \"%s\", wifi status %d. Networks the fan can see:\n", savedSsid.c_str(), (int)WiFi.status());
      int n = WiFi.scanNetworks();
      for (int i = 0; i < n && i < 15; i++) Serial.printf("  \"%s\"  %d dBm  channel %d%s\n", WiFi.SSID(i).c_str(), (int)WiFi.RSSI(i), (int)WiFi.channel(i), WiFi.SSID(i) == savedSsid ? "   <- yours" : "");
      if (n <= 0) Serial.println("  none");
      startAp();
    }
  } else if (wstate == W_AP) {
    dns.processNextRequest();
    if (savedSsid.length() && WiFi.softAPgetStationNum() == 0 && millis() - wifiStart > AP_RETRY_MS) ESP.restart();
  }
}

// ---- Web ----
void sendJson(JsonDocument &doc, int code = 200) {
  String out;
  serializeJson(doc, out);
  server.sendHeader("Access-Control-Allow-Origin", "*");
  server.send(code, "application/json", out);
}

void statusJson(JsonDocument &doc) {
  if (isnan(tempF)) doc["temp_f"] = nullptr; else { doc["temp_f"] = serialized(String(tempF, 1)); doc["temp_c"] = serialized(String((tempF - 32.0f) * 5.0f / 9.0f, 1)); }
  if (isnan(humidity)) doc["humidity"] = nullptr; else doc["humidity"] = serialized(String(humidity, 0));
  if (!isnan(pressure)) doc["pressure_hpa"] = serialized(String(pressure, 1));
  doc["target_f"] = serialized(String(targetF, 1));
  doc["mode"] = mode == M_AUTO ? "auto" : mode == M_MANUAL ? "manual" : "off";
  doc["source"] = source == SRC_POT ? "knob" : "network";
  doc["fan_pct"] = fanPct;
  doc["rpm"] = rpmNow;
  doc["pot_pct"] = (int)(potNow * 100.0f);
  doc["hold_s_left"] = holdUntil ? max(0, (int)((int32_t)(holdUntil - millis()) / 1000)) : 0;
  doc["sensor_ok"] = bmeOk && !isnan(tempF);
  doc["uptime_s"] = (uint32_t)(millis() / 1000);
  doc["rssi"] = WiFi.RSSI();
  doc["ip"] = WiFi.localIP().toString();
}

void handleStatus() { JsonDocument doc; statusJson(doc); sendJson(doc); }

void handleHistory() {
  String out = "{\"interval_s\":" + String(HIST_MS / 1000) + ",\"t\":[";
  for (int i = 0; i < histCount; i++) {
    const Sample &s = hist[(histHead - histCount + i + HIST_N) % HIST_N];
    if (i) out += ',';
    out += String(s.t10 / 10.0f, 1);
  }
  out += "],\"f\":[";
  for (int i = 0; i < histCount; i++) {
    if (i) out += ',';
    out += String(hist[(histHead - histCount + i + HIST_N) % HIST_N].fan);
  }
  out += "]}";
  server.sendHeader("Access-Control-Allow-Origin", "*");
  server.send(200, "application/json", out);
}

// POST /api/control, any of: mode ("auto"|"manual"|"off"), fan_pct (0-100; alone it implies manual),
// target_f or target_c (clamped), hold_s (manual/off revert to the knob after this many seconds; 0 = until the knob moves).
void handleControl() {
  JsonDocument doc;
  if (deserializeJson(doc, server.arg("plain"))) {
    JsonDocument err; err["error"] = "body must be JSON"; sendJson(err, 400); return;
  }
  const char *m = doc["mode"] | (const char *)nullptr;
  if (m) {
    if (!strcmp(m, "auto")) mode = M_AUTO;
    else if (!strcmp(m, "manual")) mode = M_MANUAL;
    else if (!strcmp(m, "off")) mode = M_OFF;
    else { JsonDocument err; err["error"] = "mode must be auto, manual or off"; sendJson(err, 400); return; }
  }
  if (doc["fan_pct"].is<int>()) {
    manualPct = constrain((int)doc["fan_pct"], 0, 100);
    if (!m) mode = M_MANUAL;
  }
  if (doc["target_f"].is<float>()) targetF = constrain((float)doc["target_f"], T_LIMIT_MIN_F, T_LIMIT_MAX_F);
  else if (doc["target_c"].is<float>()) targetF = constrain((float)doc["target_c"] * 9.0f / 5.0f + 32.0f, T_LIMIT_MIN_F, T_LIMIT_MAX_F);
  int hold = doc["hold_s"] | 0;
  holdUntil = (hold > 0 && mode != M_AUTO) ? millis() + (uint32_t)hold * 1000UL : 0;
  source = SRC_WEB;
  potAnchor = potNow;               // the knob must be turned again to take over
  Serial.printf("network: mode=%d target=%.1fF manual=%d%% hold=%ds\n", mode, targetF, manualPct, hold);
  JsonDocument out; statusJson(out); sendJson(out);
}

void handleSetupPage() {
  String page = FPSTR(SETUP_TOP);
  int n = WiFi.scanNetworks();
  for (int i = 0; i < n && i < 20; i++) page += "<option value=\"" + WiFi.SSID(i) + "\">";
  page += FPSTR(SETUP_BOTTOM);
  server.send(200, "text/html", page);
}

void handleSave() {
  String ssid = server.arg("ssid");
  if (!ssid.length()) { server.send(400, "text/plain", "network name needed"); return; }
  prefs.begin("wifi", false);
  prefs.putString("ssid", ssid);
  prefs.putString("pass", server.arg("pass"));
  prefs.end();
  server.send(200, "text/html", "<meta name=viewport content='width=device-width,initial-scale=1'><p>Saved. The fan is restarting and will join your Wi-Fi. Reconnect your phone to your own network, then open <b>http://desk-fan.local/</b> (or the IP shown on the serial port).</p>");
  delay(1000);
  ESP.restart();
}

void webBegin() {
  server.on("/", HTTP_GET, []() {
    if (wstate == W_AP) handleSetupPage(); else server.send_P(200, "text/html", PAGE);
  });
  server.on("/save", HTTP_POST, handleSave);
  server.on("/api/status", HTTP_GET, handleStatus);
  server.on("/api/history", HTTP_GET, handleHistory);
  server.on("/api/control", HTTP_POST, handleControl);
  server.on("/api/control", HTTP_OPTIONS, []() {
    server.sendHeader("Access-Control-Allow-Origin", "*");
    server.sendHeader("Access-Control-Allow-Methods", "POST, GET, OPTIONS");
    server.sendHeader("Access-Control-Allow-Headers", "Content-Type");
    server.send(204);
  });
  server.onNotFound([]() {            // captive portal: send unknown addresses to the setup page
    if (wstate == W_AP) { server.sendHeader("Location", String("http://") + WiFi.softAPIP().toString() + "/"); server.send(302); }
    else server.send(404, "text/plain", "not found");
  });
  server.begin();
}

// ---- Serial ----
void handleSerial() {
  static String line;
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c != '\n' && c != '\r') { line += c; continue; }
    if (line.length()) {
      if (line[0] == 'f') { forcePct = constrain(line.substring(1).toInt(), 0, 100); Serial.printf("forced fan to %d%%\n", forcePct); }
      else if (line == "a") { forcePct = -1; Serial.println("back to normal control"); }
      else if (line == "ip") Serial.printf("ip %s, state %d\n", WiFi.localIP().toString().c_str(), (int)wstate);
      else if (line.startsWith("ssid ")) { prefs.begin("wifi", false); prefs.putString("ssid", line.substring(5)); prefs.end(); Serial.println("ssid saved; now type: pass <password>"); }
      else if (line.startsWith("pass ")) { prefs.begin("wifi", false); prefs.putString("pass", line.substring(5)); prefs.end(); Serial.println("password saved, restarting"); delay(300); ESP.restart(); }
      else if (line == "wifireset") { prefs.begin("wifi", false); prefs.clear(); prefs.end(); Serial.println("Wi-Fi login cleared, restarting"); delay(300); ESP.restart(); }
    }
    line = "";
  }
}

void setup() {
  Serial.begin(115200);
  delay(1500);                      // let the USB serial connect so the first lines are not lost
  pinMode(PIN_TACH, INPUT_PULLUP);  // the 2.2 k external pull-up does the real work; this is a fallback
  attachInterrupt(digitalPinToInterrupt(PIN_TACH), onTach, FALLING);
  analogReadResolution(12);
  pwmBegin();
  setFan(0);
  // XIAO ESP32-S3: SDA = D4, SCL = D5. If nothing answers, try them swapped (a swapped pair of wires is the common mistake).
  auto scan = [&]() { int n = 0; for (uint8_t a = 1; a < 127; a++) { Wire.beginTransmission(a); if (!Wire.endTransmission()) { Serial.printf("I2C device at 0x%02X\n", a); n++; } } return n; };
  Wire.begin(D4, D5);
  if (!scan()) {
    Serial.println("I2C: nothing on SDA=D4 / SCL=D5, trying them swapped");
    Wire.end(); Wire.begin(D5, D4);
    if (scan()) Serial.println("I2C: found it with D4 and D5 SWAPPED: your SDA and SCL wires are crossed (works, but fix the wiring when convenient)");
    else Serial.println("I2C: nothing either way: check 3V3, GND and the solder joints on the sensor");
  }
  bmeOk = bme.begin(0x76) || bme.begin(0x77);
  if (!bmeOk) Serial.println("BME280 not found at 0x76 or 0x77: check SDA=D4, SCL=D5, 3V3 and GND (the I2C list above shows what answered); fan runs at the fail-safe speed");
  else Serial.printf("sensor ID 0x%02X (0x60 = BME280, 0x58 = BMP280 without humidity)\n", (unsigned)bme.sensorID());
  potNow = potAnchor = readPot();
  for (int i = 0; i < 20; i++) potNow = potAnchor = readPot();   // let the low-pass settle on the real position
  wifiBegin();
  webBegin();
  Serial.println("ready. Serial: f<0-100> force fan %, a = normal, ip, ssid <name>, pass <pw>, wifireset");
}

void loop() {
  static uint32_t lastSlow = 0, lastHist = 0;
  handleSerial();
  wifiLoop();
  server.handleClient();

  potNow = readPot();
  updateControl();

  uint32_t now = millis();
  if (now - lastSlow >= 1000) {
    if (bmeOk) {
      float c = bme.readTemperature();
      tempF = isnan(c) ? NAN : c * 9.0f / 5.0f + 32.0f;
      humidity = bme.readHumidity();
      pressure = bme.readPressure() / 100.0f;
    }
    if (!isnan(tempF)) tempS = isnan(tempS) ? tempF : tempS + TEMP_SMOOTH * (tempF - tempS);
    else tempS = NAN;

    noInterrupts();
    uint32_t pulses = tachPulses;
    tachPulses = 0;
    interrupts();
    uint32_t dt = now - lastSlow;
    rpmNow = dt ? (int)(pulses * 60000UL / TACH_PULSES_PER_REV / dt) : 0;
    lastSlow = now;

    Serial.printf("%s %-6s %-7s temp=%.1fF  target=%.1fF  fan=%d%%  rpm=%d  pot=%.0f%%\n",
                  forcePct >= 0 ? "FORCED" : "AUTO  ", mode == M_AUTO ? "auto" : mode == M_MANUAL ? "manual" : "off",
                  source == SRC_POT ? "knob" : "network", tempF, targetF, fanPct, rpmNow, potNow * 100.0f);
  }
  if (now - lastHist >= HIST_MS) {
    lastHist = now;
    hist[histHead] = { (int16_t)(isnan(tempF) ? 0 : tempF * 10.0f), (uint8_t)fanPct };
    histHead = (histHead + 1) % HIST_N;
    if (histCount < HIST_N) histCount++;
  }

  int want = wantPct();
  if (want > 0 && want < MIN_RUN_PCT) want = MIN_RUN_PCT;   // never sit in the stall zone between 1% and MIN_RUN_PCT
  if (want != fanPct) setFan(want);
  delay(10);
}
