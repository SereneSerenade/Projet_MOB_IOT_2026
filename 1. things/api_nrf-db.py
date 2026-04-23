import os
import time
from datetime import datetime, timedelta, timezone
import requests
import re
import json
from datetime import datetime, timezone
import subprocess


NRF_CLOUD_API_KEY = os.getenv("NRF_CLOUD_API_KEY", "9aa1c6e5bb78abf33a5a2c439fa56f6b1d099b22")
BASE_URL = "https://api.nrfcloud.com/v1"

def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

def nrf_get(path: str, params: dict | None = None) -> dict:
    headers = {
        "Authorization": f"Bearer {NRF_CLOUD_API_KEY}",
        "Accept": "application/json",
    }
    r = requests.get(f"{BASE_URL}{path}", headers=headers, params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def list_devices(limit: int = 50) -> list[dict]:
    
    data = nrf_get("/devices", params={"pageLimit": limit})
    return data.get("items", data if isinstance(data, list) else [])

def list_messages(
    device_id: str,
    minutes_back: int = 60,
    page_limit: int = 100,
) -> list[dict]:
    end = datetime.now(timezone.utc)
    start = end - timedelta(minutes=minutes_back)

    params = {
        "deviceId": device_id,
        "deviceIdentifiers": device_id,
        "inclusiveStart": iso(start),
        "exclusiveEnd": iso(end),
        "pageLimit": page_limit,
    }

    all_items: list[dict] = []
    next_token = None

    while True:
        if next_token:
            params["nextPageToken"] = next_token 
        data = nrf_get("/messages", params=params)

        items = data.get("items", [])
        all_items.extend(items)

        next_token = data.get("nextPageToken") or data.get("nextToken")
        if not next_token:
            break

        time.sleep(0.2)

    return all_items

def extract_readings(msg: dict) -> dict:

    out = {
        "deviceId": msg.get("deviceId"),
        "receivedAt": msg.get("receivedAt"),
    }

    m = msg.get("message", {})
    if not isinstance(m, dict):
        out["raw"] = m
        return out

    if "appId" in m and "data" in m:
        out["appId"] = m.get("appId")
        out["ts"] = m.get("ts")
        out.update(m.get("data") if isinstance(m.get("data"), dict) else {"data": m.get("data")})
        return out

    for k in ("TEMP", "HUMID", "BTRY", "AIR", "PRESS", "LUX"):
        if k in m:
            out[k.lower()] = m.get(k)
    if len(out) > 2:
        return out

    out["raw"] = m
    return out


if __name__ == "__main__":

    DEVICE_ID = "nrf-351901936471147"
    print(DEVICE_ID)
    while(1):
        messages = list_messages(DEVICE_ID, minutes_back=120)
        print(messages)
        for msg in messages[:7]:    
            if msg['message']["appId"] in ["AIR_QUAL","AIR_PRESS","TEMP","HUMID"]:
                print(msg['message']['data'])
                payload=str(f"capteur,type=str({msg['message']['appId']}) value={msg['message']['data']}")   #str(extract_readings(msg))
                print(payload)
                cmd = [
                    "curl",
                    "--ssl-no-revoke",
                    "-i",
                    "-X", "POST",
                    "https://eu-central-1-1.aws.cloud2.influxdata.com/api/v2/write?org=IOT-PROJECT&bucket=IOT&precision=s",
                    "-H", f"Authorization: Token k5_h0HRksvHW84fnFT2qvCMdwidn22ui8lvBddBKZhp93L06ZwHyJq1NLrmmPgNLTaqBHxh0lvudln7iPzawlA==",
                    "-H", "Content-Type: application/json; charset=utf-8",
                    "--data-raw", payload,
                ]
                response = subprocess.run(cmd, capture_output=True, text=True, encoding="latin1")
                print(response.stdout)
                print(response.stderr)
                print(response.returncode)

        time.sleep(120)