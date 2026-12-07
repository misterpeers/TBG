import random
import unittest

from TBG_Actions import calculate_shot_target


class MockPlayer:
    fitness = 80
    skills = {
        "decision_making": 90,
        "finishing": 90,
        "game_iq": 90,
        "composure": 100,
    }


PLAYER = MockPlayer()


def shot_target(is_free_kick=False, wall_positions=None, sx=90):
    return calculate_shot_target(
        "ltr",
        is_free_kick,
        110,
        PLAYER,
        {},
        1.0,
        sx,
        wall_positions,
    )


class TestShotTargetLogic(unittest.TestCase):
    def test_zone_within_bounds(self):
        zone = shot_target()
        self.assertTrue(0 <= zone[0] <= 4)
        self.assertTrue(0 <= zone[1] <= 2)

    def test_free_kick_excludes_wall(self):
        random.seed(42)
        wall = [(2, 0), (2, 1), (2, 2)]
        zone = shot_target(is_free_kick=True, wall_positions=wall)
        self.assertNotIn(zone, wall)

    def test_far_shot_behavior(self):
        zone = shot_target(sx=20)
        self.assertIsInstance(zone, tuple)
        self.assertEqual(len(zone), 2)


if __name__ == "__main__":
    unittest.main()
