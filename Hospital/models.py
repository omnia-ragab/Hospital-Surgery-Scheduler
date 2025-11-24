from datetime import timedelta

class Patient:
    def __init__(self, id, duration, priority, ready_time, deadline=None, sqlid=None, planned_date=None, 
                 wpl_earliness=1, wpl_tardiness=1, if_elective=True, if_in_waiting_list=True, if_addon=True, 
                 if_planned_later=True, if_inpatient=True, assigned_doctor=None):
        self.id = id
        self.duration = duration 
        self.priority = priority  
        self.ready_time = ready_time  
        self.deadline = deadline if deadline else float('inf')
        self.sqlid = sqlid
        self.planned_date = planned_date
        self.wpl_earliness = wpl_earliness
        self.wpl_tardiness = wpl_tardiness
        self.if_elective = if_elective
        self.if_in_waiting_list = if_in_waiting_list
        self.if_addon = if_addon
        self.if_planned_later = if_planned_later
        self.if_inpatient = if_inpatient
        self.assigned_doctor = assigned_doctor
        self.assigned_room = None
        self.start_time = None
        self.end_time = None

    def calculate_waiting_time(self):
        if self.start_time is not None:
            return self.start_time - self.ready_time
        return 0

class Surgeon:
    def __init__(self, id, name, available_hours_per_day, used_hours=0):
        self.id = id
        self.name = name
        self.available_hours = available_hours_per_day * 60  
        self.used_hours = used_hours * 60
        self.free_hours = self.available_hours - self.used_hours
        self.schedule = []  

    def is_available(self, duration, proposed_start, setup_time=15):
        proposed_end = proposed_start + duration + setup_time
        if proposed_end > (8 * 60 + self.available_hours):  
            return False
        for start, end in self.schedule:
            if not (proposed_end <= start or proposed_start >= end):
                return False
        return self.free_hours >= (duration + setup_time)

    def assign_patient(self, patient, start_time, setup_time=15):
        patient.assigned_doctor = self.id
        patient.start_time = start_time
        patient.end_time = start_time + patient.duration
        self.schedule.append((start_time, patient.end_time + setup_time))
        self.used_hours += (patient.duration + setup_time)
        self.free_hours -= (patient.duration + setup_time)

class Room:
    def __init__(self, id, max_discipline, available_hours_per_day, used_hours=0):
        self.id = id
        self.max_discipline = max_discipline
        self.available_hours = available_hours_per_day * 60  
        self.used_hours = used_hours * 60
        self.free_hours = self.available_hours - self.used_hours
        self.schedule = []

    def is_available(self, duration, proposed_start, setup_time=15):
        proposed_end = proposed_start + duration + setup_time
        if proposed_end > (8 * 60 + self.available_hours):
            return False
        for start, end in self.schedule:
            if not (proposed_end <= start or proposed_start >= end):
                return False
        return self.free_hours >= (duration + setup_time)

    def assign_patient(self, patient, start_time, setup_time=15):
        patient.assigned_room = self.id
        patient.start_time = start_time
        patient.end_time = start_time + patient.duration
        self.schedule.append((start_time, patient.end_time + setup_time))
        self.used_hours += (patient.duration + setup_time)
        self.free_hours -= (patient.duration + setup_time)