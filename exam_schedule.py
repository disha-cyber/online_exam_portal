from datetime import datetime

EXAM_SCHEDULE = {
    "A": {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "start": "00:00",
        "end": "23:59",
        "file": "data/paper_A.xlsx"
    },
    "B": {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "start": "00:00",
        "end": "23:59",
        "file": "data/paper_B.xlsx"
    },
    "C": {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "start": "00:00",
        "end": "23:59",
        "file": "data/paper_C.xlsx"
    }
}

def is_exam_live(paper):
    now = datetime.now()
    exam = EXAM_SCHEDULE[paper]

    exam_date = datetime.strptime(exam["date"], "%Y-%m-%d").date()
    start = datetime.strptime(exam["start"], "%H:%M").time()
    end = datetime.strptime(exam["end"], "%H:%M").time()

    return now.date() == exam_date and start <= now.time() <= end
