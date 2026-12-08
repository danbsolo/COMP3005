from psqlConnection import *


class Trainer(PSQL_Connection):
    def __init__(self, host, database, user, password, port, trainerID):
        super().__init__(host, database, user, password, port)
        self.trainerID = trainerID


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


if __name__ == "__main__":
    trnr = Trainer(*getCreds(), 1)

    # 5. Member Lookup
    #result = trnr.memberLookup("jake laravia")
    #print(result)

    # 6. Set Availability
    # result = trnr.setAvailability(1,
    #                      date.fromisoformat("2026-01-01"), date.fromisoformat("2027-12-31"),
    #                      time.fromisoformat("18:59"), time.fromisoformat("20:00"), 4)
    # print(result[0], result[1], sep="\n")

    ###
    trnr.close()
