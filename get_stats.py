import nle.dataset as nld
from tqdm import tqdm
import pandas as pd


def setup_dataset(path_to_nld_nao_data):
    # concatenate the path to the dbfilename
    dbfilename = path_to_nld_nao_data + "/nld-nao-unzipped" + "/ttyrecs_nao.db"

    print(dbfilename)

    if not nld.db.exists(dbfilename):
        # Create the db and add the directory
        nld.db.create(dbfilename)
        nld.add_altorg_directory(
            path_to_nld_nao_data + "/nld-nao-unzipped", "nld-nao-dataset", dbfilename
        )

    # Create a connection to specify the database to use
    db_conn = nld.db.connect(filename=dbfilename)

    # Then you can inspect the number of games in each dataset:
    print(
        f'"NLD NAO" Dataset has {nld.db.count_games("nld-nao-dataset", conn=db_conn)} games.'
    )

    return dbfilename, db_conn


def main(argv):

    base_path = argv[1]
    dbfilename, db_conn = setup_dataset(base_path)

    dataset = nld.TtyrecDataset(
        "nld-nao-dataset",
        batch_size=1,
        dbfilename=dbfilename,
    )

    # You can now use db_conn to perform SQL queries.
    # For example:
    # df = pd.read_sql_query("SELECT * FROM xlog LIMIT 5", db_conn) # Assuming 'xlog' is a table name, adjust as needed
    # print(df.head())

    print("\nAttempting to execute example query...")
    # Example Query: Get average experience level and dungeon level for the first 10 games
    # of all players, excluding games where experience level > 10 within those 10 games.
    # IMPORTANT: Table name 'xlog' and column names 'name', 'starttime', 
    # 'points', and 'maxdepth' are assumptions. You may need to adjust them.
    # 'points' is assumed to represent experience level.
    # 'maxdepth' is assumed to represent the deepest dungeon level reached.

    query = """
    WITH PlayerGameRank AS (
        SELECT
            name AS player_name,
            points AS experience_level, -- Assumed column for experience points/level
            maxdepth AS dungeon_level,  -- Assumed column for max dungeon level reached
            starttime,                  -- Assumed column for game start timestamp (for ordering)
            ROW_NUMBER() OVER(PARTITION BY name ORDER BY starttime ASC) as game_rank
        FROM
            xlog -- ASSUMED table name, might be 'nld_nao_xlog' or similar
    ),
    FirstTenGamesFiltered AS (
        SELECT
            player_name,
            experience_level,
            dungeon_level
        FROM
            PlayerGameRank
        WHERE
            game_rank <= 10
            AND experience_level <= 10 -- Exclude games where player achieved > L10 experience
    )
    SELECT
        player_name,
        AVG(experience_level) AS avg_experience_level,
        AVG(dungeon_level) AS avg_dungeon_level,
        COUNT(*) AS num_games_in_average
    FROM
        FirstTenGamesFiltered
    GROUP BY
        player_name
    HAVING
        COUNT(*) > 0; -- Only include players with qualifying games
    """

    try:
        df_stats = pd.read_sql_query(query, db_conn)
        if not df_stats.empty:
            print("Query successful. Sample results:")
            print(df_stats.head())
        else:
            print("Query executed, but no data returned. This could be due to:")
            print("  - No games matching the criteria.")
            print("  - Incorrect table/column names in the query (assumed 'xlog' table with 'name', 'starttime', 'points', 'maxdepth').")
            print("  - The database being empty or not containing the expected data.")
        
        # You can further inspect your schema with queries like:
        # tables_df = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table';", db_conn)
        # print("\nAvailable tables:\n", tables_df)
        # if 'xlog' in tables_df['name'].values:
        #     xlog_schema_df = pd.read_sql_query("PRAGMA table_info(xlog);", db_conn)
        #     print("\nSchema for 'xlog' table:\n", xlog_schema_df)

    except pd.io.sql.DatabaseError as e:
        print("\nError executing SQL query: {e}")
        print("Please check the following:")
        print("  1. The table name (assumed 'xlog') and column names (assumed 'name', 'starttime', 'points', 'maxdepth') in the query.")
        print("  2. Ensure the database file contains the necessary tables and data.")
        print("  You can list tables with: pd.read_sql_query(\"SELECT name FROM sqlite_master WHERE type='table';\", db_conn)")
    except Exception as e:
        print("\nAn unexpected error occurred: {e}")

    
    
import sys

if __name__ == "__main__":
    main(sys.argv)
