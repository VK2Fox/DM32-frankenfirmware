.PHONY: test clean firmware
test:
	mkdir -p build
	$(CC) -std=c11 -Wall -Wextra -Werror -Ifirmware/storage firmware/storage/capacity.c tests/test_capacity.c -o build/test_capacity
	./build/test_capacity
firmware:
	@echo 'Hardware build disabled: upstream and flash map not verified.'; exit 1
clean:
	rm -rf build
