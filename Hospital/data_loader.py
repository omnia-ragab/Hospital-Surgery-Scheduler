import pandas as pd
import os
from models import Patient, Surgeon, Room
from utils import time_to_minutes

def load_data(patients_file, surgeons_file, rooms_file):
    try:
      
        for file_path, file_name in [(patients_file, "patients_final.csv"), 
                                   (surgeons_file, "surgeons_final.csv"), 
                                   (rooms_file, "rooms_final.csv")]:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"{file_name} not found at {file_path}")
            if os.path.getsize(file_path) == 0:
                raise ValueError(f"{file_name} is empty")


        patients_df = pd.read_csv(patients_file)
        surgeons_df = pd.read_csv(surgeons_file)
        rooms_df = pd.read_csv(rooms_file)

        patients_df.columns = [col.lower() for col in patients_df.columns]
        surgeons_df.columns = [col.lower() for col in surgeons_df.columns]
        rooms_df.columns = [col.lower() for col in rooms_df.columns]

        required_patient_cols = ['id', 'duration', 'priority_d', 'readytime']
        required_surgeon_cols = ['id', 'name', 'availablehoursperday', 'usedhours', 'freehours']
        required_room_cols = ['maxdiscipline', 'availablehoursperday', 'usedhours', 'freehours']

        missing_patients_cols = [col for col in required_patient_cols if col not in patients_df.columns]
        missing_surgeons_cols = [col for col in required_surgeon_cols if col not in surgeons_df.columns]
        missing_rooms_cols = [col for col in required_room_cols if col not in rooms_df.columns]

        if missing_patients_cols:
            raise ValueError(f"Patients file missing columns: {', '.join(missing_patients_cols)}")
        if missing_surgeons_cols:
            raise ValueError(f"Surgeons file missing columns: {', '.join(missing_surgeons_cols)}")
        if missing_rooms_cols:
            raise ValueError(f"Rooms file missing columns: {', '.join(missing_rooms_cols)}")

        if patients_df.empty:
            raise ValueError("Patients file has no data rows")
        if surgeons_df.empty:
            raise ValueError("Surgeons file has no data rows")
        if rooms_df.empty:
            raise ValueError("Rooms file has no data rows")

        surgeons_df = surgeons_df.drop_duplicates(subset=['id'], keep='first')
        if len(surgeons_df) < len(pd.read_csv(surgeons_file)):
            print(f"Warning: Duplicate surgeon IDs found in surgeons_final.csv. Keeping only the first occurrence.")

        patients = []
        priority_map = {'high': 1, 'medium': 2, 'low': 3}
        for index, row in patients_df.iterrows():
            priority_val = str(row['priority_d']).lower()
            if pd.isna(row['priority_d']) or priority_val not in priority_map:
                raise ValueError(f"Invalid priority value in patients file at row {index + 2}: {row['priority_d']}")
            try:
                ready_time = time_to_minutes(str(row['readytime']))
            except ValueError:
                try:
                    ready_time = int(row['readytime'])  
                except:
                    raise ValueError(f"Invalid readyTime format in patients file at row {index + 2}: {row['readytime']}")
            patients.append(Patient(
                id=row['id'],
                duration=int(row['duration']) if not pd.isna(row['duration']) else 0,
                priority=priority_map[priority_val],
                ready_time=ready_time,
                deadline=float(row.get('deadline', float('inf'))) if not pd.isna(row.get('deadline')) else float('inf'),
                sqlid=row.get('sqlid', None),
                planned_date=row.get('planneddate', None),
                wpl_earliness=row.get('wpl_earliness', 1),
                wpl_tardiness=row.get('wpl_tardiness', 1),
                if_elective=row.get('ifelective', True),
                if_in_waiting_list=row.get('ifinwaitinglist', True),
                if_addon=row.get('ifaddon', True),
                if_planned_later=row.get('ifplannedlater', True),
                if_inpatient=row.get('ifinpatient', True),
                assigned_doctor=row.get('assigneddoctor', None)
            ))

        surgeons = []
        for index, row in surgeons_df.iterrows():
            if pd.isna(row['id']):
                raise ValueError(f"Missing ID in surgeons file at row {index + 2}")
            if pd.isna(row['availablehoursperday']) or pd.isna(row['usedhours']) or pd.isna(row['freehours']):
                raise ValueError(f"Missing or invalid hours in surgeons file at row {index + 2}")
            surgeons.append(Surgeon(
                id=row['id'],
                name=str(row['name']) if not pd.isna(row['name']) else "Unknown",
                available_hours_per_day=float(row['availablehoursperday']),
                used_hours=float(row['usedhours'])
            ))

        rooms = []
        for index, row in rooms_df.iterrows():
            if pd.isna(row['maxdiscipline']):
                raise ValueError(f"Missing maxDiscipline in rooms file at row {index + 2}")
            rooms.append(Room(
                id=row['maxdiscipline'],
                max_discipline=row['maxdiscipline'],
                available_hours_per_day=float(row['availablehoursperday']),
                used_hours=float(row['usedhours'])
            ))

        return patients, surgeons, rooms

    except FileNotFoundError as e:
        raise ValueError(f"File not found: {str(e)}")
    except pd.errors.EmptyDataError:
        raise ValueError("One or more CSV files are empty")
    except pd.errors.ParserError:
        raise ValueError("Error parsing CSV file. Check file format (e.g., commas, headers)")
    except Exception as e:
        raise ValueError(f"Error loading data: {str(e)}")