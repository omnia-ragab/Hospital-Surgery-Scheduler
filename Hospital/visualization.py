import matplotlib.pyplot as plt
import pandas as pd

class Visualizer:
    def __init__(self, schedule):
        self.schedule_df = pd.DataFrame(
            [(p.id, s.id, r.id, start, end) for p, s, r, start, end in schedule],
            columns=['Patient', 'Surgeon', 'Room', 'Start', 'End']
        )

    def calculate_metrics(self):
        total_waiting = sum(p.calculate_waiting_time() for p, _, _, _, _ in self.schedule_df.itertuples(index=False))
        avg_waiting = total_waiting / len(self.schedule_df) if self.schedule_df else 0
        utilization = {}
        for surgeon_id, group in self.schedule_df.groupby('Surgeon'):
            utilization[f"Surgeon_{surgeon_id}"] = (sum(group['End'] - group['Start']) / (8 * 60)) * 100
        for room_id, group in self.schedule_df.groupby('Room'):
            utilization[f"Room_{room_id}"] = (sum(group['End'] - group['Start']) / (8 * 60)) * 100
        return {'Total Waiting': total_waiting, 'Avg Waiting': avg_waiting, 'Utilization': utilization}

    def draw_gantt(self):
        fig, ax = plt.subplots(figsize=(10, 5))
        for i, row in self.schedule_df.iterrows():
            ax.barh(row['Room'], row['End'] - row['Start'], left=row['Start'], label=row['Patient'])
        ax.set_xlabel("Time (minutes)")
        ax.set_ylabel("Rooms")
        ax.legend()
        plt.tight_layout()
        return fig