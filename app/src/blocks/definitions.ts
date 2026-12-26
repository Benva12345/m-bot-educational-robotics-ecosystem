import * as Blockly from 'blockly';

export const MBOT_COLOUR = 200;
let done = false;
/** Registers the M-Bot blocks. Standard Blockly blocks (controls_*, logic_*, math_*) come with the blockly package. */
export function registerBlocks() {
  if (done) return; done = true;
  Blockly.defineBlocksWithJsonArray([
    { type: 'mbot_move', message0: 'drive %1 for %2 ms', args0: [
        { type: 'field_dropdown', name: 'DIR', options: [['forward', 'FWD'], ['backward', 'BACK'], ['turn left', 'LEFT'], ['turn right', 'RIGHT']] },
        { type: 'field_number', name: 'MS', value: 1000, min: 0, max: 10000, precision: 50 }],
      previousStatement: null, nextStatement: null, colour: MBOT_COLOUR, tooltip: 'Move the robot (uses the speed set in the app) and wait until done.' },
    { type: 'mbot_motors', message0: 'motors left %1 right %2 for %3 ms', args0: [
        { type: 'field_number', name: 'L', value: 50, min: -100, max: 100 }, { type: 'field_number', name: 'R', value: 50, min: -100, max: 100 },
        { type: 'field_number', name: 'MS', value: 1000, min: 0, max: 10000, precision: 50 }],
      previousStatement: null, nextStatement: null, colour: MBOT_COLOUR, tooltip: 'Set each wheel from -100 to 100.' },
    { type: 'mbot_move_until', message0: 'drive %1 until distance < %2 mm', args0: [
        { type: 'field_dropdown', name: 'DIR', options: [['forward', 'FWD'], ['backward', 'BACK']] },
        { type: 'field_number', name: 'MM', value: 150, min: 30, max: 2000 }],
      previousStatement: null, nextStatement: null, colour: MBOT_COLOUR, tooltip: 'Drive until the eyes see something closer than this (max 15 s).' },
    { type: 'mbot_stop', message0: 'stop', previousStatement: null, nextStatement: null, colour: 0, tooltip: 'Stop both motors.' },
    { type: 'mbot_wait', message0: 'wait %1 ms', args0: [{ type: 'field_number', name: 'MS', value: 500, min: 0, max: 60000 }],
      previousStatement: null, nextStatement: null, colour: 40 },
    { type: 'mbot_led', message0: 'light colour %1', args0: [{ type: 'field_dropdown', name: 'COLOUR', options: [['red', '#ff0000'], ['green', '#00ff00'], ['yellow', '#ffff00'], ['off', '#000000']] }],
      previousStatement: null, nextStatement: null, colour: 290 },
    { type: 'mbot_beep', message0: 'beep %1 Hz for %2 ms', args0: [
        { type: 'field_number', name: 'HZ', value: 440, min: 100, max: 5000 }, { type: 'field_number', name: 'MS', value: 300, min: 10, max: 2000 }],
      previousStatement: null, nextStatement: null, colour: 290 },
    { type: 'mbot_arm_set', message0: 'move arm to %1', args0: [{ type: 'field_number', name: 'POS', value: 50, min: 0, max: 100, precision: 1 }],
      previousStatement: null, nextStatement: null, colour: 330, tooltip: '0 = down with claw open, 100 = up and holding.' },
    { type: 'mbot_arm_grab', message0: 'grab and lift', previousStatement: null, nextStatement: null, colour: 330 },
    { type: 'mbot_arm_drop', message0: 'lower and drop', previousStatement: null, nextStatement: null, colour: 330 },
    { type: 'mbot_arm_position', message0: 'arm position', output: 'Number', colour: 330, tooltip: '-1 when no arm is enabled.' },
    { type: 'mbot_distance', message0: 'distance (mm)', output: 'Number', colour: 160, tooltip: '2000 when nothing is in range.' },
    { type: 'mbot_line_left', message0: 'line sensor left', output: 'Number', colour: 160, tooltip: '0 = dark, 4095 = bright' },
    { type: 'mbot_line_right', message0: 'line sensor right', output: 'Number', colour: 160 },
    { type: 'mbot_battery', message0: 'battery %', output: 'Number', colour: 160 },
    { type: 'mbot_button', message0: 'button pressed?', output: 'Boolean', colour: 160 },
    { type: 'mbot_obstacle', message0: 'obstacle closer than %1 mm?', args0: [{ type: 'field_number', name: 'MM', value: 150, min: 30, max: 2000 }], output: 'Boolean', colour: 160 },
  ]);
}

export const ALL_BLOCKS = ['mbot_move', 'mbot_motors', 'mbot_move_until', 'mbot_stop', 'mbot_wait', 'mbot_led', 'mbot_beep',
  'controls_repeat_ext', 'controls_whileUntil', 'controls_if', 'logic_compare', 'logic_operation', 'logic_negate', 'logic_boolean',
  'math_number', 'math_arithmetic', 'mbot_distance', 'mbot_line_left', 'mbot_line_right', 'mbot_battery', 'mbot_button', 'mbot_obstacle'];

const num = (n: number) => ({ shadow: { type: 'math_number', fields: { NUM: n } } });
const FLYOUT: Record<string, any> = {
  controls_repeat_ext: { inputs: { TIMES: num(4) } },
  logic_compare: { inputs: { A: num(0), B: num(150) }, fields: { OP: 'LT' } },
  math_arithmetic: { inputs: { A: num(1), B: num(1) } },
};
const flyoutBlock = (type: string) => ({ kind: 'block', type, ...(FLYOUT[type] ?? {}) });

/** Add-on arm: not in ALL_BLOCKS, so shown only when a step (or the Code screen with an arm) lists them. */
export const ARM_BLOCKS = ['mbot_arm_set', 'mbot_arm_grab', 'mbot_arm_drop', 'mbot_arm_position'];

/** Toolbox from content `toolbox` (array of block types). Missing/invalid -> every block. Grouped into categories. */
export function buildToolbox(types?: unknown): any {
  const list = Array.isArray(types) && types.length ? (types as string[]) : ALL_BLOCKS;
  const known = list.filter((t) => typeof t === 'string' && (t in Blockly.Blocks));
  const cat = (name: string, colour: number, pred: (t: string) => boolean) => {
    const c = known.filter(pred); return c.length ? [{ kind: 'category', name, colour, contents: c.map(flyoutBlock) }] : [];
  };
  return { kind: 'categoryToolbox', contents: [
    ...cat('Move', MBOT_COLOUR, (t) => ['mbot_move', 'mbot_motors', 'mbot_move_until', 'mbot_stop'].includes(t)),
    ...cat('Arm', 330, (t) => ARM_BLOCKS.includes(t)),
    ...cat('Light & sound', 290, (t) => ['mbot_led', 'mbot_beep'].includes(t)),
    ...cat('Control', 120, (t) => t.startsWith('controls_') || t === 'mbot_wait'),
    ...cat('Logic', 210, (t) => t.startsWith('logic_')),
    ...cat('Numbers', 230, (t) => t.startsWith('math_')),
    ...cat('Sensors', 160, (t) => ['mbot_distance', 'mbot_line_left', 'mbot_line_right', 'mbot_battery', 'mbot_button', 'mbot_obstacle'].includes(t)),
  ] };
}
