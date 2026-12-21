import { useSyncExternalStore } from 'react';
import type { RobotLink } from '../ble/robot';
export function useLink(link: RobotLink) { useSyncExternalStore(link.subscribe, link.getVersion); return link; }
