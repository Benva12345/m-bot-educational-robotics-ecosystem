// Types for content/curriculum.json (SPEC §6 + extensions: final flag, type set).
export type ActivityType = 'lesson' | 'challenge' | 'quiz' | 'program';
export interface Level { id: string; order: number; title: string; description?: string; xpToUnlock: number; optional?: boolean /* bonus track outside the level chain */; color?: string; icon?: string }
export type Check = Record<string, number | boolean | string | string[]>;
export type Step =
  | { kind: 'text'; md: string }
  | { kind: 'image'; src: string; alt?: string }
  | { kind: 'quiz'; question: string; options: string[]; answer: number }
  | { kind: 'drive'; goal?: string; check?: Check }
  | { kind: 'program'; toolbox?: unknown; starter?: unknown; goal?: string | Check }
  | { kind: 'sensor'; show?: 'distance' | 'line' | 'battery'; goal?: string | Check };
export interface Completion { kind: 'manual' | 'quiz' | 'drive' | 'program' | 'sensor'; [k: string]: unknown }
export interface Activity {
  id: string; level: string; order: number; type: ActivityType; title: string; summary?: string; xp: number;
  requires: string[]; steps: Step[]; completion: Completion; final?: boolean;
}
export interface Achievement { id: string; title: string; description?: string; icon?: string; rule: { kind: 'activity' | 'xp' | 'count' | 'level'; [k: string]: unknown } }
export interface Curriculum { version: number; levels: Level[]; activities: Activity[]; achievements: Achievement[] }
