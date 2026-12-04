.PHONY: test clean firmware audit
test:
	mkdir -p build
	$(CC) -std=c11 -Wall -Wextra -Werror -Ifirmware/storage firmware/storage/capacity.c tests/test_capacity.c -o build/test_capacity
	./build/test_capacity
	$(CC) -std=c11 -Wall -Wextra -Werror -Ifirmware/storage firmware/storage/layout.c tests/test_layout.c -o build/test_layout
	./build/test_layout
	python3 tests/contact_fixture.py
	$(CC) -std=c11 -Wall -Wextra -Werror -Ifirmware/storage firmware/storage/contact_db.c tests/test_contact_db.c -o build/test_contact_db
	./build/test_contact_db build/contacts.ffc
audit:
	python3 tools/audit_limits.py
firmware:
	@echo 'Hardware build disabled: flash allocation and baseline build not verified.'; exit 1
clean:
	rm -rf build
