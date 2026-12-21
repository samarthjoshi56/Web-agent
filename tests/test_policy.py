from web_agent.policy import APPROVAL, AUTO, DENY, classify


def test_file_creation_is_automatic():
    assert classify({"type": "write_file", "args": {"path": "new.txt"}})[0] == AUTO


def test_credential_file_write_requires_approval():
    assert classify({"type": "write_file", "args": {"path": ".env"}})[0] == APPROVAL


def test_command_execution_requires_approval():
    assert classify({"type": "run_command", "args": {"argv": ["pytest"]}})[0] == APPROVAL


def test_unknown_executable_requires_approval_instead_of_being_denied():
    assert classify({"type": "run_command", "args": {"argv": ["my-custom-tool", "--version"]}})[0] == APPROVAL


def test_absolute_executable_path_requires_approval():
    assert classify({"type": "run_command", "args": {"argv": ["/usr/bin/python3", "--version"]}})[0] == APPROVAL


def test_read_only_git_is_automatic():
    assert classify({"type": "run_command", "args": {"argv": ["git", "status"]}})[0] == AUTO


def test_git_mutation_requires_approval():
    assert classify({"type": "run_command", "args": {"argv": ["git", "branch", "-D", "main"]}})[0] == APPROVAL


def test_remote_push_requires_exact_approval():
    assert classify({"type": "run_command", "args": {"argv": ["git", "push", "origin", "main"]}})[0] == APPROVAL


def test_package_install_requires_approval():
    assert classify({"type": "run_command", "args": {"argv": ["pip", "install", "fastapi"]}})[0] == APPROVAL


def test_shell_operator_is_passed_as_literal_argument_and_requires_approval():
    assert classify({"type": "run_command", "args": {"argv": ["grep", "|", "file.txt"]}})[0] == APPROVAL


def test_nul_byte_is_denied():
    assert classify({"type": "run_command", "args": {"argv": ["python3", "\\x00"]}})[0] == DENY
