import sqlite3
from datetime import datetime, timedelta

from Modules.functions import (
    ValidationError,
    add_P,
    add_Te,
    choose_tournament,
    create_tournament_cli,
    get_To,
    init_database,
    lst_M,
    lst_P,
    lst_Te,
    lst_To,
    print_rows,
    prompt_int,
    rec_r,
    search,
    standings,
    statistics,
)
from Modules.schema import SCHEMA


def generate_fixtures(conn, tournament_id, start_date, start_time, venue=None):
    """Generate and schedule one round-robin fixture for every team pair."""
    tournament = get_To(conn, tournament_id)

    teams = lst_Te(conn, tournament["Toid"])
    if len(teams) < 2:
        raise ValidationError("At least two teams are required.")

    try:
        start_at = datetime.strptime(
            f"{start_date} {start_time}", "%Y-%m-%d %H:%M"
        )
    except ValueError as exc:
        raise ValidationError("Enter date as YYYY-MM-DD and time as HH:MM.") from exc

    if conn.execute(
        "SELECT 1 FROM matches WHERE Toid = ? LIMIT 1", (tournament["Toid"],)
    ).fetchone():
        raise ValidationError("Fixtures already exist.")

    participants = list(teams)
    if len(participants) % 2:
        participants.append(None)
    last_match_date = start_at.date() + timedelta(days=len(participants) - 2)

    if tournament["Sdate"] and start_at.date() < datetime.strptime(
        tournament["Sdate"], "%Y-%m-%d"
    ).date():
        raise ValidationError("Fixtures cannot start before the tournament start date.")
    if tournament["Edate"] and last_match_date > datetime.strptime(
        tournament["Edate"], "%Y-%m-%d"
    ).date():
        raise ValidationError("Fixtures extend beyond the tournament end date.")

    created = []
    with conn:
        for round_number in range(1, len(participants)):
            for index in range(len(participants) // 2):
                first, second = participants[index], participants[-index - 1]
                if first is None or second is None:
                    continue
                match_at = start_at + timedelta(
                    days=round_number - 1, hours=index * 2
                )
                cursor = conn.execute(
                    """INSERT INTO matches
                       (Toid, Teid1, Teid2, Mdate, Mtime, Venue, Status)
                       VALUES (?, ?, ?, ?, ?, ?, 'Scheduled')""",
                    (
                        tournament["Toid"], first["Teid"], second["Teid"],
                        match_at.strftime("%Y-%m-%d"),
                        match_at.strftime("%H:%M:%S"), venue,
                    ),
                )
                created.append(cursor.lastrowid)
            participants = [participants[0], participants[-1], *participants[1:-1]]
    return created


def run_cli(conn: sqlite3.Connection) -> None:
    print("\n=== TOURNAMENT MANAGER ===")
    while True:
        print("""
1. List tournaments        2. Create tournament
3. Register team           4. Register player
5. List teams/players      6. Generate round-robin fixtures
7. List matches             8. Enter match result
9. View standings          10. Search
11. Statistics             0. Exit""")
        choice = input("\nChoose an option: ").strip()
        try:
            if choice == "0":
                print("Goodbye!")
                return
            if choice == "1":
                print_rows(lst_To(conn), [("Toid", "ID"), ("name", "Name"), ("sport", "Sport"), ("status", "Status")])
            elif choice == "2":
                create_tournament_cli(conn)
            elif choice == "3":
                tournament = choose_tournament(conn)
                if tournament:
                    print(f"Team ID: {add_Te(conn, input('Team name: '), tournament['Toid'])}")
            elif choice == "4":
                print(f"Player ID: {add_P(conn, input('Player name: '), prompt_int('Team ID'))}")
            elif choice == "5":
                tournament = choose_tournament(conn)
                if tournament:
                    print_rows(lst_Te(conn, tournament["Toid"]), [("Teid", "ID"), ("name", "Team")])
                    print_rows(lst_P(conn, None, tournament["Toid"]), [("Pid", "ID"), ("name", "Player"), ("Tname", "Team")])
            elif choice == "6":
                tournament = choose_tournament(conn)
                if tournament:
                    fixtures = generate_fixtures(conn, tournament["Toid"], input("First match date (YYYY-MM-DD): ").strip(), input("First match time (HH:MM, 24-hour): ").strip(), input("Venue (optional): ").strip() or None)
                    print(f"Created {len(fixtures)} fixtures.")
            elif choice == "7":
                tournament = choose_tournament(conn)
                if tournament:
                    print_rows(lst_M(conn, tournament["Toid"], None), [("Mid", "ID"), ("Mdate", "Date"), ("Mtime", "Time"), ("team1_name", "Team 1"), ("team2_name", "Team 2"), ("Status", "Status"), ("Teid1_score", "Score 1"), ("Teid2_score", "Score 2")])
            elif choice == "8":
                rec_r(conn, prompt_int("Match ID"), prompt_int("Team 1 score"), prompt_int("Team 2 score"))
                print("Result saved.")
            elif choice == "9":
                tournament = choose_tournament(conn)
                if tournament:
                    print_rows(standings(conn, tournament["Toid"]), [("team", "Team"), ("played", "P"), ("wins", "W"), ("draws", "D"), ("losses", "L"), ("for", "For"), ("against", "Against"), ("difference", "Diff"), ("points", "Pts")])
            elif choice == "10":
                results = search(conn, input("Search term: "))
                print("Teams:")
                print_rows(results["teams"], [("name", "Team"), ("tournament_name", "Tournament")])
                print("Players:")
                print_rows(results["players"], [("name", "Player"), ("team_name", "Team"), ("tournament_name", "Tournament")])
            elif choice == "11":
                tournament = choose_tournament(conn)
                if tournament:
                    print(statistics(conn, tournament["Toid"]))
            else:
                print("Please choose a valid menu option.")
        except ValidationError as exc:
            print(f"Error: {exc}")
        except sqlite3.Error as exc:
            print(f"Database error: {exc}")


def main() -> None:
    conn = None
    try:
        conn = init_database(SCHEMA, "tournament.db")
        run_cli(conn)
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")
    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    main()
