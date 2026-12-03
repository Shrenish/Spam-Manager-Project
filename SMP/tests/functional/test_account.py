import unittest

from tests.util import *


class AccountSMPTest(SMPTestBase):
    # test bob which has access to everything
    def test_ping(self):
        self.check_smp("ping", "bob", code=200, exit_code=0)

    def test_pong(self):
        self.check_smp("pong", "bob", input=msg, code=200, exit_code=0)

    def test_check(self):
        self.check_smp("check", "bob", input=msg, code=200)

    def test_report(self):
        self.check_smp("report", "bob", input=msg, code=200, exit_code=0)

    def test_whitelist(self):
        self.check_smp("whitelist", "bob", input=msg, code=200, exit_code=0)

    def test_info(self):
        self.check_smp("info", "bob", input=msg, code=200, exit_code=0)

    # test alice which does not has access to anything
    # Error should be 403 Forbidden
    def test_ping_forbidden(self):
        self.check_smp("ping", "alice", code=403, exit_code=1)

    def test_pong_forbidden(self):
        self.check_smp("pong", "alice", input=msg, code=403, exit_code=1)

    def test_check_forbidden(self):
        self.check_smp("check", "alice", input=msg, code=403, exit_code=1)

    def test_report_forbidden(self):
        self.check_smp("report", "alice", input=msg, code=403, exit_code=1)

    def test_whitelist_forbidden(self):
        self.check_smp("whitelist", "alice", input=msg, code=403, exit_code=1)

    def test_info_forbidden(self):
        self.check_smp("info", "alice", input=msg, code=403, exit_code=1)

    # test chuck which does tries to steal bob's account but has the wrong key
    # Error should be 401 Unauthorized
    def test_ping_unauthorized(self):
        self.check_smp("ping", "chuck", code=401, exit_code=1)

    def test_pong_unauthorized(self):
        self.check_smp("pong", "chuck", input=msg, code=401, exit_code=1)

    def test_check_unauthorized(self):
        self.check_smp("check", "chuck", input=msg, code=401, exit_code=1)

    def test_report_unauthorized(self):
        self.check_smp("report", "chuck", input=msg, code=401, exit_code=1)

    def test_whitelist_unauthorized(self):
        self.check_smp("whitelist", "chuck", input=msg, code=401, exit_code=1)

    def test_info_unauthorized(self):
        self.check_smp("info", "chuck", input=msg, code=401, exit_code=1)

    # test dan account, which has some access
    def test_ping_combo(self):
        self.check_smp("ping", "dan", code=200, exit_code=0)

    def test_pong_combo(self):
        self.check_smp("pong", "dan", input=msg, code=403, exit_code=1)

    def test_check_combo(self):
        self.check_smp("check", "dan", input=msg, code=200)

    def test_report_combo(self):
        self.check_smp("report", "dan", input=msg, code=200, exit_code=0)

    def test_whitelist_combo(self):
        self.check_smp("whitelist", "dan", input=msg, code=403, exit_code=1)

    def test_info_combo(self):
        self.check_smp("info", "dan", input=msg, code=403, exit_code=1)

    # test anonymous account, which should is not currently set up in the server
    def test_ping_anonymous(self):
        self.check_smp("ping", None, code=403, exit_code=1)

    def test_pong_anonymous(self):
        self.check_smp("pong", None, input=msg, code=403, exit_code=1)

    def test_check_anonymous(self):
        self.check_smp("check", None, input=msg, code=403, exit_code=1)

    def test_report_anonymous(self):
        self.check_smp("report", None, input=msg, code=403, exit_code=1)

    def test_whitelist_anonymous(self):
        self.check_smp("whitelist", None, input=msg, code=403, exit_code=1)

    def test_info_anonymous(self):
        self.check_smp("info", None, input=msg, code=403, exit_code=1)


class AnonymousSMPTest(SMPTestBase):
    """Test accounts with no access or password file set-up. And test
    anonymous default access.
    """

    access_file = None
    password_file = None

    def test_ping(self):
        self.check_smp("ping", None, code=200, exit_code=0)

    def test_pong(self):
        self.check_smp("pong", None, input=msg, code=200, exit_code=0)

    def test_check(self):
        self.check_smp("check", None, input=msg, code=200)

    def test_report(self):
        self.check_smp("report", None, input=msg, code=200, exit_code=0)

    def test_whitelist(self):
        # anonymous account are not allowed to whitelist by default
        self.check_smp("whitelist", None, input=msg, code=403, exit_code=1)

    def test_info(self):
        self.check_smp("info", None, input=msg, code=200, exit_code=0)


def suite():
    """Gather all the tests from this module in a test suite."""
    test_suite = unittest.TestSuite()
    test_suite.addTest(unittest.makeSuite(AccountSMPTest))
    test_suite.addTest(unittest.makeSuite(AnonymousSMPTest))
    return test_suite


if __name__ == "__main__":
    unittest.main()
