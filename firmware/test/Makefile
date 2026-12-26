# Host unit tests for the pure-logic headers (no Arduino needed).
test: test_logic
	./test_logic
test_logic: test_logic.cpp ../mbot/protocol.h ../mbot/battery_logic.h ../mbot/motion_logic.h ../mbot/arm_logic.h
	g++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -o $@ test_logic.cpp
clean:
	rm -f test_logic
