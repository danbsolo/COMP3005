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


    # Print each result line by line for simple viewing
    def printResultsLineByLine(self):
        while result := self.cur.fetchone():
            print(result)

    def getAllMembers(self):
        self.cur.execute("SELECT * FROM Member")
        self.printResultsLineByLine()

    def getMemberID(self, email):
        self.cur.execute("SELECT memberID FROM Member WHERE email = %s", (email,))
        if memberIDTuple := self.cur.fetchone():
            return memberIDTuple[0]
        # else, return None

    def getAllHealthHistory(self):
        self.cur.execute("SELECT * FROM HealthHistory")
        self.printResultsLineByLine()            

    def userRegistration(self, dateOfBirth, gender, email, targetWeight, height):
        self.cur.execute("INSERT INTO Member (dateOfBirth, gender, email, targetWeight, height) \
                          VALUES (%s, %s, %s, %s, %s)",
                          (dateOfBirth, gender, email, targetWeight, height))

    def profileManagementTargetWeight(self, email, targetWeight):
        self.cur.execute("UPDATE Member SET targetWeight = %s WHERE email = %s", (targetWeight, email))

    def profileManagementHealthMetric(self, email, weight, heartRate):
        self.cur.execute("SELECT memberID FROM Member WHERE email = %s", (email,))

        if memberID := self.cur.fetchone()[0]:
            self.cur.execute("INSERT INTO HealthHistory (memberID, weight, heartRate) \
                            VALUES (%s, %s, %s)",
                            (memberID, weight, heartRate))

    # TODO: Make this better coded so it only needs to call INSERT once
    # And probably coalesce with profileManagementHealthMetric code
    def healthHistoryMultiple(self, email, historyList):
        # historyList: [(weight, heartRate, timeOfSubmission), ...]
        if memberID := self.getMemberID(email):
            for item in historyList:
                self.cur.execute("INSERT INTO HealthHistory (memberID, weight, heartRate, timeOfSubmission) \
                                VALUES (%s, %s, %s, %s)",
                                (memberID, item[0], item[1], item[2]))

    def groupClassRegistration(self, email, groupClassID):
        memberID = self.getMemberID(email)
        
        # Then check if time slots permit with your current classes
        self.cur.execute(
            """
            SELECT gcOLD.groupClassID
            FROM GroupClassRegistration r
            JOIN GroupClass gcOLD ON gcOLD.groupClassID = r.groupClassID
            JOIN GroupClass gcNEW ON gcNEW.groupClassID = %s
            WHERE r.memberID = %s
            AND gcOLD.dayOfWeek = gcNEW.dayOfWeek
            AND gcOLD.startDate <= gcNEW.endDate
            AND gcNEW.startDate <= gcOLD.endDate
            AND gcOLD.startTime <  gcNEW.endTime
            AND gcNEW.startTime <  gcOLD.endTime
            LIMIT 1
            """,
            (groupClassID, memberID),
        )
        conflict = self.cur.fetchone()

        if conflict is not None:
            if conflict[0] == groupClassID:
                return False, "You are already registered for this class."
            return False, f"This class overlaps with class {conflict[0]}, which you are already registered for."
        try:
            self.cur.execute(
                "INSERT INTO GroupClassRegistration (memberID, groupClassID) VALUES (%s, %s)",
                (memberID, groupClassID),
            )
        except psycopg2.errors.RaiseException as errorMessage:
            return False, errorMessage.diag.message_primary

        return True, "Registered successfully."

    # NOTE: Names are assumed to be unique, even if that isn't a constraint in the database
    def memberLookup(self, name):
        self.cur.execute("SELECT memberID, targetWeight FROM ViewMemberSummary WHERE LOWER(name) = LOWER(%s)", (name,))
        results = self.cur.fetchone()
        if not results: return
        memberID, targetWeight = results

        self.cur.execute("SELECT weight, heartRate FROM HealthHistory " \
                        "WHERE memberID = %s ORDER BY timeOfSubmission DESC LIMIT 1",
                         (memberID,))
        results = self.cur.fetchone()
        if not results: return
        weight, heartRate = results

        return targetWeight, weight, heartRate


    def setAvailability(self, trainerID, startDate, endDate, startTime, endTime, dayOfWeek):
        if endDate < startDate:
            return False, "End date can't be before the start date."
        if endTime <= startTime:
            return False, "End time must be after the start time."

        self.cur.execute(
            """
            SELECT startDate, endDate, startTime, endTime
            FROM TrainerAvailability
            WHERE trainerID = %s
            AND dayOfWeek = %s
            AND startDate <= %s
            AND %s <= endDate
            AND startTime <  %s
            AND %s < endTime
            LIMIT 1
            """,
            (trainerID, dayOfWeek, endDate, startDate, endTime, startTime),
        )
        conflict = self.cur.fetchone()

        if conflict is not None:
            return False, (
                f"This overlaps your existing availability "
                f"({conflict[0]} to {conflict[1]}, {conflict[2]:%H:%M}-{conflict[3]:%H:%M})."
            )

        self.cur.execute(
            """
            INSERT INTO TrainerAvailability
                (trainerID, startDate, endDate, startTime, endTime, dayOfWeek)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (trainerID, startDate, endDate, startTime, endTime, dayOfWeek),
        )
        return True, "Availability added."

    def roomTrainerAssigning(self, roomID, groupClassID, trainerID):
        # Any class already in this room that overlaps the new class?
        self.cur.execute(
            """
            SELECT gcOLD.groupClassID
            FROM AssignedRoom ar
            JOIN GroupClass gcOLD ON gcOLD.groupClassID = ar.groupClassID
            JOIN GroupClass gcNEW ON gcNEW.groupClassID = %s
            WHERE ar.roomID = %s
            AND gcOLD.dayOfWeek = gcNEW.dayOfWeek
            AND gcOLD.startDate <= gcNEW.endDate
            AND gcNEW.startDate <= gcOLD.endDate
            AND gcOLD.startTime <  gcNEW.endTime
            AND gcNEW.startTime <  gcOLD.endTime
            LIMIT 1
            """,
            (groupClassID, roomID),
        )
        conflict = self.cur.fetchone()
        if conflict is not None:
            return False, f"Room {roomID} is already booked by class {conflict[0]} at that time."

        self.cur.execute(
            "INSERT INTO AssignedRoom (roomID, groupClassID, trainerID) VALUES (%s, %s)",
            (roomID, groupClassID, trainerID),
        )
        return True, "Room assigned."

    def classManagement(self, startDate, endDate, startTime, endTime, dayOfWeek, maxCapacity):
        if endDate < startDate:
            return False, "End date can't be before the start date."
        if endTime <= startTime:
            return False, "End time must be after the start time."

        self.cur.execute("INSERT INTO GroupClass (startDate, endDate, startTime, endTime, dayOfWeek, maxCapacity) VALUES " \
                        "(%s, %s, %s, %s, %s, %s)",
                        (startDate, endDate, startTime, endTime, dayOfWeek, maxCapacity))



    # Commit all changes and close
    def close(self):
        self.conn.commit()
        self.cur.close()
        self.conn.close()



if __name__ == "__main__":
    with open("creds.json", "r") as f:
        creds = json.load(f)

    psql = PSQL_Connection(creds["HOST"], creds["DATABASE"], creds["USER"], creds["PASSWORD"], creds["PORT"])

    #psql.userRegistration(datetime.now(), False, "dwa@gmail.com", 150, 180, 140)
    
    #psql.getAllMembers()
    #psql.profileManagementTargetWeight("dwa@gmail.com", 250)
    #psql.getAllMembers()

    #psql.getAllHealthHistory()
    #psql.profileManagementHealthMetric("dwa@gmail.com", 200, 120)
    #psql.getAllHealthHistory()

    # psql.getAllHealthHistory()
    # psql.healthHistoryMultiple("dwa@gmail.com", [
    #     (125, 140, datetime(2026, 12, 8, 9, 30, tzinfo=timezone.utc)),
    #     (123, 145, datetime(2026, 12, 8, 17, 45, tzinfo=timezone.utc)),
    # ])
    # psql.getAllHealthHistory()
    
    #result = psql.groupClassRegistration("dwa@gmail.com", 1)
    #print(result[0], result[1], sep="\n")

    #result = psql.memberLookup("jake laravia")
    #print(result)

    #result = psql.setAvailability(1,
                        #  date.fromisoformat("2029-01-01"), date.fromisoformat("2030-12-31"),
                        #  time.fromisoformat("20:04"), time.fromisoformat("20:06"), 3)
    #print(result[0], result[1], sep="\n")

    #psql.roomTrainerAssigning(100, 1, 1)
    #psql.roomTrainerAssigning(100, 2, 1)
    result = psql.roomTrainerAssigning(100, 3, 1)
    print(result[0], result[1], sep="\n")

    psql.close()
    