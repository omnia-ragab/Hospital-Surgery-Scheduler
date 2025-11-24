def time_to_minutes(time_str):
    try:
        h, m = map(int, str(time_str).split(':'))
        return h * 60 + m
    except:
        raise ValueError("Invalid time format. Use HH:MM")