import threading
import queue
import socket
import time
import configparser
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import os

"""
TODO:
    - stream deck button
    - unnötiges löschen
"""

# Load configuration from file
config = configparser.ConfigParser()
config.read("config.ini")

# Server config
host = config.get("Server", "host", fallback="0.0.0.0")
port = config.getint("Server", "port", fallback=4001)
ENABLE_SAVE_MESSAGES = False  # Logging disabled
PROCESS_DELAY_TENTHS = config.getint("Processing", "PROCESS_DELAY_TENTHS", fallback=50)

# vMix config
USE_VMIX = config.getboolean("vMix", "enabled", fallback=False)
VMIX_HOST = config.get("vMix", "host", fallback="localhost")
VMIX_PORT = config.getint("vMix", "port", fallback=8088)
VMIX_INPUT = config.get("vMix", "input", fallback="Scoreboard")

# Graphics folder path
GRAPHICS_FOLDER = config.get("vMix", "graphics_folder", fallback="C:/vMix/graphics/")

FIELD_HOME_SCORE = config.get("vMixFields", "home_score", fallback="TxtHomeScore.Text")
FIELD_AWAY_SCORE = config.get("vMixFields", "away_score", fallback="TxtAwayScore.Text")

# Zeit-Felder
FIELD_MIN_TENS = config.get("vMixFields", "min_tens", fallback="TxtClockTimeM10.Text")
FIELD_MIN_ONES = config.get("vMixFields", "min_ones", fallback="TxtClockTimeM01.Text")
FIELD_COLON    = config.get("vMixFields", "colon", fallback="TxtClockTimeT.Text")
FIELD_SEC_TENS = config.get("vMixFields", "sec_tens", fallback="TxtClockTimeS10.Text")
FIELD_SEC_ONES = config.get("vMixFields", "sec_ones", fallback="TxtClockTimeS01.Text")

# Drittel-Feld
FIELD_PERIOD = config.get("vMixFields", "period", fallback="TxtClockPeriod.Text")

# Heim Strafen
FIELD_HOME_PEN1_M10 = config.get("vMixFields", "home_pen1_m10", fallback="TxtHomePen1M10.Text")
FIELD_HOME_PEN1_M01 = config.get("vMixFields", "home_pen1_m01", fallback="TxtHomePen1M01.Text")
FIELD_HOME_PEN1_COLON = config.get("vMixFields", "home_pen1_colon", fallback="TxtHomePen1T.Text")
FIELD_HOME_PEN1_S10 = config.get("vMixFields", "home_pen1_s10", fallback="TxtHomePen1S10.Text")
FIELD_HOME_PEN1_S01 = config.get("vMixFields", "home_pen1_s01", fallback="TxtHomePen1S01.Text")

FIELD_HOME_PEN2_M10 = config.get("vMixFields", "home_pen2_m10", fallback="TxtHomePen2M10.Text")
FIELD_HOME_PEN2_M01 = config.get("vMixFields", "home_pen2_m01", fallback="TxtHomePen2M01.Text")
FIELD_HOME_PEN2_COLON = config.get("vMixFields", "home_pen2_colon", fallback="TxtHomePen2T.Text")
FIELD_HOME_PEN2_S10 = config.get("vMixFields", "home_pen2_s10", fallback="TxtHomePen2S10.Text")
FIELD_HOME_PEN2_S01 = config.get("vMixFields", "home_pen2_s01", fallback="TxtHomePen2S01.Text")

# Gast Strafen
FIELD_AWAY_PEN1_M10 = config.get("vMixFields", "away_pen1_m10", fallback="TxtAwayPen1M10.Text")
FIELD_AWAY_PEN1_M01 = config.get("vMixFields", "away_pen1_m01", fallback="TxtAwayPen1M01.Text")
FIELD_AWAY_PEN1_COLON = config.get("vMixFields", "away_pen1_colon", fallback="TxtAwayPen1T.Text")
FIELD_AWAY_PEN1_S10 = config.get("vMixFields", "away_pen1_s10", fallback="TxtAwayPen1S10.Text")
FIELD_AWAY_PEN1_S01 = config.get("vMixFields", "away_pen1_s01", fallback="TxtAwayPen1S01.Text")

FIELD_AWAY_PEN2_M10 = config.get("vMixFields", "away_pen2_m10", fallback="TxtAwayPen2M10.Text")
FIELD_AWAY_PEN2_M01 = config.get("vMixFields", "away_pen2_m01", fallback="TxtAwayPen2M01.Text")
FIELD_AWAY_PEN2_COLON = config.get("vMixFields", "away_pen2_colon", fallback="TxtAwayPen2T.Text")
FIELD_AWAY_PEN2_S10 = config.get("vMixFields", "away_pen2_s10", fallback="TxtAwayPen2S10.Text")
FIELD_AWAY_PEN2_S01 = config.get("vMixFields", "away_pen2_s01", fallback="TxtAwayPen2S01.Text")

# CHANGED: Image fields for penalty boxes - using image elements instead of rectangles
FIELD_HOME_PEN1_IMAGE = config.get("vMixFields", "home_pen1_image", fallback="ImgHomePen1")
FIELD_HOME_PEN2_IMAGE = config.get("vMixFields", "home_pen2_image", fallback="ImgHomePen2")
FIELD_AWAY_PEN1_IMAGE = config.get("vMixFields", "away_pen1_image", fallback="ImgAwayPen1")
FIELD_AWAY_PEN2_IMAGE = config.get("vMixFields", "away_pen2_image", fallback="ImgAwayPen2")

# CHANGED: Individual image file paths for each penalty position
HOME_PEN1_ACTIVE = os.path.join(GRAPHICS_FOLDER, "penalty_home1_active")
HOME_PEN1_INACTIVE = os.path.join(GRAPHICS_FOLDER, "penalty_home1_inactive")
HOME_PEN2_ACTIVE = os.path.join(GRAPHICS_FOLDER, "penalty_home2_active")
HOME_PEN2_INACTIVE = os.path.join(GRAPHICS_FOLDER, "penalty_home2_inactive")
AWAY_PEN1_ACTIVE = os.path.join(GRAPHICS_FOLDER, "penalty_away1_active")
AWAY_PEN1_INACTIVE = os.path.join(GRAPHICS_FOLDER, "penalty_away1_inactive")
AWAY_PEN2_ACTIVE = os.path.join(GRAPHICS_FOLDER, "penalty_away2_active")
AWAY_PEN2_INACTIVE = os.path.join(GRAPHICS_FOLDER, "penalty_away2_inactive")

# CHANGED: Global connection state variable to avoid repeated connection tests
VMIX_CONNECTION_STATUS = None
VMIX_LAST_CHECK = 0
VMIX_CHECK_INTERVAL = 30  # Check connection every 30 seconds instead of every request

PENALTY_BG_HOME1 = "penalty-background-home1"
PENALTY_BG_HOME2 = "penalty-background-home2" 
PENALTY_BG_AWAY1 = "penalty-background-away1"
PENALTY_BG_AWAY2 = "penalty-background-away2"

# CHANGED: Create a session with connection pooling for HTTP requests
vmix_session = None

def get_vmix_session():
    """CHANGED: Create and return a session with connection pooling and retry strategy"""
    global vmix_session
    if vmix_session is None:
        vmix_session = requests.Session()
        # Add retry strategy for temporary failures
        retry_strategy = Retry(
            total=2,  # Maximum 2 retries
            backoff_factor=0.5,  # Wait 0.5, 1.0 seconds between retries
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=5,  # Keep 5 connections open
            pool_maxsize=10      # Maximum 10 connections in pool
        )
        vmix_session.mount("http://", adapter)
        vmix_session.mount("https://", adapter)
    return vmix_session

def check_vmix_connection():
    """CHANGED: Check vMix connection with caching to avoid repeated tests"""
    global VMIX_CONNECTION_STATUS, VMIX_LAST_CHECK
    
    current_time = time.time()
    # Only check connection every 30 seconds, not for every request
    if VMIX_CONNECTION_STATUS is None or (current_time - VMIX_LAST_CHECK) > VMIX_CHECK_INTERVAL:
        VMIX_LAST_CHECK = current_time
        try:
            session = get_vmix_session()
            test_response = session.get(f"http://{VMIX_HOST}:{VMIX_PORT}/api/", timeout=1.0)
            VMIX_CONNECTION_STATUS = test_response.status_code == 200
            if not VMIX_CONNECTION_STATUS:
                print(f"[vMix] Connection test failed: HTTP {test_response.status_code}")
        except requests.RequestException as e:
            VMIX_CONNECTION_STATUS = False
            print(f"[vMix] Connection test failed: {e}")
    
    return VMIX_CONNECTION_STATUS

# Global game state
status = {
    "score": {"home": 0, "guest": 0},
    "MatchClock": {"time": "00:00", "period": 0},
    "Penalties": {
        "HomeTeam": {
            "Player1": {"HPP1-active": 0, "HPP1-Time": "00:00"},
            "Player2": {"HPP2-active": 0, "HPP2-Time": "00:00"}
        },
        "GuestTeam": {
            "Player1": {"GPP1-active": 0, "GPP1-Time": "00:00"},
            "Player2": {"GPP2-active": 0, "GPP2-Time": "00:00"}
        }
    }
}

message_queue = queue.PriorityQueue()

if PROCESS_DELAY_TENTHS < 1:
    PROCESS_DELAY_TENTHS = 1

# === vMix API Updater ===
def update_vmix_field(field_name, value):
    """CHANGED: Optimized version with connection caching and batching support"""
    if not USE_VMIX:
        return  # vMix deaktiviert, nichts tun

    # Use cached connection status instead of testing every time
    if not check_vmix_connection():
        return

    try:
        function = "SetText"

        # SetColor verwenden, wenn es sich um ein Shape oder farbänderbares Element handelt
        if "FillColor" in field_name or "Fill" in field_name:
            function = "SetColor"

        # CHANGED: Use the pooled session instead of creating new connection
        session = get_vmix_session()
        response = session.get(
            f"http://{VMIX_HOST}:{VMIX_PORT}/api/",
            params={
                "Function": function,
                "Input": VMIX_INPUT,
                "SelectedName": field_name,
                "Value": value
            },
            timeout=0.5  # CHANGED: Slightly increased timeout for reliability
        )

        if response.status_code != 200:
            print(f"[vMix] Fehler bei {field_name}: HTTP {response.status_code}")
            # CHANGED: Mark connection as failed for next check
            global VMIX_CONNECTION_STATUS
            VMIX_CONNECTION_STATUS = False
    except Exception as e:
        print(f"[vMix] Fehler: {e}")
        # CHANGED: Mark connection as failed for next check
        VMIX_CONNECTION_STATUS = False

# CHANGED: Batch update function to handle SetText and SetImage functions
def update_vmix_fields_batch(field_updates):
    """UPDATED: Handle SetText and SetImage functions for batch updates"""
    if not USE_VMIX or not field_updates:
        return

    if not check_vmix_connection():
        return

    try:
        session = get_vmix_session()
        successful_updates = 0
        
        for field_name, value in field_updates.items():
            # Determine function based on field type
            function = "SetText"
            
            # CHANGED: Image fields use SetImage
            if field_name in [FIELD_HOME_PEN1_IMAGE, FIELD_HOME_PEN2_IMAGE, 
                            FIELD_AWAY_PEN1_IMAGE, FIELD_AWAY_PEN2_IMAGE]:
                function = "SetImage"
                print(f"[IMAGE] Switching {field_name} to: {os.path.basename(value)}")
            # Handle color fields if any remain (for other elements)
            elif "FillColor" in field_name or "Color" in field_name:
                function = "SetColor"
            
            response = session.get(
                f"http://{VMIX_HOST}:{VMIX_PORT}/api/",
                params={
                    "Function": function,
                    "Input": VMIX_INPUT,
                    "SelectedName": field_name,
                    "Value": value
                },
                timeout=0.5
            )
            
            if response.status_code == 200:
                successful_updates += 1
            else:
                print(f"[vMix] Fehler bei {field_name} ({function}): HTTP {response.status_code}")
        
        # CHANGED: Only show batch update message for large batches
        if len(field_updates) > 5:
            print(f"[vMix] Batch update: {successful_updates}/{len(field_updates)} fields updated")
            
    except Exception as e:
        print(f"[vMix] Batch update error: {e}")
        VMIX_CONNECTION_STATUS = False

def update_vmix_clock_and_score(time_str, period, home_score, guest_score):
    """CHANGED: Now uses batch updates for better performance"""
    try:
        # Zerlege Zeit in einzelne Ziffern
        minutes, seconds = time_str.split(":")
        min_tens = minutes[0]
        min_ones = minutes[1]
        sec_tens = seconds[0]
        sec_ones = seconds[1]

        # CHANGED: Collect all updates in a dictionary for batch processing
        field_updates = {
            # Uhrzeit-Felder
            FIELD_MIN_TENS: min_tens,
            FIELD_MIN_ONES: min_ones,
            FIELD_COLON: ":",
            FIELD_SEC_TENS: sec_tens,
            FIELD_SEC_ONES: sec_ones,
            
            # Score Felder
            FIELD_HOME_SCORE: str(home_score),
            FIELD_AWAY_SCORE: str(guest_score),
            
            # Drittel Feld
            FIELD_PERIOD: str(period)
        }
        
        # CHANGED: Use batch update instead of individual calls
        update_vmix_fields_batch(field_updates)

    except Exception as e:
        print("[vMix] Fehler beim Update der Felder:", e)

# CHANGED: Completely rewritten penalty function using individual image switching
def update_vmix_penalties():
    """CHANGED: Optimized to use batch updates and now includes penalty background updates"""
    try:
        def prepare_penalty_updates(active, time_str, m10, m01, colon, s10, s01, image_field, active_image, inactive_image):
            """Prepare updates for penalty time display and individual image switching"""
            updates = {}
            if active and time_str and ":" in time_str:
                minutes, seconds = time_str.split(":")
                updates[m10] = minutes[0]
                updates[m01] = minutes[1]
                updates[colon] = ":"
                updates[s10] = seconds[0]
                updates[s01] = seconds[1]
                # CHANGED: Show yellow box using specific active image
                updates[image_field] = active_image
            else:
                # Clear time display
                updates[m10] = ""
                updates[m01] = ""
                updates[colon] = ""
                updates[s10] = ""
                updates[s01] = ""
                # CHANGED: Hide box using specific inactive image
                updates[image_field] = inactive_image
            return updates

        # NEW: Function to update penalty backgrounds
        def update_penalty_background(active, data_source_name):
            """NEW: Update penalty background active/inactive state"""
            if not USE_VMIX:
                return
                
            # Row 0 = inactive, Row 1 = active
            row_to_select = 1 if active else 0
            
            try:
                session = get_vmix_session()
                response = session.get(
                    f"http://{VMIX_HOST}:{VMIX_PORT}/api/",
                    params={
                        "Function": "DataSourceSelectRow",
                        "Value": f"{data_source_name},,{row_to_select}"
                    },
                    timeout=0.5
                )
                if response.status_code != 200:
                    print(f"[vMix] Fehler bei Background {data_source_name}: HTTP {response.status_code}")
            except Exception as e:
                print(f"[vMix] Fehler bei Background Update {data_source_name}: {e}")

        # CHANGED: Collect all penalty updates in one dictionary
        all_updates = {}
        home_p1 = status["Penalties"]["HomeTeam"]["Player1"]
        home_p2 = status["Penalties"]["HomeTeam"]["Player2"]
        guest_p1 = status["Penalties"]["GuestTeam"]["Player1"]
        guest_p2 = status["Penalties"]["GuestTeam"]["Player2"]

        # CHANGED: Use individual images for each penalty box
        all_updates.update(prepare_penalty_updates(
            home_p1["HPP1-active"], home_p1["HPP1-Time"],
            FIELD_HOME_PEN1_M10, FIELD_HOME_PEN1_M01, FIELD_HOME_PEN1_COLON,
            FIELD_HOME_PEN1_S10, FIELD_HOME_PEN1_S01, FIELD_HOME_PEN1_FILL
        ))
        
        all_updates.update(prepare_penalty_updates(
            home_p2["HPP2-active"], home_p2["HPP2-Time"],
            FIELD_HOME_PEN2_M10, FIELD_HOME_PEN2_M01, FIELD_HOME_PEN2_COLON,
            FIELD_HOME_PEN2_S10, FIELD_HOME_PEN2_S01, FIELD_HOME_PEN2_FILL
        ))

        all_updates.update(prepare_penalty_updates(
            guest_p1["GPP1-active"], guest_p1["GPP1-Time"],
            FIELD_AWAY_PEN1_M10, FIELD_AWAY_PEN1_M01, FIELD_AWAY_PEN1_COLON,
            FIELD_AWAY_PEN1_S10, FIELD_AWAY_PEN1_S01, FIELD_AWAY_PEN1_FILL
        ))
        
        all_updates.update(prepare_penalty_updates(
            guest_p2["GPP2-active"], guest_p2["GPP2-Time"],
            FIELD_AWAY_PEN2_M10, FIELD_AWAY_PEN2_M01, FIELD_AWAY_PEN2_COLON,
            FIELD_AWAY_PEN2_S10, FIELD_AWAY_PEN2_S01, FIELD_AWAY_PEN2_FILL
        ))

        # CHANGED: Send all updates in one batch
        update_vmix_fields_batch(all_updates)
        
        # NEW: Update penalty backgrounds based on active status
        # Update home penalty backgrounds
        update_penalty_background(home_p1["HPP1-active"], PENALTY_BG_HOME1)
        update_penalty_background(home_p2["HPP2-active"], PENALTY_BG_HOME2)
        
        # Update away penalty backgrounds  
        update_penalty_background(guest_p1["GPP1-active"], PENALTY_BG_AWAY1)
        update_penalty_background(guest_p2["GPP2-active"], PENALTY_BG_AWAY2)

    except Exception as e:
        print("[vMix] Fehler beim Update der Strafen:", e)

# === Utility ===
def calculate_lrc(frame):
    lrc = 0
    for byte in frame[1:]:
        lrc ^= byte
    lrc &= 0x7F
    if lrc < 32:
        lrc += 0x20
    return lrc

def validate_lrc(frame):
    if len(frame) < 3:
        return False
    calculated = calculate_lrc(frame[:-1])
    received = frame[-1]
    return calculated == received

def interpret_byte(byte):
    return 0 if byte == 0x20 else int(chr(byte)) if chr(byte).isdigit() else chr(byte)

def determine_penalty_code(value):
    return 0 if value <= 128 else 1

def process_data(data):
    messages = []
    current_message = []
    collecting = False

    for i, byte in enumerate(data):
        if byte == 0x01 and not collecting:
            collecting = True
            current_message = [byte]
        elif collecting:
            current_message.append(byte)
            if byte == 0x03 and i + 1 < len(data):
                current_message.append(data[i + 1])
                messages.append(current_message)
                collecting = False
    return messages

def process_message_by_type(message):
    global status

    if not validate_lrc(message):
        print("LRC validation failed:", [f"{byte:02X}" for byte in message])
        return None

    msg_type = (message[4], message[5])

    if msg_type == (0x31, 0x31):  # Zeit und Tore
        mins = interpret_byte(message[8]) * 10 + interpret_byte(message[9])
        secs = interpret_byte(message[10]) * 10 + interpret_byte(message[11])

        scorehome = interpret_byte(message[12]) * 100 + interpret_byte(message[13]) * 10 + interpret_byte(message[14])
        scoreguest = interpret_byte(message[15]) * 100 + interpret_byte(message[16]) * 10 + interpret_byte(message[17])
        period = interpret_byte(message[18]) if message[18] != 0x20 else 0

        status["score"]["home"] = scorehome
        status["score"]["guest"] = scoreguest
        status["MatchClock"]["time"] = f"{mins:02}:{secs:02}"
        status["MatchClock"]["period"] = period

        if USE_VMIX:
            update_vmix_clock_and_score(
                status["MatchClock"]["time"],
                status["MatchClock"]["period"],
                status["score"]["home"],
                status["score"]["guest"]
            )
            # CHANGED: Update penalties using individual image switching
            update_vmix_penalties()

        return f"[Scorepad] ⏱ {status['MatchClock']['time']} | 🏒 Drittel {period} | 🏠 {scorehome} : {scoreguest}"

    elif msg_type == (0x31, 0x32):  # Message 12 (Home penalties)
        h1_code = determine_penalty_code(ord(interpret_byte(message[7])))
        h1_time = f"{interpret_byte(message[8]):02}:{interpret_byte(message[9]) * 10 + interpret_byte(message[10]):02}"

        h2_code = determine_penalty_code(ord(interpret_byte(message[11])))
        h2_time = f"{interpret_byte(message[12]):02}:{interpret_byte(message[13]) * 10 + interpret_byte(message[14]):02}"

        status["Penalties"]["HomeTeam"]["Player1"] = {"HPP1-active": h1_code, "HPP1-Time": h1_time}
        status["Penalties"]["HomeTeam"]["Player2"] = {"HPP2-active": h2_code, "HPP2-Time": h2_time}
        
        # CHANGED: Use individual image switching for penalty updates
        update_vmix_penalties()
        return "Updated Home Penalties"

    elif msg_type == (0x31, 0x33):  # Message 13 (Guest penalties)
        g1_code = determine_penalty_code(ord(interpret_byte(message[7])))
        g1_time = f"{interpret_byte(message[8]):02}:{interpret_byte(message[9]) * 10 + interpret_byte(message[10]):02}"

        g2_code = determine_penalty_code(ord(interpret_byte(message[11])))
        g2_time = f"{interpret_byte(message[12]):02}:{interpret_byte(message[13]) * 10 + interpret_byte(message[14]):02}"

        status["Penalties"]["GuestTeam"]["Player1"] = {"GPP1-active": g1_code, "GPP1-Time": g1_time}
        status["Penalties"]["GuestTeam"]["Player2"] = {"GPP2-active": g2_code, "GPP2-Time": g2_time}
        
        # CHANGED: Use individual image switching for penalty updates
        update_vmix_penalties()
        return "Updated Guest Penalties"

    return None

# === Threads ===
def message_receiver(server_socket):
    print(f"Listening for TCP connections on {host}:{port}...")

    while True:
        client_socket, addr = server_socket.accept()
        print(f"Connection from {addr}")
        with client_socket:
            data = client_socket.recv(1024)
            while data:
                messages = process_data(data)
                for message in messages:
                    delivery_time = time.time()
                    message_queue.put((delivery_time, message))
                data = client_socket.recv(1024)

def message_processor():
    while True:
        try:
            _, message = message_queue.get(timeout=1)
            result = process_message_by_type(message)
            if result:
                print(result)
        except queue.Empty:
            continue

# === Main ===
def start_tcp_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((host, port))
    server_socket.listen(1)

    # CHANGED: Check if all individual image files exist at startup
    if USE_VMIX:
        print(f"[GRAPHICS] Looking for penalty images in: {GRAPHICS_FOLDER}")
        penalty_images = [
            ("Home Penalty 1 Active", HOME_PEN1_ACTIVE),
            ("Home Penalty 1 Inactive", HOME_PEN1_INACTIVE),
            ("Home Penalty 2 Active", HOME_PEN2_ACTIVE),
            ("Home Penalty 2 Inactive", HOME_PEN2_INACTIVE),
            ("Away Penalty 1 Active", AWAY_PEN1_ACTIVE),
            ("Away Penalty 1 Inactive", AWAY_PEN1_INACTIVE),
            ("Away Penalty 2 Active", AWAY_PEN2_ACTIVE),
            ("Away Penalty 2 Inactive", AWAY_PEN2_INACTIVE)
        ]
        
        for name, path in penalty_images:
            if os.path.exists(path):
                print(f"[GRAPHICS] ✓ {name}: {os.path.basename(path)}")
            else:
                print(f"[GRAPHICS] ✗ {name}: MISSING - {os.path.basename(path)}")

    threading.Thread(target=message_receiver, args=(server_socket,), daemon=True).start()
    threading.Thread(target=message_processor, daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Shutting down server...")
        # CHANGED: Clean up the session when shutting down
        if vmix_session:
            vmix_session.close()
        server_socket.close()

if __name__ == "__main__":
    # Print welcome message
    print("=" * 60)
    print("BODET Network Interface - Running")
    print("=" * 60)
    print(f"Server: {host}:{port}")
    print(f"vMix: {'Enabled' if USE_VMIX else 'Disabled'}")
    if USE_VMIX:
        print(f"vMix Target: {VMIX_HOST}:{VMIX_PORT} - Input: {VMIX_INPUT}")
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    start_tcp_server()