import { DrivePad } from '../components/DrivePad';
import { MockControls } from '../components/MockControls';
import { Telemetry } from '../components/Telemetry';

export function DriveScreen() {
  return <div className="card"><h2>🎮 Drive</h2><Telemetry /><DrivePad /><MockControls /><p className="note">Hold a button to move. Let go and M-Bot stops. If the phone loses the robot, it stops by itself after a moment.</p></div>;
}
