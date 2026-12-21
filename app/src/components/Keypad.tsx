export function Keypad({ value, onChange, length = 6, onEnter }: { value: string; onChange: (v: string) => void; length?: number; onEnter?: () => void }) {
  const press = (k: string) => { if (k === '⌫') onChange(value.slice(0, -1)); else if (value.length < length) { const v = value + k; onChange(v); if (v.length === length) onEnter?.(); } };
  return (
    <div className="keypad-wrap">
      <div className="pin-dots" aria-label={`PIN, ${value.length} of ${length} digits`}>{Array.from({ length }, (_, i) => <span key={i} className={i < value.length ? 'on' : ''} />)}</div>
      <div className="keypad">{['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', '⌫'].map((k, i) => k ? <button type="button" key={i} className="key" onClick={() => press(k)}>{k}</button> : <span key={i} />)}</div>
    </div>
  );
}
