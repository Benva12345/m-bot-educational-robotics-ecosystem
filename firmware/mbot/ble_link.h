#pragma once
#include <stdint.h>
#include <stddef.h>
namespace ble {
void begin(const char* advName);
bool connected();
bool readByte(uint8_t& b);          // RX bytes written by the central (filled from the NimBLE host task)
void send(const char* line);        // queue one message (adds '\n'); non-blocking
void sendTelemetry(const char* line); // dropped when the TX queue is congested
void pump();                        // push at most one notification chunk; call every loop
bool takeConnectEvent();
bool takeDisconnectEvent();
size_t txPending();
}
