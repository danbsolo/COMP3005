from psqlConnection import *


class Member(PSQL_Connection):
    def __init__(self, host, database, user, password, port, email):
        super().__init__(host, database, user, password, port)
        self.email = email
        
        self.cur.execute("SELECT memberID FROM Member WHERE email = %s", (email,))
        if memberIDTuple := self.cur.fetchone():
            self.memberID = memberIDTuple[0]


    def setTargetWeight(self, targetWeight):
        self.cur.execute("UPDATE Member SET targetWeight = %s WHERE memberID = %s", (targetWeight, self.memberID))


    def appendHealthMetric(self, weight, heartRate):
        self.cur.execute("INSERT INTO HealthHistory (memberID, weight, heartRate) \
                        VALUES (%s, %s, %s)",
                        (self.memberID, weight, heartRate))

    # NOTE: Not the best coded but it's sufficient
    def appendHealthMetricMultiple(self, historyList):
        for weight, heartRate, timeOfSubmission in historyList:
            self.cur.execute("INSERT INTO HealthHistory (memberID, weight, heartRate, timeOfSubmission) \
                            VALUES (%s, %s, %s, %s)",
                            (self.memberID, weight, heartRate, timeOfSubmission))

    def registerForGroupClass(self, groupClassID):        
        # Check if time slots permit with your current classes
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
            (groupClassID, self.memberID),
        )
        conflict = self.cur.fetchone()

        if conflict is not None:
            if conflict[0] == groupClassID:
                return False, "You are already registered for this class."
            return False, f"This class overlaps with class {conflict[0]}, which you are already registered for."
        try:
            self.cur.execute(
                "INSERT INTO GroupClassRegistration (memberID, groupClassID) VALUES (%s, %s)",
                (self.memberID, groupClassID),
            )
        except psycopg2.errors.RaiseException as errorMessage:
            return False, errorMessage.diag.message_primary

        return True, "Registered successfully."


if __name__ == "__main__":
    #noAccount = PSQL_Connection(*getCreds())

    # 1. User Registration
    #noAccount.userRegistration("Gabe Vincent", datetime.now(), False, "kek@gmail.com", 150, 180)
    #noAccount.close()

    ###
    mmbr = Member(*getCreds(), "dwa@gmail.com")

    # 2. Profile Management
    #mmbr.setTargetWeight(400)
    #mmbr.appendHealthMetric(200, 120)

    # 3. Health History
    # mmbr.appendHealthMetricMultiple([
    #     (125, 140, datetime(2026, 12, 8, 9, 30, tzinfo=timezone.utc)),
    #     (123, 145, datetime(2026, 12, 8, 17, 45, tzinfo=timezone.utc)),
    # ])

    # 4. Group Class Registration
    #result = mmbr.registerForGroupClass(1)
    #print(result[0], result[1], sep="\n")

    #result = mmbr.registerForGroupClass(2)
    #print(result[0], result[1], sep="\n")

    #result = mmbr.registerForGroupClass(3)
    #print(result[0], result[1], sep="\n")

    ###
    mmbr.close()