import unittest

from tutor.components.gamification import BADGES, TOTAL_MODULES
from tutor.curriculum_catalog import CORE_MODULES, LEARNING_PATHS, NAV_OPTIONS


class CurriculumCatalogTests(unittest.TestCase):
    def test_core_module_progress_count_matches_dashboard_catalog(self):
        core_keys = [module[4] for module in CORE_MODULES]
        self.assertEqual(TOTAL_MODULES, len(CORE_MODULES))
        self.assertEqual(len(core_keys), len(set(core_keys)))
        self.assertTrue(set(core_keys).issubset(BADGES))
        self.assertTrue(all(module[5] in NAV_OPTIONS for module in CORE_MODULES))

    def test_additional_learning_paths_are_listed_and_navigable(self):
        navigation_targets = [path[4] for path in LEARNING_PATHS]
        self.assertTrue(navigation_targets)
        self.assertEqual(len(navigation_targets), len(set(navigation_targets)))
        self.assertTrue(all(target in NAV_OPTIONS for target in navigation_targets))
        self.assertEqual(len(NAV_OPTIONS), len(set(NAV_OPTIONS)))


if __name__ == "__main__":
    unittest.main()
