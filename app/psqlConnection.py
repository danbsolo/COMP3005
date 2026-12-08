import psycopg2
import json
from  datetime import datetime, timezone, date, time

# NOTE: Assumptions
## In general, this code assumes the appropriate IDs exist, such memberID, groupClassID, etc.

# TODO: Separate functions by class

class PSQL_Connection:
    def __init__(self, host, database, user, password, port):
        # Connect Python to the local postgresql server
        self.conn = psycopg2.connect(
            host=host,
            database=database,
            user=user,
            password=password,
            port=port
        )

        # Create a cursor for executing statements and fetching their results
        self.cur = self.conn.cursor()

    def userRegistration(self, name, dateOfBirth, gender, email, targetWeight, height):
        self.cur.execute("INSERT INTO Member (name, dateOfBirth, gender, email, targetWeight, height) \
                          VALUES (%s, %s, %s, %s, %s, %s)",
                          (name, dateOfBirth, gender, email, targetWeight, height))

    # Commit all changes and close
    def close(self):
        self.conn.commit()
        self.cur.close()
        self.conn.close()


def getCreds():
    with open("creds.json", "r") as f:
        creds = json.load(f)
    return creds["HOST"], creds["DATABASE"], creds["USER"], creds["PASSWORD"], creds["PORT"]


if __name__ == "__main__":
    psql = PSQL_Connection(*getCreds())
    
    psql.cur.execute("SELECT * FROM Member;")
    print(psql.cur.fetchone())

    psql.close()
    