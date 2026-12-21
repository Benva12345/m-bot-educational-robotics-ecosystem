#pragma once
namespace factory {
// Blocking production self-test (feeds the watchdog). Never returns: ends by waiting for the button, then restarts.
[[noreturn]] void run();
}
