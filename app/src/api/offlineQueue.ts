import type { KV } from './kv';

export interface QueuedCompletion { type: 'complete'; clientEventId: string; activityId: string; score: number; robotId?: string | null; at: string }
export type QueueItem = QueuedCompletion;
/** ok = delivered (or duplicate); drop = permanently rejected by the server; retry = network problem, keep and stop */
export type SendResult = 'ok' | 'drop' | 'retry';

/** FIFO queue persisted in KV. Items carry a client_event_id so redelivery is idempotent server-side. */
export class OfflineQueue {
  private items: QueueItem[] | null = null;
  private flushing: Promise<{ sent: number; dropped: QueueItem[] }> | null = null;
  constructor(private kv: KV, private key: string) {}
  private async load() {
    if (this.items) return this.items;
    try { this.items = JSON.parse((await this.kv.get(this.key)) ?? '[]'); } catch { this.items = []; }
    return this.items!;
  }
  private async save() { await this.kv.set(this.key, JSON.stringify(this.items ?? [])); }
  async enqueue(item: QueueItem) {
    const it = await this.load();
    if (!it.some((x) => x.clientEventId === item.clientEventId)) it.push(item);
    await this.save();
  }
  async size() { return (await this.load()).length; }
  async all() { return [...(await this.load())]; }
  async clear() { this.items = []; await this.save(); }
  flush(send: (i: QueueItem) => Promise<SendResult>) {
    if (this.flushing) return this.flushing;
    this.flushing = (async () => {
      const it = await this.load(); let sent = 0; const dropped: QueueItem[] = [];
      while (it.length) {
        const r = await send(it[0]);
        if (r === 'retry') break;
        const [done] = it.splice(0, 1); await this.save();
        if (r === 'ok') sent++; else dropped.push(done);
      }
      return { sent, dropped };
    })().finally(() => { this.flushing = null; });
    return this.flushing;
  }
}
export const newEventId = () => (globalThis.crypto?.randomUUID?.() ?? 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => { const r = (Math.random() * 16) | 0; return (c === 'x' ? r : (r & 3) | 8).toString(16); }));
