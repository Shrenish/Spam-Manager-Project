import unittest

try:
    import configparser as ConfigParser
except ImportError:
    import ConfigParser

from tests.util import *

try:
    import MySQLdb

    has_mysql = True
except ImportError:
    has_mysql = False

schema = """
    CREATE TABLE IF NOT EXISTS `%s` (
    `digest` char(40) default NULL,
    `r_count` int(11) default NULL,
    `wl_count` int(11) default NULL,
    `r_entered` datetime default NULL,
    `wl_entered` datetime default NULL,
    `r_updated` datetime default NULL,
    `wl_updated` datetime default NULL,
    PRIMARY KEY  (`digest`)
    )
"""


@unittest.skipIf(not os.path.exists("./test.conf"), "test.conf is not available")
@unittest.skipIf(not has_mysql, "MySQLdb library not available")
class MySQLdbSMPTest(SMPTest, SMPTestBase):
    """Test the mysql engine."""

    dsn = None
    engine = "mysql"

    @classmethod
    def setUpClass(cls):
        conf = ConfigParser.ConfigParser()
        conf.read("./test.conf")
        table = conf.get("test", "table")
        db = MySQLdb.Connect(
            host=conf.get("test", "host"),
            user=conf.get("test", "user"),
            passwd=conf.get("test", "passwd"),
            db=conf.get("test", "db"),
        )
        c = db.cursor()
        c.execute(schema % table)
        c.close()
        db.close()
        cls.dsn = "%s,%s,%s,%s,%s" % (
            conf.get("test", "host"),
            conf.get("test", "user"),
            conf.get("test", "passwd"),
            conf.get("test", "db"),
            conf.get("test", "table"),
        )
        super(MySQLdbSMPTest, cls).setUpClass()

    @classmethod
    def tearDownClass(cls):
        super(MySQLdbSMPTest, cls).tearDownClass()
        try:
            conf = ConfigParser.ConfigParser()
            conf.read("./test.conf")
            table = conf.get("test", "table")
            db = MySQLdb.Connect(
                host=conf.get("test", "host"),
                user=conf.get("test", "user"),
                passwd=conf.get("test", "passwd"),
                db=conf.get("test", "db"),
            )
            c = db.cursor()
            c.execute("DROP TABLE %s" % table)
            c.close()
            db.close()
        except:
            pass


class ThreadsMySQLdbSMPTest(MySQLdbSMPTest):
    """Test the mysql engine with threads activated."""

    threads = "True"
    max_threads = "0"


class BoundedThreadsMySQLdbSMPTest(MySQLdbSMPTest):
    """Test the mysql engine with threads and DBConnections set."""

    threads = "True"
    max_threads = "0"
    db_connections = "10"


class MaxThreadsMySQLdbSMPTest(MySQLdbSMPTest):
    """Test the mysql engine with threads and MaxThreads set."""

    threads = "True"
    max_threads = "10"


class BoundedMaxThreadsMySQLdbSMPTest(MySQLdbSMPTest):
    """Test the mysql engine with threads, MaxThreads and DBConnections set."""

    threads = "True"
    max_threads = "10"
    db_connections = "10"


class ProcessesMySQLdbSMPTest(MySQLdbSMPTest):
    processes = "True"
    max_processes = "10"


class PreForkMySQLdbSMPTest(MySQLdbSMPTest):
    prefork = "4"


def suite():
    """Gather all the tests from this module in a test suite."""
    test_suite = unittest.TestSuite()
    test_suite.addTest(unittest.makeSuite(MySQLdbSMPTest))
    test_suite.addTest(unittest.makeSuite(ThreadsMySQLdbSMPTest))
    test_suite.addTest(unittest.makeSuite(BoundedThreadsMySQLdbSMPTest))
    test_suite.addTest(unittest.makeSuite(MaxThreadsMySQLdbSMPTest))
    test_suite.addTest(unittest.makeSuite(BoundedMaxThreadsMySQLdbSMPTest))
    test_suite.addTest(unittest.makeSuite(ProcessesMySQLdbSMPTest))
    test_suite.addTest(unittest.makeSuite(PreForkMySQLdbSMPTest))
    return test_suite


if __name__ == "__main__":
    unittest.main()
