import json

milestone = json.load(open("milestones.json"))

achievements = {}

for key, value in milestone.items():
    winrate = value["ascended"] / value["count"]
    achievements[key] = winrate

json.dump(achievements, open("achievements.json", "w"), indent=4)
