import { useRef, useState } from 'react';
import { programInfo, type WorkspaceJSON } from '../blocks/interpreter';
import { runOnRobot } from '../blocks/runner';
import type { RunSummary } from '../content/criteria';
import { useApp, useRobot } from '../state/app';
import { useLink } from '../state/hooks';
import { BlocklyEditor, type EditorHandle } from './BlocklyEditor';

interface Props { toolbox?: unknown; initial?: unknown; onRun?: (s: RunSummary) => void; onInfo?: (i: { blockTypes: string[]; blockCount: number }) => void; extra?: React.ReactNode; editorRef?: React.RefObject<EditorHandle | null> }

/** Blockly editor + Run/STOP. The interpreter runs in the app and talks to the robot via G/M/S/L/B. */
export function ProgramPanel({ toolbox, initial, onRun, onInfo, extra, editorRef }: Props) {
  const { link } = useRobot(); useLink(link); const { my } = useApp();
  const inner = useRef<EditorHandle>(null); const ed = editorRef ?? inner;
  const abort = useRef<AbortController | null>(null);
  const [running, setRunning] = useState(false); const [msg, setMsg] = useState<string | null>(null);
  const ws = useRef<WorkspaceJSON>({});
  const speed = (my && my.role === 'child' ? (my.settings?.robot?.speed as number | undefined) : undefined) ?? 60;

  async function run() {
    if (link.status !== 'connected') { setMsg('Connect your robot first (Robot tab).'); return; }
    const json = ed.current!.getJSON(); setMsg(null);
    abort.current = new AbortController(); setRunning(true);
    const s = await runOnRobot(link, json, speed, abort.current.signal, (id) => ed.current?.highlight(id));
    setRunning(false); abort.current = null;
    setMsg(s.error ? `Oops: ${s.error}` : s.ran ? 'Program finished!' : 'Stopped.');
    onRun?.(s);
  }
  function stop() { abort.current?.abort(); link.stop(); }
  return (
    <div className="program">
      <BlocklyEditor ref={ed} toolbox={toolbox} initial={initial} onChange={(j) => { ws.current = j; onInfo?.(programInfo(j)); }} />
      <div className="row program-bar">
        <button className="btn go" disabled={running} onClick={run}>▶ Run</button>
        <button className="btn stopbtn" onClick={stop}>■ STOP</button>
        {extra}
        {msg && <span className="msg">{msg}</span>}
      </div>
    </div>
  );
}
