import os
import json
import time
import requests
from datetime import datetime

from paho.mqtt import client as mqtt

# ==========
# CONFIG ENV
# ==========
# --- TTS MQTT ---
TTS_CLUSTER = "eu1.cloud.thethings.network"
APP_ID = "testlrwan-ddlz"
API_KEY = "NNSXS.OTWNJNQJNZJDNQ67Q43ZS5SNXNEA4JB5OUUOCCQ.67PBUDTEGTQLRRHK4P5WVYEFC2IN3SIDH2RQHRVKHHXQR42TNRAQ"

TOPIC = f"v3/{APP_ID}@ttn/devices/+/up"

# --- InfluxDB ---
INFLUX_URL = "https://eu-central-1-1.aws.cloud2.influxdata.com"
INFLUX_ORG = "IOT-PROJECT"
INFLUX_BUCKET = "IOT"
INFLUX_TOKEN = "8K4HGjKzfKU422gwUluQTgQ7zLgPwalaxohkYJfbRPmXz0VgEmwIoIRvg_F0HVAm8DMubiB3qRfc40W2wkXbzg=="

if not APP_ID or not API_KEY:
    raise SystemExit("❌ Mets TTS_APP_ID et TTS_API_KEY en variables d'environnement.")
if not INFLUX_ORG or not INFLUX_TOKEN:
    raise SystemExit("❌ Mets INFLUX_ORG et INFLUX_TOKEN en variables d'environnement.")

TOPIC = f"v3/{APP_ID}@ttn/devices/+/up"


# ==========
# HELPERS
# ==========
def iso_to_ns(iso_str: str) -> int:
    # "2026-01-21T13:31:21.901394309Z" -> ns
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    return int(dt.timestamp() * 1_000_000_000)

def esc_tag(s: str) -> str:
    return str(s).replace(" ", r"\ ").replace(",", r"\,").replace("=", r"\=")

def fmt_field(k: str, v):
    if isinstance(v, int) and not isinstance(v, bool):
        return f"{k}={v}i"
    if isinstance(v, float):
        return f"{k}={v}"
    # fallback string (normalement on n’en aura pas ici)
    s = str(v).replace("\\", "\\\\").replace('"', '\\"')
    return f'{k}="{s}"'

def to_float(x):
    try:
        return float(str(x).replace(",", "."))
    except:
        return None

def to_int(x):
    try:
        return int(float(str(x).replace(",", ".")))
    except:
        return None

def build_line(measurement: str, tags: dict, fields: dict, ts_ns: int) -> str:
    tagset = ",".join([f"{k}={esc_tag(v)}" for k, v in tags.items() if v is not None])
    fieldset = ",".join([fmt_field(k, v) for k, v in fields.items() if v is not None])
    if not fieldset:
        return ""
    return f"{measurement},{tagset} {fieldset} {ts_ns}"

def write_influx(line: str):
    if not line:
        return

    r = requests.post(
        f"{INFLUX_URL}/api/v2/write",
        params={"org": INFLUX_ORG, "bucket": INFLUX_BUCKET, "precision": "ns"},
        headers={
            "Authorization": f"Token {INFLUX_TOKEN}",
            "Content-Type": "text/plain; charset=utf-8",
        },
        data=line.encode("utf-8"),
        timeout=10,
    )
    if r.status_code >= 300:
        print("❌ Influx error:", r.status_code, r.text)
    else:
        print("✅ Influx write OK")


# ==========
# MQTT v2
# ==========
def on_connect(client, userdata, flags, reason_code, properties=None):
    print(f"✅ Connected rc={reason_code}. Subscribing {TOPIC}")
    client.subscribe(TOPIC, qos=0)

def on_message(client, userdata, msg):
    payload = json.loads(msg.payload.decode("utf-8", errors="replace"))

    device_id = payload["end_device_ids"]["device_id"]
    app_id = payload["end_device_ids"]["application_ids"]["application_id"]
    dev_eui = payload["end_device_ids"].get("dev_eui")

    received_at = payload.get("received_at")
    ts_ns = iso_to_ns(received_at) if received_at else int(time.time() * 1_000_000_000)

    decoded = (payload.get("uplink_message", {}) or {}).get("decoded_payload", {}) or {}

    # ✅ Données utiles uniquement (selon ton explication)
    body_temp_c = to_float(decoded.get("temperature_1"))      # température corporelle
    heart_rate_bpm = to_int(decoded.get("analog_in_2"))       # fréquence cardiaque

    # Si rien d’utile, on ignore
    if body_temp_c is None and heart_rate_bpm is None:
        print(f"ℹ️ No useful fields in uplink from {device_id}. decoded_payload={decoded}")
        return

    tags = {
        "device_id": device_id,
        "app_id": app_id,
        # dev_eui optionnel (tu peux le retirer si tu veux encore plus minimal)
        "dev_eui": dev_eui,
    }

    fields = {
        "body_temp_c": body_temp_c,
        "heart_rate_bpm": heart_rate_bpm,
    }

    line = build_line("body", tags, fields, ts_ns)
    print(f"📩 {device_id} temp={body_temp_c}°C hr={heart_rate_bpm} bpm")
    print("LINE:", line)

    write_influx(line)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(APP_ID, API_KEY)
client.tls_set()

client.on_connect = on_connect
client.on_message = on_message

print(f"Connecting to MQTT broker: {TTS_CLUSTER}:8883 as app '{APP_ID}'")
client.connect(TTS_CLUSTER, 8883, 60)
client.loop_forever(retry_first_connection=True)
