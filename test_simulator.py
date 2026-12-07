import unittest

from TBG_Simulator import MatchSimulator, PITCH_LENGTH, PITCH_WIDTH


class MatchSimulatorTests(unittest.TestCase):
    def test_match_runs_to_full_time_and_tracks_goals(self):
        match = MatchSimulator(minutes=8, home_name="Home", away_name="Away", seed=7)
        self.assertEqual(len(match.teams[0].players), 11)
        self.assertEqual(len(match.teams[1].players), 11)

        while not match.complete:
            match.step()

        self.assertEqual(match.minute, 8)
        self.assertTrue(any(event.kind == "halftime" for event in match.events))
        self.assertEqual(
            sum(match.scores),
            sum(event.kind == "goal" for event in match.events),
        )
        for team_stats in match.stats:
            self.assertLessEqual(team_stats["shots_on_target"], team_stats["shots"])
        self.assertEqual(match.events[-1].kind, "fulltime")
        for team_positions in match.positions:
            for x, y in team_positions:
                self.assertTrue(0 <= x <= PITCH_LENGTH)
                self.assertTrue(0 <= y <= PITCH_WIDTH)

    def test_full_length_match_reaches_90_and_switches_sides(self):
        match = MatchSimulator(minutes=90, seed=10)
        while not match.complete:
            match.step()

        self.assertEqual(match.minute, 90)
        self.assertEqual(match.directions, [-1, 1])
        self.assertEqual(match.events[-1].kind, "fulltime")

    def test_seed_reproduces_the_same_match(self):
        first = MatchSimulator(minutes=12, seed=91)
        second = MatchSimulator(minutes=12, seed=91)
        while not first.complete:
            first.step()
            second.step()

        self.assertEqual(first.result, second.result)
        self.assertEqual(
            [event.text for event in first.events],
            [event.text for event in second.events],
        )

    def test_restart_clears_clock_score_and_stats(self):
        match = MatchSimulator(minutes=6, seed=5)
        for _ in range(4):
            match.step()
        match.restart()

        self.assertEqual(match.minute, 0)
        self.assertEqual(match.scores, [0, 0])
        self.assertEqual(match.stats[0]["shots"], 0)
        self.assertEqual(match.stats[1]["passes"], 0)
        self.assertEqual(match.events[-1].kind, "kickoff")

    def test_invalid_match_length_and_duplicate_names_are_rejected(self):
        with self.assertRaises(ValueError):
            MatchSimulator(minutes=1)
        with self.assertRaises(ValueError):
            MatchSimulator(minutes=10, home_name="Same", away_name="same")
        with self.assertRaises(ValueError):
            MatchSimulator(minutes=10, home_name=" ")

    def test_one_requested_team_name_is_preserved(self):
        match = MatchSimulator(minutes=4, home_name="  Home  ", seed=2)
        self.assertEqual(match.teams[0].name, "Home")
        self.assertNotEqual(match.teams[0].name, match.teams[1].name)


if __name__ == "__main__":
    unittest.main()
