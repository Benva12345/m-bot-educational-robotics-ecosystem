import * as Blockly from 'blockly';
import { forwardRef, useEffect, useImperativeHandle, useRef } from 'react';
import { buildToolbox, registerBlocks } from '../blocks/definitions';
import type { WorkspaceJSON } from '../blocks/interpreter';

export interface EditorHandle { getJSON(): WorkspaceJSON; load(ws: unknown): void; highlight(id: string | null): void; clear(): void }
interface Props { toolbox?: unknown; initial?: unknown; onChange?: (ws: WorkspaceJSON) => void; readOnly?: boolean }

/** Blockly workspace with M-Bot blocks. Content decides which blocks are in the toolbox (`toolbox` = array of block types). */
export const BlocklyEditor = forwardRef<EditorHandle, Props>(function BlocklyEditor({ toolbox, initial, onChange, readOnly }, ref) {
  const div = useRef<HTMLDivElement>(null); const ws = useRef<Blockly.WorkspaceSvg | null>(null);
  const cb = useRef(onChange); cb.current = onChange;
  const load = (data: unknown) => {
    if (!ws.current) return;
    try {
      ws.current.clear();
      if (typeof data === 'string' && data.trim().startsWith('<')) Blockly.Xml.domToWorkspace(Blockly.utils.xml.textToDom(data), ws.current);
      else if (data && typeof data === 'object') Blockly.serialization.workspaces.load(data as object, ws.current);
    } catch (e) { console.warn('[blockly] could not load workspace', e); }
  };
  useImperativeHandle(ref, () => ({
    getJSON: () => Blockly.serialization.workspaces.save(ws.current!) as WorkspaceJSON,
    load, highlight: (id) => ws.current?.highlightBlock(id), clear: () => ws.current?.clear(),
  }));
  useEffect(() => {
    registerBlocks();
    const w = Blockly.inject(div.current!, { toolbox: buildToolbox(toolbox), trashcan: true, scrollbars: true, readOnly, sounds: false, media: import.meta.env.BASE_URL + 'blockly-media/',
      zoom: { controls: true, wheel: false, startScale: 1.0 }, grid: { spacing: 25, length: 3, colour: '#ccc', snap: true } });
    ws.current = w;
    if (initial) load(initial);
    const l = w.addChangeListener((e: Blockly.Events.Abstract) => { if (!e.isUiEvent) cb.current?.(Blockly.serialization.workspaces.save(w) as WorkspaceJSON); });
    const ro = new ResizeObserver(() => Blockly.svgResize(w)); ro.observe(div.current!);
    cb.current?.(Blockly.serialization.workspaces.save(w) as WorkspaceJSON);
    return () => { w.removeChangeListener(l); ro.disconnect(); w.dispose(); ws.current = null; };
    // toolbox is fixed per mount
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return <div ref={div} className="blockly-host" />;
});
