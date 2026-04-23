
#include <stdio.h>
#include <string.h>
#include "mbed.h"

// ================= LORAWAN =================
#include "lorawan/LoRaWANInterface.h"
#include "lorawan/system/lorawan_data_structures.h"
#include "events/EventQueue.h"
#include "trace_helper.h"
#include "lora_radio_helper.h"
#include "CayenneLPP.h"

using namespace events;

// ================= SERIAL =================
BufferedSerial pc(USBTX, USBRX, 115200);
static BufferedSerial esp(PA_9, PA_10, 115200);   // STM <-> ESP
ATCmdParser at(&esp, "\r\n", 256, 3000);

// ================= WIFI CONFIG =================
const char *WIFI_SSID = "PROJET_STM32_BIO";
const char *WIFI_PASS = "12345678";

// ================= LORAWAN GLOBALS =================
#define MAX_NUMBER_OF_EVENTS 10
#define CONFIRMED_MSG_RETRY_COUNTER 3
#define TX_TIMER 20000

static EventQueue ev_queue(MAX_NUMBER_OF_EVENTS * EVENTS_EVENT_SIZE);
static LoRaWANInterface lorawan(radio);
static lorawan_app_callbacks_t callbacks;

static uint8_t tx_buffer[64];
static uint8_t rx_buffer[64];
CayenneLPP cayenne(64);

// ================= SHARED WIFI DATA =================
static volatile float g_temp = 0.0f;
static volatile int   g_pulse = 0;
static volatile bool  g_wifi_data_valid = false;

// ================= IDLE / MONITORING =================
static Timer wifi_idle_timer;
static bool idle_reported = false;

// ===================================================
// WIFI RX PARSING (+IPD)
// ===================================================
void parse_ipd_line(const char *line)
{
    float t;
    int p;

    // Expected: +IPD,0,12:T:27.1,P:88
    if (sscanf(line, "+IPD,%*d,%*d:T:%f,P:%d", &t, &p) == 2) {
        g_temp = t;
        g_pulse = p;
        g_wifi_data_valid = true;

        wifi_idle_timer.reset();
        idle_reported = false;

        printf("[WiFi] RX Temp=%d.%d Pulse=%d\r\n", 
       (int)g_temp, 
       (int)((g_temp - (int)g_temp) * 10), 
       g_pulse);
    }
}

void wifi_poll_receive()
{
    
    static char line[256];
    static size_t idx = 0;
    char c;

    while (esp.read(&c, 1) == 1) {
        if (c == '\n' || idx >= sizeof(line) - 1) {
            line[idx] = '\0';
            if (strstr(line, "+IPD")) {
                parse_ipd_line(line);
            }
            idx = 0;
        } else if (c != '\r') {
            line[idx++] = c;
        }
    }
    // ---- IDLE MONITORING ----
    if (wifi_idle_timer.elapsed_time() > 5s && !idle_reported) {
        printf("[WiFi] IDLE : waiting for data\r\n");
        g_wifi_data_valid = false;
        idle_reported = true;
    }
}

// ===================================================
// WIFI SETUP (ATCmdParser ONLY HERE)
// ===================================================


void wifi_start_access_point()
{
    esp.set_blocking(false);
    

    ev_queue.call_every(100, wifi_poll_receive);

    printf("[WiFi] Initializing ESP SoftAP...\r\n");

    if (!(at.send("AT"))) {
        printf("[WiFi] ESP not responding\r\n");
        return;
    }

    //at.send("ATE0");
    

    at.send("AT+RST");
    
    ThisThread::sleep_for(1000ms);


    
    at.send("AT+CWMODE=2");
    ThisThread::sleep_for(1000ms);
    at.send("AT+CWSAP=\"%s\",\"%s\",2,4", WIFI_SSID, WIFI_PASS);
    ThisThread::sleep_for(1000ms);
    at.send("AT+CWDHCP=1,1");
    ThisThread::sleep_for(1000ms);

    at.send("AT+CIPMUX=1");
    ThisThread::sleep_for(1000ms);

    at.send("AT+CIPSERVER=1,5000");
    ThisThread::sleep_for(1000ms);
    at.send("AT+CIPSTART=TCP,192.168.4.2,5000");
    ThisThread::sleep_for(1000ms);
    at.send("AT+CIPSTART=TCP,192.168.4.3,5000");

    //.send("AT+CICONPERSIST=0");
    
    

    wifi_idle_timer.start();

    printf("[WiFi] SoftAP READY @ 192.168.4.1:5000\r\n");
    
    
}

// ===================================================
// LORAWAN
// ===================================================
static void send_message()
{
    /*
    if (!g_wifi_data_valid) {
        
        printf("[LoRa] IDLE : waiting for WiFi data\r\n");

        cayenne.reset();
        cayenne.addDigitalInput(1, 0); // IDLE marker

        lorawan.send(MBED_CONF_LORA_APP_PORT,
                     cayenne.getBuffer(),
                     cayenne.getSize(),
                     MSG_UNCONFIRMED_FLAG);
        idle_reported = false;
        return;
    }
    */
    cayenne.reset();
    cayenne.addTemperature(1, g_temp);
    cayenne.addAnalogInput(2, g_pulse);

    int len = cayenne.getSize();
    memcpy(tx_buffer, cayenne.getBuffer(), len);

    int ret = lorawan.send(MBED_CONF_LORA_APP_PORT,
                           tx_buffer,
                           len,
                           MSG_UNCONFIRMED_FLAG);

    printf("[LoRa] Sent Temp=%d.%d Pulse=%d\r\n",
       (int)g_temp,
       (int)((g_temp - (int)g_temp) * 10),
       g_pulse);

    if (ret < 0) {
        printf("[LoRa] Send error %d\r\n", ret);
    }
}

static void lora_event_handler(lorawan_event_t event)
{
    switch (event) {
        case CONNECTED:
            printf("[LoRa] Connected\r\n");
            printf("Activating Wi-Fi..\r\n");
            wifi_start_access_point();
            ev_queue.call_every(TX_TIMER, send_message);
            break;

        case RX_DONE:
            printf("[LoRa] RX done\r\n");
            break;

        case JOIN_FAILURE:
            printf("[LoRa] Join failed\r\n");
            break;

        default:
            break;
    }
}

// ===================================================
// MAIN
// ===================================================
int main()
{
    setup_trace();
    printf("=== MAIN STARTED ===\r\n");

    
    
    if (lorawan.initialize(&ev_queue) == LORAWAN_STATUS_OK) {
        printf("[LoRa] Init success\r\n");
        
    } else {
        printf("[LoRa] Init failed\r\n");
        return -1;
    }

    callbacks.events = mbed::callback(lora_event_handler);
    lorawan.add_app_callbacks(&callbacks);
    lorawan.set_confirmed_msg_retries(CONFIRMED_MSG_RETRY_COUNTER);
    lorawan.enable_adaptive_datarate();
    lorawan_status_t st = lorawan.connect();

    if (st == LORAWAN_STATUS_OK ||
        st == LORAWAN_STATUS_CONNECT_IN_PROGRESS) {
        printf("[LoRa] Join started\r\n");
    } else {
        printf("[LoRa] Connect error: %d\r\n", st);
    }
    
    //

    ev_queue.dispatch_forever();
}
