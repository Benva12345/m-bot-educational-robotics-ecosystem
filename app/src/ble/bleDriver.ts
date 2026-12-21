import { BleClient } from '@capacitor-community/bluetooth-le';
import { Capacitor } from '@capacitor/core';
import { NAME_PREFIX, NUS_RX, NUS_SERVICE, NUS_TX } from './protocol';
import type { DeviceInfo, RobotDriver, Transport } from './transport';

const dec = new TextDecoder();
const enc = new TextEncoder();
let inited = false;
async function init() {
  if (inited) return;
  await BleClient.initialize({ androidNeverForLocation: true });
  inited = true;
}
export const bleSupported = () => Capacitor.isNativePlatform() || (typeof navigator !== 'undefined' && !!navigator.bluetooth);

export class BleDriver implements RobotDriver {
  readonly kind = 'ble' as const;
  async scan(onFound: (d: DeviceInfo) => void, ms = 6000) {
    await init();
    if (Capacitor.isNativePlatform()) {
      const seen = new Set<string>();
      await BleClient.requestLEScan({ services: [NUS_SERVICE], namePrefix: NAME_PREFIX }, (r) => {
        const name = r.localName ?? r.device.name ?? '';
        if (!name.startsWith(NAME_PREFIX) || seen.has(r.device.deviceId)) return;
        seen.add(r.device.deviceId);
        onFound({ id: r.device.deviceId, name, rssi: r.rssi });
      });
      await new Promise((res) => setTimeout(res, ms));
      await BleClient.stopLEScan();
    } else {
      // Web Bluetooth: the browser shows its own chooser and returns the one device the user picks.
      const d = await BleClient.requestDevice({ namePrefix: NAME_PREFIX, optionalServices: [NUS_SERVICE] });
      onFound({ id: d.deviceId, name: d.name ?? NAME_PREFIX });
    }
  }
  async open(deviceId: string): Promise<Transport> {
    await init();
    let dataCb: (s: string) => void = () => {};
    let closeCb: () => void = () => {};
    let closed = false;
    const fireClose = () => { if (!closed) { closed = true; closeCb(); } };
    await BleClient.connect(deviceId, fireClose);
    await BleClient.startNotifications(deviceId, NUS_SERVICE, NUS_TX, (v) => dataCb(dec.decode(v)));
    return {
      kind: 'ble',
      async write(text) {
        const bytes = enc.encode(text.endsWith('\n') ? text : text + '\n');
        for (let i = 0; i < bytes.length; i += 20) { // 20 B: safe without MTU negotiation; robot re-assembles lines
          const chunk = bytes.slice(i, i + 20);
          await BleClient.writeWithoutResponse(deviceId, NUS_SERVICE, NUS_RX, new DataView(chunk.buffer, chunk.byteOffset, chunk.byteLength));
        }
      },
      async disconnect() { closed = true; try { await BleClient.disconnect(deviceId); } catch { /* already gone */ } },
      onData(cb) { dataCb = cb; },
      onClose(cb) { closeCb = cb; },
    };
  }
}
