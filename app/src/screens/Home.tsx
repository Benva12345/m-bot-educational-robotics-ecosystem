import { Link, useNavigate } from 'react-router-dom';
import { levelUnlocked, xpBar, type ChildState } from '../api/levels';
import { useApp } from '../state/app';

export const actPath = (type: string, id: string) => (type === 'challenge' ? `/challenge/${id}` : `/lesson/${id}`);

export function XpBar({ s }: { s: ChildState }) {
  const { curriculum } = useApp(); const b = xpBar(curriculum, s);
  return <div className="xpbar" role="progressbar" aria-valuenow={s.xp}><div style={{ width: `${b.pct}%` }} /><span>{s.xp} XP{b.next !== null && ` / ${b.next}`}</span></div>;
}

export function Home() {
  const { my, curriculum } = useApp(); const nav = useNavigate();
  if (!my || my.role !== 'child') return null;
  const level = curriculum.levels.find((l) => l.order === my.level) ?? curriculum.levels[0];
  const cur = curriculum.activities.find((a) => a.id === my.current_activity_id);
  const total = curriculum.activities.length; const done = my.completions.length;
  return (
    <div className="card home">
      <h2>Hi {my.username}! 👋</h2>
      <div className="levelcard" style={{ background: level.color }}><span className="icon">{level.icon}</span><div><small>Level {level.order}</small><b>{level.title}</b></div></div>
      <XpBar s={my} />
      {cur ? (
        <button className="btn huge go" onClick={() => nav(actPath(cur.type, cur.id))}>▶ Continue: {cur.title}<small>{cur.summary} · +{cur.xp} XP</small></button>
      ) : <div className="panel ok">🎉 You finished everything! More adventures coming soon.</div>}
      <div className="row stats"><div><b>{done}/{total}</b><small>activities</small></div><div><b>{my.achievements.length}</b><small>trophies</small></div><div><b>{my.level}</b><small>level</small></div></div>
      <Link className="btn alt" to="/map">🗺️ All levels</Link>
    </div>
  );
}

export function LevelMap() {
  const { my, curriculum } = useApp(); const nav = useNavigate();
  if (!my || my.role !== 'child') return null;
  const done = new Map(my.completions.map((c) => [c.activity_id, c.stars]));
  return (
    <div className="card">
      <h2>🗺️ Levels</h2>
      {curriculum.levels.map((l) => {
        const locked = !levelUnlocked(curriculum, my, l.id); const acts = curriculum.activities.filter((a) => a.level === l.id).sort((a, b) => a.order - b.order);
        const n = acts.filter((a) => done.has(a.id)).length;
        return (
          <section key={l.id} className={'level' + (locked ? ' locked' : '')} style={{ borderColor: l.color }}>
            <h3><span>{l.icon}</span> {l.optional ? 'Bonus' : `Level ${l.order}`}: {l.title} <small>{n}/{acts.length}</small></h3>
            <p>{locked ? l.optional ? `🔒 Needs ${l.xpToUnlock} XP.` : `🔒 Needs ${l.xpToUnlock} XP and the previous level's final challenge.` : l.description}</p>
            {!locked && <ol className="acts">{acts.map((a) => {
              const ok = done.has(a.id); const avail = a.requires.every((r) => done.has(r));
              return <li key={a.id}><button className={'act' + (ok ? ' done' : '') + (!avail ? ' off' : '')} disabled={!avail} onClick={() => nav(actPath(a.type, a.id))}>
                <span className="ic">{ok ? '⭐'.repeat(done.get(a.id) ?? 1) : !avail ? '🔒' : a.type === 'challenge' ? '🎯' : a.type === 'quiz' ? '❓' : a.type === 'program' ? '🧩' : '📖'}</span>
                <span><b>{a.title}</b>{a.final && ' 🏁'}<small>{a.summary} · {a.xp} XP</small></span></button></li>; })}</ol>}
          </section>);
      })}
    </div>
  );
}

export function Achievements() {
  const { my, curriculum } = useApp(); if (!my || my.role !== 'child') return null;
  const got = new Set(my.achievements.map((a) => a.id));
  return <div className="card"><h2>🏆 Trophies <small>{got.size}/{curriculum.achievements.length}</small></h2>
    <div className="trophies">{curriculum.achievements.map((a) => <div key={a.id} className={'trophy' + (got.has(a.id) ? ' got' : '')}><span className="icon">{got.has(a.id) ? a.icon : '❔'}</span><b>{a.title}</b><small>{a.description}</small></div>)}</div></div>;
}
