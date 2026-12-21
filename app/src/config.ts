import { cloudConfigured } from './api/supabase';
export const DEMO_MODE = !cloudConfigured;
export const CONSENT_VERSION = '2026-12-v1';
