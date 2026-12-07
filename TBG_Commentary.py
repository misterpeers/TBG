import random

class CommentaryBuilder:

    TEMPLATES = {
        "goal": {
            "late": [
                "Late goal! {team} scores in the final moments!"
            ],
            "player": [
                "Goal! {player} finds the net for {team}.",
                "{player} scores for {team}!",
                "{team} takes the lead through {player}."
            ],
            "team": [
                "{team} scores!",
                "Goal for {team}!",
                "{team} finds the net!"
            ]
        },
        "save": {
            "rebounded into play": [
                "{keeper} makes the save, but the ball rebounds back into play!",
                "A sharp stop by {keeper}, but it's still alive!",
                "{team}'s keeper keeps it out — but danger remains!"
            ],
            "held by keeper": [
                "{keeper} makes a confident save and holds onto it.",
                "Safe hands from {keeper} — no rebound.",
                "{team}'s keeper gathers the ball securely."
            ],
            "deflected for corner": [
                "{keeper} tips it wide — corner kick!",
                "Great reflexes from {keeper}, deflecting it out for a corner.",
                "{team}'s keeper pushes it behind — corner coming up."
            ],
            "default": [
                "{keeper} makes a solid save.",
                "{team}'s keeper denies the attempt.",
                "Shot stopped by {keeper}."
            ]
        },
        "corner_kick": [
            "Corner kick to {team}.",
            "{team} wins a corner."
        ],
        "yellow_card": [
            "The referee shows a yellow card to {player} of {team}.",
            "Yellow card given to {player} of {team}.",
            "{player} receives a yellow card for {team}."
        ],
        "red_card": {
            "second_yellow": [
                "{player} receives a second yellow for {team} and is sent off.",
                "Off! {player} receives a second yellow for {team}."
            ],
            "straight": [
                "Straight red! {player} is sent off for {team}.",
                "Off! {player} is sent off for {team}."
            ]
        },
        "added_time": [
            "The fourth official announces {minutes} minutes of added time."
        ],
        "kick_off": [
            "{team} gets us underway!"
        ],
        "half_time": [
            "The referee blows for half time."
        ],
        "full_time": [
            "That's the final whistle! The match is over."
        ],
        "penalty": [
            "Penalty awarded to {team}!"
        ],
        "goal_kick": [
            "Goal kick for {team}, gaining {yards} yards."
        ],
        "progression": [
            "{team} moves forward {yards} yards.",
            "{team} makes a move up the field."
        ],
        "retention": [
            "{team} loses {yards} yards but keeps possession.",
            "{team} retains the ball under pressure."
        ],
        "tackle": [
            "{team} executes a clean tackle.",
            "Strong challenge by {team}.",
            "{team} wins the ball back."
        ],
        "interception": [
            "{team} intercepts the pass and regains control."
        ],
        "foul_on_defence": [
            "{team} commits a foul on the defending side."
        ],
        "foul_on_offence": [
            "{team} is fouled while attacking."
        ],
        "attendance": [
            "Today's attendance is {minutes}."
        ],
        "test": [
            "This is a test event."
        ],
        "unknown": [
            "Unknown event."
        ]
    }

    def __init__(self, event):
        self.event = event

    def build(self):
        action = (self.event.action or "unknown").replace(" ", "_").lower()
        templates = self.TEMPLATES.get(action, self.TEMPLATES["unknown"])
        return self.generate_commentary(action, templates)

    def generate_commentary(self, action, templates):
        # Special handling for goal
        if action == "goal":
            if self.is_late_event():
                return random.choice(templates["late"]).format(team=self.event.team_name)
            options = templates["player"] + templates["team"]
            return random.choice(options).format(
                player=self.event.player or "",
                team=self.event.team_name or ""
            )

        # Special handling for save
        if action == "save":
            outcome = (self.event.secondary_action or "").lower()
            options = templates.get(outcome, templates["default"])
            return random.choice(options).format(
                keeper=self.event.player or "the goalkeeper",
                team=self.event.team_name or "the team"
            )

        # Special handling for red card
        if action == "red_card":
            second_yellow = getattr(self.event, "info_1", False)
            key = "second_yellow" if second_yellow else "straight"
            options = templates[key]
            return random.choice(options).format(
                player=self.event.player or "a player",
                team=self.event.team_name or ""
            )

        # Generic case
        if isinstance(templates, list):
            return random.choice(templates).format(
                player=self.event.player or "",
                team=self.event.team_name or "",
                minutes=getattr(self.event, "info_1", ""),
                yards=abs(getattr(self.event, "yards_gained", 0))
            )

        return "Unknown event."

    def is_late_event(self):
        return self.event.minute >= 85

