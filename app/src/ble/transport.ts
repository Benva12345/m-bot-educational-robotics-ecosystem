export interface DeviceInfo { id: string; name: string; rssi?: number }
/** A connected byte pipe to one robot. Strings are ASCII protocol text. */
export interface Transport {
  readonly kind: 'ble' | 'mock';
  write(text: string): Promise<void>;
  disconnect(): Promise<void>;
  onData(cb: (chunk: string) => void): void;
  onClose(cb: () => void): void;
}
/** Finds and opens robots. On web, scan() shows the browser chooser; on native it lists nearby M-Bots. */
export interface RobotDriver {
  readonly kind: 'ble' | 'mock';
  scan(onFound: (d: DeviceInfo) => void, ms?: number): Promise<void>;
  open(deviceId: string): Promise<Transport>;
}
