import unittest
from unittest.mock import patch

import vexa_activity as activity


class ArenaActivityTests(unittest.TestCase):
    def test_snapshot_records_no_personal_data_and_expires(self):
        with patch.object(activity, "LAST_USE", None):
            self.assertEqual(activity.snapshot(100000)["groups"], {})
            activity.mark_use(99900)
            self.assertEqual(activity.snapshot(100000), {"schema": 1, "groups": {"main": 99900}})
            self.assertEqual(activity.snapshot(99900 + 86401)["groups"], {})
