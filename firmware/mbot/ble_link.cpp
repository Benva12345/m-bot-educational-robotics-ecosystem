// Nordic-UART-style BLE server (NimBLE-Arduino 2.x). One central at a time.
#include <Arduino.h>
#include <NimBLEDevice.h>
#include "ble_link.h"
#include "config.h"
#include "protocol.h"
#include "motion_logic.h"

namespace {
NimBLEServer* server = nullptr;
NimBLECharacteristic* txChar = nullptr;
mbot::SpscRing<512> rxRing;
volatile bool isConnected = false, evConnect = false, evDisconnect = false;
volatile uint16_t connHandle = 0xFFFF;
volatile uint16_t mtu = 23;

constexpr int kQ = 12;
constexpr size_t kLineBuf = mbot::kMaxLine + 2;
char txq[kQ][kLineBuf];
uint8_t txLen[kQ];
int qHead = 0, qCount = 0;
size_t txOff = 0;           // bytes of the head line already sent

class ServerCb : public NimBLEServerCallbacks {
  void onConnect(NimBLEServer* s, NimBLEConnInfo& info) override {
    connHandle = info.getConnHandle();
    mtu = 23; isConnected = true; evConnect = true;
    s->updateConnParams(connHandle, 12, 24, 0, 400);      // 15..30 ms interval, 4 s supervision
  }
  void onDisconnect(NimBLEServer*, NimBLEConnInfo&, int) override {
    isConnected = false; evDisconnect = true; connHandle = 0xFFFF;
    // advertiseOnDisconnect(true) restarts advertising
  }
  void onMTUChange(uint16_t m, NimBLEConnInfo&) override { mtu = m; }
};
class RxCb : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic* c, NimBLEConnInfo&) override {
    NimBLEAttValue v = c->getValue();
    const uint8_t* d = v.data();
    for (size_t i = 0; i < v.size(); ++i) rxRing.push(d[i]);   // drops on overflow (512 B)
  }
};
ServerCb serverCb;
RxCb rxCb;

bool enqueue(const char* line) {
  if (qCount >= kQ) return false;
  int idx = (qHead + qCount) % kQ;
  size_t n = strnlen(line, mbot::kMaxLine);
  memcpy(txq[idx], line, n);
  txq[idx][n++] = '\n';
  txLen[idx] = (uint8_t)n;
  ++qCount;
  return true;
}
}  // namespace

namespace ble {

void begin(const char* advName) {
  NimBLEDevice::init(advName);
  NimBLEDevice::setMTU(247);
  server = NimBLEDevice::createServer();
  server->setCallbacks(&serverCb);
  server->advertiseOnDisconnect(true);
  NimBLEService* svc = server->createService(NUS_SERVICE_UUID);
  txChar = svc->createCharacteristic(NUS_TX_UUID, NIMBLE_PROPERTY::NOTIFY);
  NimBLECharacteristic* rx = svc->createCharacteristic(NUS_RX_UUID, NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::WRITE_NR);
  rx->setCallbacks(&rxCb);
  svc->start();
  NimBLEAdvertising* adv = NimBLEDevice::getAdvertising();
  adv->addServiceUUID(NUS_SERVICE_UUID);      // 128-bit UUID in the adv packet
  adv->setName(advName);                      // name goes into the scan response
  adv->enableScanResponse(true);
  adv->start();
}

bool connected() { return isConnected; }
bool readByte(uint8_t& b) { return rxRing.pop(b); }
bool takeConnectEvent() { bool e = evConnect; evConnect = false; if (e) { qHead = qCount = 0; txOff = 0; } return e; }
bool takeDisconnectEvent() { bool e = evDisconnect; evDisconnect = false; if (e) { qHead = qCount = 0; txOff = 0; rxRing.clear(); } return e; }
size_t txPending() { return qCount; }

void send(const char* line) { if (isConnected) enqueue(line); }
void sendTelemetry(const char* line) { if (isConnected && qCount < 4) enqueue(line); }

void pump() {
  if (!isConnected || qCount == 0 || !txChar) return;
  size_t maxPayload = mtu > 23 ? (size_t)mtu - 3 : 20;
  size_t remain = txLen[qHead] - txOff;
  size_t n = remain < maxPayload ? remain : maxPayload;
  if (txChar->notify((const uint8_t*)txq[qHead] + txOff, n, connHandle)) {
    txOff += n;
    if (txOff >= txLen[qHead]) { txOff = 0; qHead = (qHead + 1) % kQ; --qCount; }
  }   // else: host out of buffers, retry next loop
}

}  // namespace ble
