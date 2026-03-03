import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Your achievements data
achievements = {
    "Dlvl:1": 0.0,
    "Dlvl:2": 0.015392269075361172,
    "Dlvl:3": 0.017539535798967013,
    "Dlvl:4": 0.021221378364235505,
    "Dlvl:5": 0.026482449457437766,
    "Dlvl:6": 0.035428686118173014,
    "Dlvl:7": 0.04846098359243788,
    "Dlvl:8": 0.0695812141543123,
    "Dlvl:9": 0.09770935198701912,
    "Dlvl:10": 0.12558597019922987,
    "Dlvl:11": 0.1612677822768481,
    "Dlvl:12": 0.20612854836308672,
    "Dlvl:13": 0.2566039887664476,
    "Dlvl:14": 0.29247245425293333,
    "Dlvl:15": 0.30881240110986263,
    "Dlvl:16": 0.3249071349317381,
    "Dlvl:17": 0.34007883702829594,
    "Dlvl:18": 0.3526455577544006,
    "Dlvl:19": 0.3654881095022441,
    "Dlvl:20": 0.37895667923256743,
    "Dlvl:21": 0.39293747679675045,
    "Dlvl:22": 0.40832255575976223,
    "Dlvl:23": 0.4258360748858015,
    "Dlvl:24": 0.445181408701678,
    "Dlvl:25": 0.46637631565303056,
    "Dlvl:26": 0.5067605633802816,
    "Dlvl:27": 0.5543572044866264,
    "Dlvl:28": 0.6015648510382184,
    "Dlvl:29": 0.6465049415992812,
    "Dlvl:30": 0.6913110342176086,
    "Dlvl:31": 0.7101094299371864,
    "Dlvl:32": 0.7176456494828894,
    "Dlvl:33": 0.7232124894378948,
    "Dlvl:34": 0.7284405900470092,
    "Dlvl:35": 0.7327761924174481,
    "Dlvl:36": 0.7368528917489855,
    "Dlvl:37": 0.7421458943978863,
    "Dlvl:38": 0.7471321695760599,
    "Dlvl:39": 0.753731343283582,
    "Dlvl:40": 0.7610398408061306,
    "Dlvl:41": 0.76740810314648,
    "Dlvl:42": 0.7725338491295938,
    "Dlvl:43": 0.7771626297577855,
    "Dlvl:44": 0.7812567949554251,
    "Dlvl:45": 0.7858986134802957,
    "Dlvl:46": 0.7890256738822022,
    "Dlvl:47": 0.7929718875502008,
    "Dlvl:48": 0.7967408445768355,
    "Dlvl:49": 0.8018467495718222,
    "Dlvl:50": 0.8067964442444019,
    "Astral Plane": 0.8745866562925501,
    "You Ascend": 1.0,
    "Home 1": 0.3661126311920611,
    "Home 2": 0.5461852317697947,
    "Home 3": 0.5493249297123614,
    "Home 4": 0.561057980620522,
    "Home 5": 0.5655729909652877,
}


# Function to map achievements to dungeon branches
def get_branch(achievement_name):
    if achievement_name.startswith("Dlvl:"):
        level = int(achievement_name[5:])
        if level == 1:
            return "Dungeon Entry"
        elif 2 <= level <= 13:
            return "Dungeons of Doom"
        elif 14 <= level <= 17:
            return "The Quest"
        elif 18 <= level <= 22:
            return "Dungeons of Doom"
        elif 23 <= level <= 24:
            return "Medusa"
        elif level == 25 or level == 26:
            return "Castle"
        elif 27 <= level <= 32:
            return "Gehennom"
        elif 33 <= level <= 35:
            return "Vlad's Tower"
        elif 36 <= level <= 44:
            return "Gehennom"
        elif level == 45:
            return "Vibrating Square"
        elif 45 <= level <= 50:
            return "Sanctum"
        else:
            return "Unknown"
    elif achievement_name.startswith("Home"):
        return "The Quest"
    elif achievement_name == "Astral Plane":
        return "Astral Plane"
    elif achievement_name == "You Ascend":
        return "Ascended"
    else:
        return "Unknown"


# Color mapping for branches
branches_colors = {
    "Dungeon Entry": "lightblue",
    "Dungeons of Doom": "blue",
    "Sokoban": "cyan",
    "The Quest": "green",
    "Medusa": "yellow",
    "Castle": "orange",
    "Gehennom": "red",
    "Vlad's Tower": "purple",
    "Wizard's Tower": "magenta",
    "Vibrating Square": "brown",
    "Sanctum": "black",
    "Astral Plane": "gold",
    "Ascended": "gold",
    "Unknown": "grey",
}


def plot_achievements(achievements_dict):
    # Get the achievements and their values
    achievement_names = list(achievements_dict.keys())
    values = [achievements_dict[name] for name in achievement_names]

    # Sort achievements by value
    sorted_achievements = sorted(
        zip(achievement_names, values), key=lambda x: x[1], reverse=True
    )
    achievement_names, values = zip(*sorted_achievements)

    # Get branches and colors
    branches = [get_branch(name) for name in achievement_names]
    colors = [branches_colors.get(branch, "grey") for branch in branches]

    # Modify labels to include branch names
    labels = [f"{name} ({branch})" for name, branch in zip(achievement_names, branches)]

    # Create the plot
    plt.figure(figsize=(6, 10))
    y_pos = range(len(achievement_names))
    plt.barh(y_pos, values, color=colors)
    plt.yticks(y_pos, labels)
    plt.xlabel("Win Rate")
    plt.ylabel("Achievement")
    plt.title("Win Rate by Achievement")

    # Create a legend and place it inside the plot box
    unique_branches = list(set(branches))
    handles = [
        mpatches.Patch(color=branches_colors.get(branch, "grey"), label=branch)
        for branch in unique_branches
    ]
    plt.legend(
        handles=handles, loc="upper right", bbox_to_anchor=(1, 1), borderaxespad=0.0
    )

    plt.tight_layout()
    plt.show()


# Call the function to plot
plot_achievements(achievements)
