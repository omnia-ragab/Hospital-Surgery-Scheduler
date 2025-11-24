from abc import ABC, abstractmethod
import pulp
from models import Patient, Surgeon, Room

class Scheduler(ABC):
    def __init__(self, patients, surgeons, rooms):
        self.patients = patients
        self.surgeons = surgeons
        self.rooms = rooms

    @abstractmethod
    def schedule(self):
        pass

class GreedyScheduler(Scheduler):
    def schedule(self):
        schedule = []
        used_rooms = {room.id: [] for room in self.rooms}
        used_surgeons = {surgeon.id: [] for surgeon in self.surgeons}
        
        sorted_patients = sorted(self.patients, key=lambda x: (x.priority, x.ready_time))
        
        for patient in sorted_patients:
           
            for room in self.rooms:
                for surgeon in self.surgeons:
                  
                    room_available = True
                    surgeon_available = True
                    start_time = max(patient.ready_time, 0)
                  
                    for booked in used_rooms[room.id]:
                        booked_start, booked_end = booked
                        if not (start_time >= booked_end or start_time + patient.duration <= booked_start):
                            room_available = False
                            break
                    
                    for booked in used_surgeons[surgeon.id]:
                        booked_start, booked_end = booked
                        if not (start_time >= booked_end or start_time + patient.duration <= booked_start):
                            surgeon_available = False
                            break
                    
                    if patient.assigned_doctor is not None and patient.assigned_doctor != surgeon.id:
                        continue
                    
                    if room_available and surgeon_available:
                        end_time = start_time + patient.duration
                        used_rooms[room.id].append((start_time, end_time))
                        used_surgeons[surgeon.id].append((start_time, end_time))
                        schedule.append((patient, surgeon, room, start_time, end_time))
                        break
                if room_available and surgeon_available:
                    break
        
        return schedule

class LPScheduler(Scheduler):
    def schedule(self):
        problem = pulp.LpProblem("OR_Scheduling", pulp.LpMinimize)
        schedule = []
        
        x = {}  
        T = range(1440)  
        
        for p in self.patients:
            for r in self.rooms:
                for s in self.surgeons:
                    for t in T:
                        x[(p.id, r.id, s.id, t)] = pulp.LpVariable(f"x_{p.id}_{r.id}_{s.id}_{t}", cat='Binary')
        
        waiting_time = pulp.LpAffineExpression()
        for p in self.patients:
            for r in self.rooms:
                for s in self.surgeons:
                    for t in T:
                        waiting_time += (t - p.ready_time) * x[(p.id, r.id, s.id, t)]
        problem += waiting_time
        
        
        for p in self.patients:
            problem += pulp.lpSum(x[(p.id, r.id, s.id, t)] 
                                 for r in self.rooms 
                                 for s in self.surgeons 
                                 for t in T) == 1
        
        for r in self.rooms:
            for t in T:
                problem += pulp.lpSum(x[(p.id, r.id, s.id, t2)] 
                                     for p in self.patients 
                                     for s in self.surgeons 
                                     for t2 in range(max(0, t - max(p.duration for p in self.patients) + 1), t + 1)) <= 1
        
        for s in self.surgeons:
            for t in T:
                problem += pulp.lpSum(x[(p.id, r.id, s.id, t2)] 
                                     for p in self.patients 
                                     for r in self.rooms 
                                     for t2 in range(max(0, t - max(p.duration for p in self.patients) + 1), t + 1)) <= 1
        
        for p in self.patients:
            for r in self.rooms:
                for s in self.surgeons:
                    for t in T:
                        if t < p.ready_time or (p.deadline != float('inf') and t + p.duration > p.deadline):
                            problem += x[(p.id, r.id, s.id, t)] == 0
        
       
        for p in self.patients:
            if p.assigned_doctor is not None:
                for r in self.rooms:
                    for s in self.surgeons:
                        for t in T:
                            if s.id != p.assigned_doctor:
                                problem += x[(p.id, r.id, s.id, t)] == 0
        
     
        problem.solve(pulp.PULP_CBC_CMD(msg=False))
      
        for p in self.patients:
            for r in self.rooms:
                for s in self.surgeons:
                    for t in T:
                        if pulp.value(x[(p.id, r.id, s.id, t)]) == 1:
                            schedule.append((p, s, r, t, t + p.duration))
        
        return schedule