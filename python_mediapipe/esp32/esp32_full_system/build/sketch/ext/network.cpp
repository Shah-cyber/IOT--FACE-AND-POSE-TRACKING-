#line 1 "C:\\Users\\User\\OneDrive\\Documents\\flutter projects\\Project iot\\python_mediapipe\\esp32\\esp32_full_system\\ext\\network.cpp"
#include <Arduino.h>
#include <WiFi.h>
#include <WebSocketsServer.h>   // (Links2004 / Markus Sattler)
#include <ArduinoJson.h>
#include "../header/network.h"
#include "../header/config.h"
#include "../header/state.h"
#include "../header/led.h"
#include "../header/display.h"
#include "../header/tracking.h" // [NEW]
#include "../header/pulse.h"    // [NEW] For updatePulse() calls during HTTP

static unsigned long lastTrackingMs = 0;
static bool hadTracking = false;

WebSocketsServer ws(81);

static void onWsEvent(uint8_t num, WStype_t type, uint8_t* payload, size_t length) {
  (void)num;
  if (type != WStype_TEXT) return;
  if (sessionDone) return; // Ignore tracking after session completion

  StaticJsonDocument<128> doc;
  DeserializationError err = deserializeJson(doc, payload, length);
  if (err) return;
  if (!doc.containsKey("x") || !doc.containsKey("w")) return;

  int x = doc["x"].as<int>();
  int w = doc["w"].as<int>();
  if (w <= 0 || x < 0) return;

  lastTrackingMs = millis();
  hadTracking = true;
  updateTracking(x, w);
}

void initWebSocket() {
  Serial.println("[4.5/4] Starting WebSocket server (tracking)...");
  ws.begin();
  ws.onEvent(onWsEvent);
  Serial.println("✓ WebSocket Server Started on port 81!");
}

void wsLoop() {
  ws.loop();

  // Target-lock timeout: only center if tracking missing > 500ms during active session
  if (hadTracking && !sessionDone && (millis() - lastTrackingMs) > 500) {
    returnToCenter();
    hadTracking = false;
  }
}


void initWiFi() {
  Serial.println("[3/4] Connecting to WiFi...");
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SH110X_WHITE);
  display.setCursor(0, 0);
  display.println("Connecting WiFi");
  display.setCursor(0, 10);
  display.println(ssid);
  display.display();
  
  if (!WiFi.config(local_IP, gateway, subnet)) {
    Serial.println("STA Failed to configure");
  }

  WiFi.begin(ssid, password);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n✓ WiFi Connected!");
    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());
    
    display.clearDisplay();
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("WiFi Connected!");
    display.setCursor(0, 10);
    display.println(WiFi.localIP());
    display.display();
    
    setRGB(0, 255);  // Green = connected
    delay(2000);
  } else {
    Serial.println("\n✗ WiFi Connection Failed!");
    display.clearDisplay();
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("WiFi FAILED!");
    display.setCursor(0, 10);
    display.println("Check settings");
    display.display();
    setRGB(255, 0);  // Red = error
    while(1) { delay(1000); }  // Stop here
  }
}

void initServer() {
  Serial.println("[4/4] Setting up HTTP server...");
  
  server.on("/", handleRoot);
  server.on("/status", handleStatus);
  server.on("/feedback", HTTP_POST, handleFeedback);
  server.on("/form", HTTP_POST, handleForm);
  server.on("/rep", handleRep);
  server.on("/reset", handleReset);
  server.on("/cmd", handleCmd); // [NEW]
  server.on("/degree", handleDegree); // [NEW]
  server.on("/pulse", handlePulse); // [NEW]
  server.onNotFound(handleNotFound);
  
  server.begin();
  Serial.println("✓ HTTP Server Started!");
  Serial.println("\n=================================");
  Serial.println("READY! Send commands to:");
  Serial.print("http://");
  Serial.println(WiFi.localIP());
  Serial.println("=================================\n");
}

// HTML Page with Modern UI and AJAX for real-time updates
void handleRoot() {
  String html = R"rawliteral(
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Posture AI Controller</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;500;700&display=swap" rel="stylesheet">
    <style>
        :root { --bg: #0f172a; --card: #1e293b; --acc: #38bdf8; --text: #f8fafc; }
        body { font-family: 'Outfit',sans-serif; background: var(--bg); color: var(--text); margin: 0; min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: center; }
        .app-container { width: 90%; max-width: 400px; background: var(--card); padding: 2rem; border-radius: 20px; text-align: center; box-shadow: 0 10px 25px rgba(0,0,0,0.3); }
        .hidden { display: none; }
        h1 { background: linear-gradient(to right, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 2rem; }
        .btn { display: block; width: 100%; padding: 1rem; margin: 1rem 0; background: #334155; border: none; border-radius: 12px; color: white; font-size: 1.1rem; cursor: pointer; transition: 0.2s; position: relative; z-index: 10; pointer-events: auto; -webkit-tap-highlight-color: transparent; }
        .btn-primary { background: linear-gradient(135deg, #38bdf8, #3b82f6); font-weight: 700; }
        .btn:active { transform: scale(0.98); }
        .btn:hover { opacity: 0.9; }
        .btn:focus { outline: 2px solid #38bdf8; outline-offset: 2px; }
        input, select { width: 90%; padding: 1rem; margin: 1rem 0; background: #0f172a; border: 1px solid #334155; color: white; border-radius: 8px; font-size: 1rem; }
        .metric-big { font-size: 5rem; font-weight: 700; line-height: 1; margin: 1rem 0; }
        .label { font-size: 0.9rem; letter-spacing: 2px; text-transform: uppercase; color: #94a3b8; }
        .feedback-box { min-height: 3rem; color: var(--acc); font-weight: 500; margin-top: 1rem; }
        /* Table Styles */
        .history-table { width: 100%; border-collapse: collapse; margin-top: 1rem; font-size: 0.9rem; }
        .history-table th { text-align: left; color: #94a3b8; padding: 0.5rem; border-bottom: 1px solid #334155; }
        .history-table td { padding: 0.8rem 0.5rem; border-bottom: 1px solid #334155; }
        .history-date { font-size: 0.75rem; color: #64748b; }
    </style>
</head>
<body>
    <div class="app-container">
        
        <!-- PAGE 1: WELCOME -->
        <div id="p-welcome">
            <h1>Posture AI</h1>
            <p>Smart Assistant Ready</p>
            <div style="font-size: 3rem; margin: 2rem 0;">🧘</div>
            <button class="btn btn-primary" id="btn-start-session">Start Session</button>
            <button class="btn" id="btn-history">📜 History</button>
        </div>

        <!-- PAGE 2: SELECT EXERCISE -->
        <div id="p-exercise" class="hidden">
            <h1>Select Exercise</h1>
            <button class="btn" onclick="selectEx('bicep_curl')">💪 Bicep Curl</button>
            <button class="btn" style="opacity: 0.5; cursor: not-allowed; pointer-events: none;" disabled>🦵 Squat (Coming Soon)</button>
            <button class="btn" style="opacity: 0.5; cursor: not-allowed; pointer-events: none;" disabled>🏋️ Shoulder Press (Coming Soon)</button>
            <button class="btn" style="margin-top:2rem; background:transparent; color:#64748b" onclick="nav('p-welcome')">Back</button>
        </div>

        <!-- PAGE 3: CONFIG -->
        <div id="p-config" class="hidden">
            <h1>Configure</h1>
            <h2 id="conf-title" style="color:var(--acc)">Exercise</h2>
            
            <div class="label">Target Reps</div>
            <input type="number" id="inp-reps" value="10" min="1" max="100">
            
            <div class="label">Sets</div>
            <input type="number" id="inp-sets" value="1" min="1" max="5">
            
            <button type="button" class="btn btn-primary" onclick="startSession()">🚀 GO!</button>
            <button class="btn" onclick="nav('p-exercise')">Back</button>
        </div>

        <!-- PAGE 4: ACTIVE SESSION -->
        <div id="p-active" class="hidden">
            <div class="label" id="act-ex">EXERCISE</div>
            <div class="metric-big" id="act-reps">0</div>
            <div class="label" id="act-set">SET 1 / 1</div>
            
            <div class="feedback-box" id="act-feed">Waiting for AI...</div>
            
            <!-- PULSE SENSOR DATA -->
            <div style="display: flex; gap: 10px; margin-top: 1rem; justify-content: center;">
                <div id="hr-box" style="background: rgba(239, 68, 68, 0.2); padding: 10px; border-radius: 12px; border: 1px solid #ef4444; min-width: 80px;">
                    <div style="font-size: 0.8rem; color: #fca5a5;">HEART RATE</div>
                    <div style="font-size: 1.5rem; font-weight: bold;" id="act-hr">--</div>
                    <div style="font-size: 0.7rem;">BPM</div>
                    <div id="hr-status" style="font-size: 0.6rem; color: #94a3b8; margin-top: 4px;"></div>
                </div>
                <div id="spo2-box" style="background: rgba(56, 189, 248, 0.2); padding: 10px; border-radius: 12px; border: 1px solid #38bdf8; min-width: 80px;">
                    <div style="font-size: 0.8rem; color: #bae6fd;">SpO2</div>
                    <div style="font-size: 1.5rem; font-weight: bold;" id="act-spo2">--</div>
                    <div style="font-size: 0.7rem;">%</div>
                    <div id="spo2-status" style="font-size: 0.6rem; color: #94a3b8; margin-top: 4px;"></div>
                </div>
            </div>
            
            <!-- REST TIMER OVERLAY -->
            <div id="rest-overlay" class="hidden" style="margin-top: 1rem; padding: 1rem; background: rgba(51, 65, 85, 0.5); border-radius: 12px; border: 1px solid var(--acc);">
                <div class="label" style="color: #fca5a5;">RESTING</div>
                <div class="metric-big" id="rest-timer" style="font-size: 3rem; color: #fca5a5;">15</div>
                <div class="label">SECONDS</div>
            </div>

            <!-- CONTROLS -->
            <div style="display: flex; gap: 10px; margin-top: 1.5rem;">
                <button class="btn" id="btn-pause" onclick="cmd('pause')" style="flex:1; background:#f59e0b">Pause</button>
                <button class="btn" onclick="cmd('reset')" style="flex:1; background:#64748b">Reset</button>
            </div>
            
            <button class="btn" onclick="stopSession()" style="background:#ef4444; margin-top: 1rem;">Stop Session</button>
        </div>

        <!-- PAGE 5: SUMMARY -->
        <div id="p-summary" class="hidden">
            <h1>Session Done!</h1>
            <div style="font-size: 4rem;">🎉</div>
            <div class="feedback-box" style="margin: 2rem 0; color: white;">
                <div id="sum-ex" style="font-size: 1.2rem; color: var(--acc);"></div>
                <div id="sum-sets"></div>
                <!-- <div id="sum-reps"></div> -->
            </div>
            <button class="btn btn-primary" onclick="nav('p-welcome')">Home</button>
        </div>

        <!-- PAGE 6: HISTORY -->
        <div id="p-history" class="hidden">
            <h1>History</h1>
            <div style="overflow-y: auto; max-height: 280px;">
                <table class="history-table">
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Ex</th>
                            <th>Sets</th>
                            <th>Total</th>
                            <th>HR/SpO2</th>
                        </tr>
                    </thead>
                    <tbody id="history-list">
                        <!-- JS will populate -->
                    </tbody>
                </table>
            </div>
            <!-- Pagination Controls -->
            <div id="pagination-controls" style="display:flex; align-items:center; justify-content:center; gap:10px; margin-top:0.8rem;">
                <button class="btn" id="btn-prev-page" style="flex:0; width:auto; padding:0.5rem 1rem; margin:0; background:#334155;" onclick="prevPage()">◀</button>
                <span id="page-indicator" style="color:#94a3b8; font-size:0.9rem;">1 / 1</span>
                <button class="btn" id="btn-next-page" style="flex:0; width:auto; padding:0.5rem 1rem; margin:0; background:#334155;" onclick="nextPage()">▶</button>
            </div>
            <button class="btn" onclick="nav('p-welcome')" style="margin-top:0.5rem">Back</button>
        </div>

    </div>

    <script>
        // Debug: Log that script loaded
        console.log('Posture AI UI Script Loaded');
        
        // STATE
        let config = { exercise: '', reps: 10, sets: 1 };
        // [FIX] Derive Python server from ESP32 IP (gateway is typically x.x.x.1)
        const ESP_HOST = window.location.hostname;
        const PY_SERVER = "http://" + ESP_HOST.split('.').slice(0, 3).join('.') + ".1:5000";
        console.log('Python Server:', PY_SERVER);
        let isPaused = false;
        
        // Ensure buttons are clickable on page load
        document.addEventListener('DOMContentLoaded', function() {
            console.log('DOM Content Loaded');
            
            // Add event listeners using IDs (more reliable than onclick)
            const startBtn = document.getElementById('btn-start-session');
            const historyBtn = document.getElementById('btn-history');
            
            if (startBtn) {
                console.log('Start button found, adding event listener');
                startBtn.addEventListener('click', function(e) {
                    e.preventDefault();
                    e.stopPropagation();
                    // Prevent multiple rapid clicks
                    if (this.disabled) return;
                    this.disabled = true;
                    console.log('Start Session clicked');
                    nav('p-exercise');
                    // Re-enable after a short delay
                    setTimeout(() => { this.disabled = false; }, 500);
                });
            } else {
                console.error('Start button not found!');
            }
            
            if (historyBtn) {
                console.log('History button found, adding event listener');
                historyBtn.addEventListener('click', function(e) {
                    e.preventDefault();
                    e.stopPropagation();
                    // Prevent multiple rapid clicks
                    if (this.disabled) {
                        console.log('History button disabled, ignoring click');
                        return;
                    }
                    this.disabled = true;
                    console.log('History clicked - loading history...');
                    try {
                        loadHistory();
                    } catch(err) {
                        console.error('Error in loadHistory:', err);
                        alert('Error loading history: ' + err.message);
                    }
                    // Re-enable after a delay
                    setTimeout(() => { 
                        this.disabled = false;
                        console.log('History button re-enabled');
                    }, 2000); // Increased delay to 2 seconds
                });
            } else {
                console.error('History button not found!');
            }
        });
        
        // TIMER STATE (synced from Python)
        let isResting = false;
        let waitingForNextSet = false;

        // LAST VALID SENSOR VALUES (for logging at session end)
        let lastValidHR = 0;
        let lastValidSpO2 = 0;

        // NAVIGATION
        function nav(id) {
            try {
                console.log('Navigating to:', id);
                // Hide all pages
                document.querySelectorAll('.app-container > div').forEach(d => d.classList.add('hidden'));
                // Show target page
                const target = document.getElementById(id);
                if (target) {
                    target.classList.remove('hidden');
                    console.log('✅ Successfully navigated to:', id);
                } else {
                    console.error('❌ Page not found:', id);
                    alert('Page not found: ' + id);
                }
            } catch(e) {
                console.error('Navigation error:', e);
                alert('Navigation error: ' + e.message);
            }
        }

        function selectEx(type) {
            // [NEW] Only allow bicep_curl for now (other exercises not yet implemented)
            // Double-check even if button is disabled (defense in depth)
            if (type !== 'bicep_curl') {
                alert("⚠️ Only Bicep Curl is available.\n\nOther exercises (Squat, Shoulder Press) are not yet implemented.\nPlease select Bicep Curl.");
                return;
            }
            config.exercise = type;
            document.getElementById('conf-title').innerText = type.replace('_', ' ').toUpperCase();
            nav('p-config');
        }

        // API CALLS
        function startSession() {
            try {
                // Basic validation
                if(!config.exercise) {
                    alert("Please select an exercise first.");
                    return;
                }

                // [NEW] Validate exercise type - only bicep_curl is supported
                if(config.exercise !== 'bicep_curl') {
                    alert("⚠️ Only Bicep Curl is currently supported.\n\nOther exercises are not yet implemented.\nPlease select Bicep Curl from the exercise menu.");
                    nav('p-exercise');
                    return;
                }

                config.reps = Number(document.getElementById('inp-reps').value || 10);
                config.sets = Number(document.getElementById('inp-sets').value || 1);

                document.getElementById('act-feed').innerText = "Starting Python AI...";
                document.getElementById('act-reps').innerText = "0";
                document.getElementById('act-set').innerText = "SET 1 / " + config.sets;
                document.getElementById('rest-overlay').classList.add('hidden');

                // Reset Timer State
                isResting = false;
                waitingForNextSet = false;
                sessionFinishHandled = false; // [FIX] Allow new session completion to trigger

                nav('p-active');

                fetch(PY_SERVER + '/start_session', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(config)
                })
                .then(r => r.json().catch(() => ({})))
                .then(data => {
                    if(data.status && data.status !== "success") {
                        throw new Error(data.message || "Failed to start session");
                    }
                })
                .catch(err => {
                    alert("Cannot start session. Check Python server is running at:\n" + PY_SERVER + "\n\nError: " + (err && err.message ? err.message : err));
                    nav('p-config');
                });
            } catch(e) {
                alert("UI Error: " + e);
                nav('p-config');
            }
        }

        function stopSession(goHome = true) {
            fetch(PY_SERVER + '/stop_session', { method: 'POST' });
            isResting = false;
            waitingForNextSet = false;
            if(goHome) nav('p-welcome');
        }

        function cmd(action) {
            fetch('/cmd?action=' + action).then(() => {
                if(action === 'pause') {
                    isPaused = !isPaused;
                    document.getElementById('btn-pause').innerText = isPaused ? "Resume" : "Pause";
                }
            });
        }
        
        // [UPDATED] Use synced timer from Python via ESP32
        function updateRestDisplay(remaining) {
            if(remaining > 0) {
                isResting = true;
                document.getElementById('rest-timer').innerText = remaining;
                document.getElementById('rest-overlay').classList.remove('hidden');
            } else if(isResting && remaining <= 0) {
                // Timer just hit 0 - trigger next set
                isResting = false;
                waitingForNextSet = true;
                document.getElementById('rest-overlay').classList.add('hidden');
            }
        }

        // Prevent multiple simultaneous history loads
        let isLoadingHistory = false;
        
        // PAGINATION STATE
        let allHistoryData = [];
        let currentPage = 1;
        const ITEMS_PER_PAGE = 5;
        
        function loadHistory() {
            if (isLoadingHistory) {
                console.log('History already loading, skipping...');
                return;
            }
            
            try {
                isLoadingHistory = true;
                console.log('Loading history...');
                
                // Navigate to history page first (even if fetch fails, user can see the page)
                nav('p-history');
                
                // Get history list element
                const list = document.getElementById('history-list');
                if (!list) {
                    console.error('History list element not found');
                    isLoadingHistory = false;
                    return;
                }
                
                // Show loading state
                list.innerHTML = "<tr><td colspan='5' style='text-align:center; padding:2rem;'>Loading history...</td></tr>";
                
                // Fetch history from Python server
                // Create timeout controller for better browser compatibility
                const controller = new AbortController();
                const timeoutId = setTimeout(() => controller.abort(), 10000); // 10 second timeout
                
                fetch(PY_SERVER + '/history', {
                    method: 'GET',
                    headers: {'Content-Type': 'application/json'},
                    signal: controller.signal
                })
                .then(r => {
                    if (!r.ok) {
                        throw new Error('HTTP ' + r.status + ' - Server error');
                    }
                    return r.json();
                })
                .then(data => {
                    clearTimeout(timeoutId); // Clear timeout on success
                    console.log('History data received:', data);
                    
                    if (Array.isArray(data) && data.length > 0) {
                        // Sort by date descending (newest first)
                        allHistoryData = data.sort((a, b) => {
                            const dateA = new Date(a.date || '1970-01-01');
                            const dateB = new Date(b.date || '1970-01-01');
                            return dateB - dateA; // Descending order
                        });
                        currentPage = 1;
                        renderHistoryPage();
                    } else if (Array.isArray(data) && data.length === 0) {
                        allHistoryData = [];
                        list.innerHTML = "<tr><td colspan='5' style='text-align:center; padding:2rem; color:#94a3b8;'>No history yet. Complete a session to see it here!</td></tr>";
                        updatePaginationControls();
                    } else {
                        list.innerHTML = "<tr><td colspan='5' style='text-align:center; padding:2rem; color:#ef4444;'>Error: Invalid data format</td></tr>";
                    }
                })
                .catch(err => {
                    clearTimeout(timeoutId); // Clear timeout on error
                    console.error('History load error:', err);
                    if (list) {
                        let errorMsg = 'Error loading history';
                        if (err.name === 'AbortError' || err.message.includes('aborted') || err.message.includes('timeout')) {
                            errorMsg = 'Request timeout - Python server may be offline. Check: ' + PY_SERVER;
                        } else if (err.message.includes('Failed to fetch') || err.message.includes('NetworkError')) {
                            errorMsg = 'Cannot connect to Python server at ' + PY_SERVER + '. Make sure Python server is running.';
                        } else {
                            errorMsg = 'Error: ' + (err.message || err);
                        }
                        list.innerHTML = "<tr><td colspan='5' style='text-align:center; padding:2rem; color:#ef4444;'>" + errorMsg + "</td></tr>";
                    }
                })
                .finally(() => {
                    isLoadingHistory = false;
                    console.log('History load complete');
                });
            } catch(e) {
                console.error('loadHistory error:', e);
                const list = document.getElementById('history-list');
                if (list) {
                    list.innerHTML = "<tr><td colspan='5' style='text-align:center; padding:2rem; color:#ef4444;'>Error: " + (e.message || e) + "</td></tr>";
                }
                isLoadingHistory = false;
            }
        }
        
        function renderHistoryPage() {
            const list = document.getElementById('history-list');
            if (!list) return;
            
            const totalPages = Math.ceil(allHistoryData.length / ITEMS_PER_PAGE);
            const startIdx = (currentPage - 1) * ITEMS_PER_PAGE;
            const endIdx = startIdx + ITEMS_PER_PAGE;
            const pageData = allHistoryData.slice(startIdx, endIdx);
            
            list.innerHTML = "";
            pageData.forEach(item => {
                const row = `<tr>
                    <td>
                        <div style="font-weight:bold">${item.date ? item.date.split(' ')[0] : 'N/A'}</div>
                        <div class="history-date">${item.date && item.date.split(' ')[1] ? item.date.split(' ')[1].substring(0,5) : ''}</div>
                    </td>
                    <td>${item.exercise ? item.exercise.substring(0,3).toUpperCase() : 'N/A'}</td>
                    <td>${item.sets || 0} x ${item.reps_per_set || 0}</td>
                    <td style="font-weight:bold; color:var(--acc)">${item.total_reps || 0}</td>
                    <td style="font-size:0.75rem">
                        <div>❤️ ${item.avg_hr || '--'}</div>
                        <div style="color:#38bdf8">💧 ${item.avg_spo2 || '--'}%</div>
                    </td>
                </tr>`;
                list.innerHTML += row;
            });
            
            updatePaginationControls();
        }
        
        function updatePaginationControls() {
            const totalPages = Math.max(1, Math.ceil(allHistoryData.length / ITEMS_PER_PAGE));
            document.getElementById('page-indicator').innerText = currentPage + ' / ' + totalPages;
            document.getElementById('btn-prev-page').disabled = (currentPage <= 1);
            document.getElementById('btn-next-page').disabled = (currentPage >= totalPages);
            document.getElementById('btn-prev-page').style.opacity = (currentPage <= 1) ? '0.5' : '1';
            document.getElementById('btn-next-page').style.opacity = (currentPage >= totalPages) ? '0.5' : '1';
        }
        
        function prevPage() {
            if (currentPage > 1) {
                currentPage--;
                renderHistoryPage();
            }
        }
        
        function nextPage() {
            const totalPages = Math.ceil(allHistoryData.length / ITEMS_PER_PAGE);
            if (currentPage < totalPages) {
                currentPage++;
                renderHistoryPage();
            }
        }

        // POLLING LOOP
        let sessionFinishHandled = false;
        setInterval(() => {
            if(document.getElementById('p-active').classList.contains('hidden')) return;

            fetch('/status?t=' + Date.now())
            .then(r => r.json())
            .then(d => {
                // Update Reps
                document.getElementById('act-reps').innerText = d.reps;
                document.getElementById('act-feed').innerText = d.feedback;
                
                // [NEW] Update Sensor Data with status indicators
                if(d.hr !== undefined) {
                    const hrValue = d.hr > 0 ? d.hr : "--";
                    document.getElementById('act-hr').innerText = hrValue;
                    const hrBox = document.getElementById('hr-box');
                    const hrStatus = document.getElementById('hr-status');
                    
                    if (d.hr > 0) {
                        // Remember last non-zero reading for summary/logging
                        lastValidHR = d.hr;
                        hrBox.style.opacity = "1.0";
                        hrBox.style.borderColor = "#ef4444";
                        hrStatus.innerText = "";
                    } else {
                        hrBox.style.opacity = "0.6";
                        hrBox.style.borderColor = "#64748b";
                        hrStatus.innerText = "Place finger";
                    }
                }
                if(d.spo2 !== undefined) {
                    const spo2Value = d.spo2 > 0 ? d.spo2 : "--";
                    document.getElementById('act-spo2').innerText = spo2Value;
                    const spo2Box = document.getElementById('spo2-box');
                    const spo2Status = document.getElementById('spo2-status');
                    
                    if (d.spo2 > 0) {
                        // Remember last non-zero reading for summary/logging
                        lastValidSpO2 = d.spo2;
                        spo2Box.style.opacity = "1.0";
                        spo2Box.style.borderColor = "#38bdf8";
                        spo2Status.innerText = "";
                    } else {
                        spo2Box.style.opacity = "0.6";
                        spo2Box.style.borderColor = "#64748b";
                        spo2Status.innerText = "Place finger";
                    }
                }
                
                if(d.set) {
                    document.getElementById('act-set').innerText = "SET " + d.set + " / " + config.sets;
                }

                // [UPDATED] Handle Rest Logic with synced timer
                if(d.rest && d.rest_remaining !== undefined) {
                    updateRestDisplay(d.rest_remaining);
                } else if(!d.rest) {
                    waitingForNextSet = false; // Reset lock when rest signal clears
                    isResting = false;
                    document.getElementById('rest-overlay').classList.add('hidden');
                }

                if(d.paused !== undefined) {
                    document.getElementById('btn-pause').innerText = d.paused ? "Resume" : "Pause";
                }

                // Auto-detect finish (run once)
                if(d.session_done && !sessionFinishHandled) {
                    console.log('🎉 Session complete detected! Showing summary...');
                    console.log('Session data:', d);
                    sessionFinishHandled = true;

                    // Populate Summary (use live status if available, fallback to config)
                    const exName = (d.exercise || config.exercise || '').replace('_',' ').toUpperCase();
                    const setsTotal = (d.sets_total !== undefined && d.sets_total > 0) ? d.sets_total : Number(config.sets || 0);
                    const repsPerSet = (d.reps !== undefined && d.reps > 0) ? d.reps : Number(config.reps || 0);
                    
                    // [NEW] Capture final sensor data – prefer last valid non-zero values
                    const finalHR = lastValidHR || d.hr || 0;
                    const finalSpO2 = lastValidSpO2 || d.spo2 || 0;

                    console.log('Summary data:', {exName, setsTotal, repsPerSet, finalHR, finalSpO2});

                    document.getElementById('sum-ex').innerText = exName || "SESSION";
                    document.getElementById('sum-sets').innerText = "SETS: " + setsTotal + " | REPS/SET: " + repsPerSet;

                    // [NEW] Log Session to History DB
                    fetch(PY_SERVER + '/log_session', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({
                            exercise: config.exercise,
                            sets: setsTotal,
                            reps: repsPerSet,
                            total_reps: setsTotal * repsPerSet,
                            avg_hr: finalHR,
                            avg_spo2: finalSpO2
                        })
                    }).catch(err => console.error('Log session error:', err));

                    // Stop Python process but DO NOT navigate away from UI
                    stopSession(false);

                    // Show summary immediately - use setTimeout to ensure DOM is ready
                    // Increased delay slightly to ensure all data is processed
                    setTimeout(() => {
                        try {
                            nav('p-summary');
                            console.log('✅ Navigated to summary page');
                        } catch(err) {
                            console.error('Navigation error:', err);
                            // Retry navigation after a longer delay
                            setTimeout(() => {
                                nav('p-summary');
                                console.log('✅ Navigated to summary page (retry)');
                            }, 500);
                        }
                    }, 200);
                }
            });
        }, 500);

    </script>
</body>
</html>
)rawliteral";

  // [FIX] Prevent browser caching old UI (stale JS can break GO button)
  server.sendHeader("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0");
  server.sendHeader("Pragma", "no-cache");
  server.sendHeader("Expires", "0");
  server.send(200, "text/html", html);
}

// #include <ESP32Servo.h>
// Servo myServo2;
// const int servoPin = 32;

void handlePulse() {
  server.send(200, "text/plain", "OK");
}
void handleDegree() {
  if (!server.hasArg("plain")) {
    server.send(400, "text/plain", "Body not received");
    return;
  }

  String body = server.arg("plain");
  int idx = body.indexOf("\"degree\":");
  if (idx == -1) {
    server.send(400, "text/plain", "Missing degree key");
    return;
  }

  int start = body.indexOf(":", idx) + 1;
  int end = body.indexOf(",", start);
  if (end == -1) end = body.indexOf("}", start);
  String valStr = body.substring(start, end);
  valStr.trim();
  int value = valStr.toInt();
  Serial.printf("[Degree] input value: %d\n", value);

  if (value >= 0 && value <= 180) {
    setServoAngle(value);
    server.send(200, "text/plain", "OK");
  } else {
    server.send(400, "text/plain", "Invalid angle");
  }
}


void handleStatus() {
  // [CRITICAL] Update pulse sensor - called every 500ms by web UI polling
  updatePulse();
  
  // Debug: Log values being sent (every 10th call to avoid spam)
  static int statusCallCount = 0;
  statusCallCount++;
  if (statusCallCount % 10 == 0) {  // Log every 5 seconds (10 calls * 500ms)
    Serial.printf("[Status] Sending HR=%d, SpO2=%d\n", heartRate, spo2);
  }
  
  String json = "{";
  json += "\"reps\":" + String(repCount) + ",";
  json += "\"set\":" + String(currentSet) + ",";
  json += "\"sets_total\":" + String(totalSets) + ",";
  json += "\"exercise\":\"" + currentExercise + "\",";
  json += "\"feedback\":\"" + currentFeedback + "\",";
  json += "\"hr\":" + String(heartRate) + ",";
  json += "\"spo2\":" + String(spo2) + ",";
  json += "\"rest\":" + String(inRestMode ? "true" : "false") + ",";
  json += "\"rest_remaining\":" + String(restTimeRemaining) + ","; // [NEW] Synced timer
  json += "\"session_done\":" + String(sessionDone ? "true" : "false") + ",";
  json += "\"paused\":" + String(isPaused ? "true" : "false") + ",";
  json += "\"postureGood\":" + String(postureGood ? "true" : "false");
  json += "}";
  
  server.send(200, "application/json", json);
}

void handleFeedback() {
  // [CRITICAL] Update pulse sensor immediately - must be called frequently!
  updatePulse();
  
  if (!server.hasArg("plain")) {
    server.send(400, "text/plain", "Body not received");
    return;
  }
  
  String body = server.arg("plain");
  Serial.println("Received: " + body);
  
  // Helper to extract numeric value from JSON
  auto extractInt = [&](String key) -> int {
      int idx = body.indexOf("\"" + key + "\":");
      if (idx != -1) {
          int start = body.indexOf(":", idx) + 1;
          int end = body.indexOf(",", start);
          if (end == -1) end = body.indexOf("}", start);
          if (end != -1) return body.substring(start, end).toInt();
      }
      return -1;
  };

  // Helper to extract boolean
  auto extractBool = [&](String key) -> bool {
      return (body.indexOf("\"" + key + "\":true") != -1 || body.indexOf("\"" + key + "\": true") != -1);
  };

  // Helper to extract string
  auto extractStr = [&](String key) -> String {
      int idx = body.indexOf("\"" + key + "\":");
      if (idx != -1) {
          int start = body.indexOf("\"", idx + key.length() + 2); 
          if (start != -1) {
              int end = body.indexOf("\"", start + 1);
              if (end != -1) return body.substring(start + 1, end);
          }
      }
      return "";
  };
  
  // Use helpers to parse everything
  int r = extractInt("reps");
  if (r != -1) repCount = r;

  int s = extractInt("set");
  if (s != -1) currentSet = s;
  
  int st = extractInt("sets_total");
  if (st != -1) totalSets = st;

  String ex = extractStr("exercise");
  if (ex != "") {
    // [NEW] Validate exercise type - only allow bicep_curl for now
    if (ex == "bicep_curl") {
      currentExercise = ex;
    } else {
      // Block other exercises (squat, shoulder_press, etc.) - not yet implemented
      Serial.printf("[Network] ⚠️ Exercise '%s' not supported - only 'bicep_curl' is available\n", ex.c_str());
      currentExercise = "READY";  // Reset to READY if invalid exercise
      currentFeedback = "Exercise not supported";
      // Don't update currentExercise to invalid value
    }
  }

  String fb = extractStr("feedback");
  if (fb != "") currentFeedback = fb;

  postureGood = extractBool("postureGood");
  inRestMode = extractBool("rest");
  bool newSessionDone = extractBool("session_done");
  if (newSessionDone && !sessionDone) {
    // [NEW] Latch completion time (used for auto-reset in main loop)
    sessionDoneAtMs = millis();
    Serial.println("🎉 SESSION COMPLETE DETECTED!");
    Serial.printf("   Final Reps: %d, Set: %d/%d\n", repCount, currentSet, totalSets);
    // [NEW] Return servo to center position when session completes (IMMEDIATELY)
    Serial.println("[Network] Exercise complete - returning servo to center...");
    returnToCenter();
    // Also reset tracking lock so WS timeout doesn't re-trigger
    lastTrackingMs = 0;
    hadTracking = false;
    // Force update display immediately when completion is detected
    updateDisplay();
    // Also update LED to show completion (green or success color)
    updateLED();
  }
  if (!newSessionDone && sessionDone) {
    // Session was complete but now reset - clear the flag
    sessionDoneAtMs = 0;
    Serial.println("[Network] Session completion flag cleared");
  }
  sessionDone = newSessionDone;
  
  // [NEW] Parse rest timer
  int rt = extractInt("rest_remaining");
  if (rt != -1) restTimeRemaining = rt;
  
  // Tracking (x,w) is now handled ONLY via WebSocket (port 81).
  // /feedback must remain for session state + session_done and must not carry tracking at high frequency.

  updateLED();
  updateDisplay(); 
  
  String response = "{\"status\":\"ok\"";
  if (shouldResetClient) {
      response += ",\"command\":\"reset\"";
      shouldResetClient = false;
  }
  if (shouldNextSet) {
      response += ",\"command\":\"next_set\"";
      shouldNextSet = false;
  }
  if (isPaused) {
      response += ",\"paused\":true";
  } else {
      response += ",\"paused\":false";
  }
  response += "}";
  
  server.send(200, "application/json", response);
}

void handleReset() {
  repCount = 0;
  currentExercise = "READY";
  currentFeedback = "Reset!";
  postureGood = false;
  shouldResetClient = true;
  
  // [NEW] Reset all session state
  sessionDone = false;
  inRestMode = false;
  restTimeRemaining = 0;
  currentSet = 0;
  totalSets = 0;
  isPaused = false;
  
  // [NEW] Reset tracking lock state
  lastTrackingMs = 0;
  hadTracking = false;
  
  updateDisplay();
  setRGB(0, 0);
  
  server.send(200, "text/plain", "Reset OK");
}

void handleRep() {
  repCount++;
  updateDisplay();
  // dfPlayer.play(5); // [NEW] Play rep sound (Hardware Removed)
  server.send(200, "text/plain", "");
}

void handleForm() {
  if (!server.hasArg("plain")) {
    server.send(400, "text/plain", "Body not received");
    return;
  }
  
  String body = server.arg("plain");
  
  // Extract form status
  if (body.indexOf("\"form\":\"good\"") != -1 || body.indexOf("\"form\": \"good\"") != -1) {
    postureGood = true;
  } else if (body.indexOf("\"form\":\"bad\"") != -1 || body.indexOf("\"form\": \"bad\"") != -1) {
    postureGood = false;
  }
  
  updateDisplay();
  updateLED();
  
  String response = "{\"status\":\"ok\"";
  if (shouldResetClient) {
      response += ",\"command\":\"reset\"";
      shouldResetClient = false;
  }
  if (shouldNextSet) {
      response += ",\"command\":\"next_set\"";
      shouldNextSet = false;
  }
  if (isPaused) {
      response += ",\"paused\":true";
  } else {
      response += ",\"paused\":false";
  }
  response += "}";
  
  server.send(200, "application/json", response);
}

void handleCmd() {
  String action = server.arg("action");
  Serial.println("CMD: " + action);
  
  if (action == "reset") {
    handleReset();
    return;
  } else if (action == "pause") {
    isPaused = !isPaused;
  } else if (action == "next_set") {
    shouldNextSet = true; // Signal Python
    inRestMode = false;
  }
  
  server.send(200, "text/plain", "OK");
}

void handleNotFound() {
  server.send(404, "text/plain", "Not Found");
}
