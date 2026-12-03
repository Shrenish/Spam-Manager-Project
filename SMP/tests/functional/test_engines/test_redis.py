import unittest

try:
    import redis

    has_redis = True
except ImportError:
    has_redis = False

from tests.util import *


@unittest.skipIf(not has_redis, "redis library not available")
class RedisSMPTest(SMPTest, SMPTestBase):
    """Test the redis engine"""

    dsn = "localhost,,,10"
    engine = "redis"

    @classmethod
    def tearDownClass(cls):
        super(RedisSMPTest, cls).tearDownClass()
        redis.StrictRedis(db=10).flushdb()


class ThreadsRedisSMPTest(RedisSMPTest):
    """Test the redis engine with threads activated."""

    threads = "True"


class MaxThreadsRedisSMPTest(RedisSMPTest):
    """Test the gdbm engine with with maximum threads."""

    threads = "True"
    max_threads = "10"


class PreForkRedisSMPTest(RedisSMPTest):
    """Test the redis engine with threads activated."""

    prefork = "4"


def suite():
    """Gather all the tests from this module in a test suite."""
    test_suite = unittest.TestSuite()
    test_suite.addTest(unittest.makeSuite(RedisSMPTest))
    test_suite.addTest(unittest.makeSuite(ThreadsRedisSMPTest))
    test_suite.addTest(unittest.makeSuite(MaxThreadsRedisSMPTest))
    test_suite.addTest(unittest.makeSuite(PreForkRedisSMPTest))
    return test_suite


if __name__ == "__main__":
    unittest.main()
