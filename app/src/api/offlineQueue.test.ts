import { describe, expect, it } from 'vitest';
import { memoryKV } from './kv';
import { OfflineQueue, type QueueItem } from './offlineQueue';

const item = (id: string): QueueItem => ({ type: 'complete', clientEventId: id, activityId: 'L1-A1', score: 100, at: 'x' });
describe('OfflineQueue', () => {
  it('persists, dedupes by event id and delivers in order', async () => {
    const kv = memoryKV();
    const q = new OfflineQueue(kv, 'q');
    await q.enqueue(item('1')); await q.enqueue(item('2')); await q.enqueue(item('1'));
    expect(await q.size()).toBe(2);
    const q2 = new OfflineQueue(kv, 'q'); // reload from storage
    expect(await q2.size()).toBe(2);
    const seen: string[] = [];
    const r = await q2.flush(async (i) => { seen.push(i.clientEventId); return 'ok'; });
    expect(seen).toEqual(['1', '2']); expect(r.sent).toBe(2); expect(await q2.size()).toBe(0);
  });
  it('stops on network error and keeps the rest; drops rejected items', async () => {
    const q = new OfflineQueue(memoryKV(), 'q');
    for (const id of ['a', 'b', 'c']) await q.enqueue(item(id));
    let r = await q.flush(async (i) => (i.clientEventId === 'a' ? 'drop' : 'retry'));
    expect(r.dropped.map((d) => d.clientEventId)).toEqual(['a']); expect(await q.size()).toBe(2);
    r = await q.flush(async () => 'ok'); expect(r.sent).toBe(2); expect(await q.size()).toBe(0);
  });
  it('concurrent flushes share one run', async () => {
    const q = new OfflineQueue(memoryKV(), 'q'); await q.enqueue(item('a'));
    let calls = 0;
    const send = async () => { calls++; await new Promise((r) => setTimeout(r, 10)); return 'ok' as const; };
    await Promise.all([q.flush(send), q.flush(send)]); expect(calls).toBe(1);
  });
});
