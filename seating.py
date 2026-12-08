from models import db, Reservation


ROWS = 12
COLS = 4



def get_cost_matrix():
    cost_matrix = [[100, 75, 50, 100] for row in range(12)]
    return cost_matrix


def build_seating_chart():
    #Returns a 12 x 4 grid: 'O' = open, 'X' = reserved.
    chart = [["O" for _ in range(COLS)] for _ in range(ROWS)]
    for r in Reservation.query.all():
        chart[r.seatRow][r.seatColumn] = "X"
    return chart


def calculate_total_sales():
    costs = get_cost_matrix()
    return sum(costs[r.seatRow][r.seatColumn] for r in Reservation.query.all())