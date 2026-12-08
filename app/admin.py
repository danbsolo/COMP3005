from psqlConnection import *


class Administrator(PSQL_Connection):
    def assignRoomTrainerToGroupClass(self, roomID, groupClassID, trainerID):
        # Any class already in this room that overlaps the new class?
        self.cur.execute(
            """
            SELECT gcOLD.groupClassID
            FROM GroupClassAssignee ar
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
            "INSERT INTO GroupClassAssignee (roomID, groupClassID, trainerID) VALUES (%s, %s, %s)",
            (roomID, groupClassID, trainerID),
        )
        return True, "Room assigned."


    def createGroupClass(self, startDate, endDate, startTime, endTime, dayOfWeek, maxCapacity):
        if endDate < startDate:
            return False, "End date can't be before the start date."
        if endTime <= startTime:
            return False, "End time must be after the start time."

        self.cur.execute("INSERT INTO GroupClass (startDate, endDate, startTime, endTime, dayOfWeek, maxCapacity) VALUES " \
                        "(%s, %s, %s, %s, %s, %s)",
                        (startDate, endDate, startTime, endTime, dayOfWeek, maxCapacity))


if __name__ == "__main__":
    admn = Administrator(*getCreds())

    # 7. Room Booking
    # result = admn.assignRoomTrainerToGroupClass(100, 3, 1)
    # print(result[0], result[1], sep="\n")
    #result = admn.assignRoomTrainerToGroupClass(300, 3, 1)
    #print(result[0], result[1], sep="\n")
    
    # 8. Class Management
    #admn.createGroupClass(date(2040, 1, 4), date(2041, 3, 26), time(18, 0), time(19, 0), 1, 20)
    
    #result = admn.assignRoomTrainerToGroupClass(200, 6, 2)
    #print(result[0], result[1], sep="\n")

    ###
    admn.close()