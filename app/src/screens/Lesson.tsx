import { useEffect, useMemo, useRef, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { programInfo, type WorkspaceJSON } from '../blocks/interpreter';
import { levelUnlocked, type CompleteResult } from '../api/levels';
import { DrivePad } from '../components/DrivePad';
import { MockControls } from '../components/MockControls';
import { ProgramPanel } from '../components/ProgramPanel';
import { Telemetry } from '../components/Telemetry';
import { evalDriveCheck, evalProgramGoal, evalSensorGoal, type CheckItem, type RunSummary } from '../content/criteria';
import type { Activity, Step } from '../content/types';
import { useApp, useRobot } from '../state/app';
import { useLink } from '../state/hooks';
import { actPath } from './Home';

/** tiny safe markdown: # headings, **bold**, *italic*, `code`, "- " lists, blank-line paragraphs. No HTML passthrough. */
export function Md({ text }: { text: string }) {
  const inline = (s: string, k: number) => s.split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g).map((p, i) =>
    p.startsWith('**') ? <b key={`${k}-${i}`}>{p.slice(2, -2)}</b> : p.startsWith('`') ? <code key={`${k}-${i}`}>{p.slice(1, -1)}</code> : p.startsWith('*') && p.length > 2 ? <i key={`${k}-${i}`}>{p.slice(1, -1)}</i> : p);
  const out: React.ReactNode[] = []; let list: string[] = [];
  const flush = (k: number) => { if (list.length) { out.push(<ul key={`u${k}`}>{list.map((l, i) => <li key={i}>{inline(l, i)}</li>)}</ul>); list = []; } };
  text.split('\n').forEach((line, k) => {
    if (/^\s*([-*]|\d+\.)\s+/.test(line)) { list.push(line.replace(/^\s*([-*]|\d+\.)\s+/, '')); return; }
    flush(k);
    if (/^#{1,3}\s/.test(line)) out.push(<h3 key={k}>{inline(line.replace(/^#+\s*/, ''), k)}</h3>); else if (line.trim()) out.push(<p key={k}>{inline(line, k)}</p>);
  });
  flush(999); return <div className="md">{out}</div>;
}

const Checklist = ({ items }: { items: CheckItem[] }) => items.length ? <ul className="checks">{items.map((i) => <li key={i.key} className={i.ok ? 'ok' : ''}>{i.ok ? '✅' : '⬜'} {i.label} {i.detail && <small>{i.detail}</small>}</li>)}</ul> : null;
const objOf = (v: unknown) => (v && typeof v === 'object' && !Array.isArray(v) ? (v as Record<string, any>) : undefined);
const goalText = (g: unknown, fallback?: string) => (typeof g === 'string' ? g : (objOf(g)?.text as string | undefined) ?? fallback);

export function LessonPlayer({ mode }: { mode: 'lesson' | 'challenge' }) {
  const { id } = useParams(); const { curriculum, my } = useApp();
  const act = curriculum.activities.find((a) => a.id === id);
  if (!act || !my || my.role !== 'child') return <div className="card"><p>Activity not found.</p><Link to="/map">Back to levels</Link></div>;
  const avail = act.requires.every((r) => my.completions.some((c) => c.activity_id === r));
  if (!avail || !levelUnlocked(curriculum, my, act.level)) return <div className="card"><h2>🔒 Not yet</h2><p>Finish the earlier activities first.</p><Link className="btn" to="/map">Back to levels</Link></div>;
  return <Player key={act.id} act={act} mode={mode} />;
}

function Player({ act, mode }: { act: Activity; mode: 'lesson' | 'challenge' }) {
  const { backend, refresh, my, curriculum } = useApp(); const { link } = useRobot(); useLink(link); const nav = useNavigate();
  const [i, setI] = useState(0); const [stepOk, setStepOk] = useState(false);
  const [wrong, setWrong] = useState(0); const [quizzes, setQuizzes] = useState(0);
  const [result, setResult] = useState<CompleteResult | null>(null); const [err, setErr] = useState('');
  const [attempts, setAttempts] = useState(0);
  const step = act.steps[i]; const last = i === act.steps.length - 1;
  const next = my && my.role === 'child' ? my : null;
  useEffect(() => { setStepOk(step.kind === 'text' || step.kind === 'image'); link.recorder.reset(); }, [i]); // eslint-disable-line react-hooks/exhaustive-deps

  async function finish() {
    const score = quizzes ? Math.max(0, Math.round(100 * (1 - wrong / Math.max(quizzes, quizzes + wrong)))) : Math.max(40, 100 - 10 * attempts);
    try { setResult(await backend.completeActivity(act.id, score)); await refresh(); } catch (e) { setErr((e as Error).message); }
  }
  if (result) return <Result act={act} r={result} onNext={() => {
    // inside a bonus track, stay in it (the server's "next" only follows the core levels)
    const bonus = curriculum.levels.find((l) => l.id === act.level)?.optional
      ? curriculum.activities.find((x) => x.level === act.level && x.order === act.order + 1) : undefined;
    const na = bonus ?? curriculum.activities.find((x) => x.id === result.next_activity_id);
    nav(na ? actPath(na.type, na.id) : '/map'); }} />;
  return (
    <div className={'card lesson ' + mode}>
      <div className="lesson-head"><Link to="/map" className="back">✕</Link><b>{act.title}</b><span className="dots">{act.steps.map((_, k) => <i key={k} className={k < i ? 'done' : k === i ? 'cur' : ''} />)}</span></div>
      {mode === 'challenge' && <div className="banner">🎯 Challenge{act.final ? ' — final of the level!' : ''} · attempts: {attempts}</div>}
      <StepView act={act} step={step} isLast={last} onOk={setStepOk} onWrong={() => setWrong((w) => w + 1)} onQuiz={() => setQuizzes((q) => q + 1)} onAttempt={() => setAttempts((a) => a + 1)} />
      {err && <p className="error">{err}</p>}
      <div className="row nav">
        {i > 0 && <button className="btn alt" onClick={() => setI(i - 1)}>◀ Back</button>}
        <button className="btn go" disabled={!stepOk} onClick={() => (last ? finish() : setI(i + 1))}>{last ? '🏁 Finish' : 'Next ▶'}</button>
      </div>
    </div>
  );
}

function Result({ act, r, onNext }: { act: Activity; r: CompleteResult; onNext: () => void }) {
  return (
    <div className="card result">
      <h2>{r.leveled_up ? '🎉 LEVEL UP!' : '✅ Done!'}</h2><p className="big">{act.title}</p>
      <div className="stars">{'⭐'.repeat(r.stars ?? 1)}</div>
      <p className="big">{r.xp_awarded > 0 ? `+${r.xp_awarded} XP` : 'Already done: no new XP'}</p>
      {r.leveled_up && <p>You reached <b>level {r.level}</b>!</p>}
      {r.new_achievements.map((a) => <div key={a.id} className="panel ok">{a.icon} New trophy: <b>{a.title}</b></div>)}
      {r.offline && <p className="note">You are offline. Your progress is saved and will sync later.</p>}
      <button className="btn huge go" onClick={onNext}>{r.next_activity_id ? 'Next activity ▶' : 'Back to levels'}</button>
    </div>
  );
}

function StepView({ act, step, isLast, onOk, onWrong, onQuiz, onAttempt }: { act: Activity; step: Step; isLast: boolean; onOk: (b: boolean) => void; onWrong: () => void; onQuiz: () => void; onAttempt: () => void }) {
  const { link } = useRobot(); useLink(link);
  const [picked, setPicked] = useState<number | null>(null);
  const [runs, setRuns] = useState<RunSummary[]>([]); const [info, setInfo] = useState({ blockTypes: [] as string[], blockCount: 0 });
  const counted = useRef(false);
  useEffect(() => { if (step.kind === 'quiz' && !counted.current) { counted.current = true; onQuiz(); } }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const comp = act.completion as Record<string, any>;

  // criteria for this step (falls back to the activity's completion criteria on the last step)
  const driveCheck = step.kind === 'drive' ? objOf(step.check) ?? (isLast ? objOf(comp.check) : undefined) : undefined;
  const sensorGoal = step.kind === 'sensor' ? objOf(step.goal) ?? (isLast ? objOf(comp.goal) : undefined) : undefined;
  const progGoal = step.kind === 'program' ? objOf(step.goal) ?? (isLast ? objOf(comp.goal) : undefined) : undefined;

  const t = link.telemetry; const connected = link.status === 'connected';
  const items: CheckItem[] = useMemo(() => {
    if (step.kind === 'drive') return evalDriveCheck(driveCheck, { stats: link.recorder.snapshot(), stopped: link.recorder.motorsStopped(), tel: t, connected });
    if (step.kind === 'sensor') return evalSensorGoal(sensorGoal ?? { show: step.show, connected: true }, t, connected) ?? [];
    if (step.kind === 'program') return evalProgramGoal(progGoal, { ...info, runs });
    return [];
  }, [step, driveCheck, sensorGoal, progGoal, t, connected, info, runs, link.version]); // eslint-disable-line react-hooks/exhaustive-deps
  const allOk = items.every((x) => x.ok);
  const manualOnly = (step.kind === 'drive' && !driveCheck) || (step.kind === 'sensor' && !sensorGoal && !(step.show)) || (step.kind === 'program' && !progGoal);
  const [manual, setManual] = useState(false);
  const sensorTextOnly = step.kind === 'sensor' && !sensorGoal; // plain-text goal: show live value + "I did it"
  const ready = step.kind === 'quiz' ? picked === step.answer : step.kind === 'text' || step.kind === 'image' ? true
    : step.kind === 'sensor' && sensorTextOnly ? manual : manualOnly ? manual : allOk && items.length > 0;
  useEffect(() => { onOk(ready); }, [ready]); // eslint-disable-line react-hooks/exhaustive-deps

  switch (step.kind) {
    case 'text': return <Md text={step.md} />;
    case 'image': return <figure><img src={step.src} alt={step.alt ?? ''} style={{ maxWidth: '100%' }} /><figcaption>{step.alt}</figcaption></figure>;
    case 'quiz': return (
      <div className="quiz"><h3>{step.question}</h3>
        {step.options.map((o, k) => <button key={k} className={'opt' + (picked === k ? (k === step.answer ? ' right' : ' wrong') : '')} disabled={picked === step.answer}
          onClick={() => { setPicked(k); if (k !== step.answer) onWrong(); }}>{o}</button>)}
        {picked !== null && <p className={picked === step.answer ? 'good' : 'error'}>{picked === step.answer ? '✅ Correct!' : '❌ Not quite, try again!'}</p>}
      </div>);
    case 'drive': return (
      <div><Md text={goalText(step.goal, 'Try it!')!} /><Telemetry compact /><DrivePad compact />
        <Checklist items={items} />{manualOnly && <button className="btn" onClick={() => setManual(true)}>{manual ? '✅' : "I did it"}</button>}<MockControls /></div>);
    case 'sensor': return (
      <div><Md text={goalText(step.goal, `Look at the ${step.show ?? 'sensor'} reading.`)!} /><Telemetry /><Checklist items={items} />
        {sensorTextOnly && <button className="btn" disabled={!connected || !t} onClick={() => setManual(true)}>{manual ? '✅ Got it' : "I see it!"}</button>}<MockControls /></div>);
    case 'program': return (
      <div><Md text={goalText(step.goal, 'Build and run your program.')!} />
        <ProgramPanel toolbox={step.toolbox} initial={step.starter} onInfo={setInfo} onRun={(s) => { onAttempt(); setRuns((r) => [...r, s]); }} />
        <Checklist items={items} />{manualOnly && runs.length > 0 && <button className="btn" onClick={() => setManual(true)}>{manual ? '✅' : 'It worked!'}</button>}<DrivePadHint /></div>);
  }
  return null;
}
const DrivePadHint = () => { const { link } = useRobot(); useLink(link); return link.status === 'connected' ? <MockControls /> : <p className="note">Connect a robot (Robot tab) to run your program.</p>; };
void programInfo; void ({} as WorkspaceJSON);
