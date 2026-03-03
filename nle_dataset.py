import nle.dataset as nld
from tqdm import tqdm

# 1. Get the paths for your unzipped datasets
path_to_nld_nao_data = (
    "/Users/davidepaglieri/Desktop/repos/diff_history/nld-nao/nld-nao-unzipped"
)

# 2. Chose a database name/path. By default, most methods with use nld.db.DB (='ttyrecs.db')
dbfilename = "ttyrecs_nao.db"

if not nld.db.exists(dbfilename):
    # 3. Create the db and add the directory
    nld.db.create(dbfilename)
    nld.add_altorg_directory(path_to_nld_nao_data, "nld-nao-dataset", dbfilename)

# Create a connection to specify the database to use
db_conn = nld.db.connect(filename=dbfilename)

# Then you can inspect the number of games in each dataset:
print(
    f"\"NLD NAO\" Dataset has {nld.db.count_games('nld-nao-dataset', conn=db_conn)} games."
)

stop_line = (
    "-------------------------------------------------------------------------------"
)

dataset = nld.TtyrecDataset(
    "nld-nao-dataset",
    dbfilename=dbfilename,
)

dataset = nld.TtyrecDataset(
    "nld-nao-dataset",
    batch_size=1,
    seq_length=100,
    dbfilename=dbfilename,
    # gameids=[],  # Not sure why uncommenting this line breaks the code.
)

gameids = dataset._gameids


def get_dlvl(string):
    dlvl = string.split("$")[0]
    return dlvl


def clean_string(s):
    to_remove = ["!", ".", "--", "More"]
    for substring in to_remove:
        s = s.replace(substring, "")
    return s


def get_timestep(stats):
    """stats is of the form:
    Dlvl:1 $:9 HP:56(56) Pw:21(21) AC:1 Xp:6/429 T:9680 Weak
    Where T:9680 is the timestep
    """
    timestep = stats.split("T:")[1].split(" ")[0]
    return timestep


ascensions = []
corrupted_games = []

for iter, gameid in tqdm(enumerate(gameids)):
    if iter > 20000:
        break
    dataset = nld.TtyrecDataset(
        "nld-nao-dataset",
        batch_size=1,
        seq_length=100,
        dbfilename=dbfilename,
        gameids=[gameid],  # Not sure why uncommenting this line breaks the code.
    )

    lvls = set()
    msgs = set()
    finished = False

    with open(f"games_nao/game_{gameid}.txt", "a") as f:
        for idx, mb in enumerate(dataset):
            if not finished:
                for i in range(len(mb["done"][0]) - 1):
                    chars = mb["tty_chars"][0, i]
                    message = "".join([chr(c) for c in chars[0]])

                    if stop_line in message:
                        f.write(f"{gameid} CORRUPTED\n")
                        print(gameid, "CORRUPTED")
                        finished = True
                        corrupted_games.append(gameid)
                        break

                    # Split the message with "  " and get all the elements
                    messages = message.split("  ")
                    # strip the message from any "." or "!" or "--More--
                    messages = [clean_string(m) for m in messages]

                    for m in messages:
                        if m not in msgs:
                            f.write(f"{m}\n")
                            msgs.add(m)

                    stats = "".join([chr(c) for c in chars[23]])

                    if "$" in stats:
                        lvl = get_dlvl(stats)
                        if lvl not in lvls:
                            f.write(f"LVL: {lvl}\n")
                            lvls.add(lvl)

                    if "You die" in message:
                        print(gameid, "DEATH")
                        timestep = get_timestep(stats)
                        f.write(f"You died at timestep: {timestep}\n")
                        finished = True
                        break
                    elif "You ascend" in message:
                        print(gameid, "********ASCENSION******")
                        timestep = get_timestep(stats)
                        f.write(f"You ascended at timestep: {timestep}\n")
                        ascensions.append(gameid)
                        finished = True
                        break
                    elif "Do you want your possessions identified?" in message:
                        print(gameid, "QUIT or DIED")
                        finished = True
                        break

print("ascensions", ascensions)
print("corrupted", corrupted_games, len(corrupted_games))

# Write ascensions to file
with open("ascensions.txt", "w") as f:
    for asc in ascensions:
        f.write(f"{asc}\n")
