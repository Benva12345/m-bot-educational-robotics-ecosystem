import { useEffect, useRef, useState } from 'react';
import { ProgramPanel } from '../components/ProgramPanel';
import type { EditorHandle } from '../components/BlocklyEditor';
import type { SavedProgram } from '../api/types';
import { useApp, useRobot } from '../state/app';
import { ALL_BLOCKS, ARM_BLOCKS } from '../blocks/definitions';

export function CodeScreen() {
  const { backend, my } = useApp(); const { link } = useRobot(); const ed = useRef<EditorHandle>(null);
  // toolbox is fixed per mount: add the arm blocks if an arm is set up
  const [toolbox] = useState(() => (link.telemetry?.arm || (my?.role === 'child' && my.settings?.robot?.arm) ? [...ALL_BLOCKS, ...ARM_BLOCKS] : ALL_BLOCKS));
  const [list, setList] = useState<SavedProgram[]>([]); const [name, setName] = useState('My program'); const [cur, setCur] = useState<string | null>(null); const [msg, setMsg] = useState('');
  const reload = () => backend.savePrograms.list().then(setList).catch(() => {});
  useEffect(() => { void reload(); }, []); // eslint-disable-line react-hooks/exhaustive-deps
  async function save() { try { const id = await backend.savePrograms.save(name, ed.current!.getJSON(), null, cur); setCur(id); setMsg('Saved ✅'); void reload(); } catch (e) { setMsg((e as Error).message); } }
  return (
    <div className="card wide">
      <h2>🧩 Code</h2>
      <ProgramPanel toolbox={toolbox} editorRef={ed} extra={<>
        <input className="nameinput" value={name} maxLength={60} onChange={(e) => setName(e.target.value)} aria-label="Program name" />
        <button className="btn alt" onClick={save}>💾 Save</button>
        <button className="btn alt" onClick={() => { ed.current?.clear(); setCur(null); }}>New</button></>} />
      {msg && <p className="note">{msg}</p>}
      {list.length > 0 && <><h3>My programs</h3><ul className="devlist">{list.map((p) => <li key={p.id}><span>{p.name}</span><span>
        <button className="btn small" onClick={() => { ed.current?.load(p.workspace); setName(p.name); setCur(p.id); }}>Open</button>{' '}
        <button className="btn small danger" onClick={async () => { await backend.savePrograms.remove(p.id); void reload(); }}>Delete</button></span></li>)}</ul></>}
    </div>
  );
}
