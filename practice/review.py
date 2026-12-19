"""Offline practice using fictional scenarios. No account or network required."""

QUESTIONS = [
    ("A program keeps unsaved edits only in memory. What loses its contents when power fails?",
     ("An SSD", "RAM", "A backup disk"), 1,
     "RAM needs power to retain data. Save work to persistent storage."),
    ("A log records five failed sign-ins. What can you conclude from those entries alone?",
     ("Five attempts failed", "Five different people tried", "Someone signed in"), 0,
     "The entries establish failures. Identity and successful access need separate evidence."),
    ("Who usually reviews security alerts and escalates suspicious activity?",
     ("A database designer", "A UI designer", "A security operations analyst"), 2,
     "Security operations teams triage alerts and document the supporting evidence."),
    ("A visitor signs in to the Flask lab. What should change at this point?",
     ("The user's email", "The session identifier", "The website address"), 1,
     "The login handler regenerates the session identifier when privileges change."),
    ("After logout, what demonstrates that the dashboard is protected?",
     ("A fresh dashboard request redirects to login", "The tab closes", "The logo changes"), 0,
     "The server checks the session again on a new request."),
    ("Which evidence belongs in a public lab note?",
     ("A session cookie", "A private log", "An anonymized result from fictional data"), 2,
     "Use fictional data and omit identifiers, credentials and private logs."),
]


def review(ask=input, show=print):
    missed = []
    for number, (prompt, options, correct, explanation) in enumerate(QUESTIONS, 1):
        show(f"\n{number}. {prompt}")
        for letter, option in zip("ABC", options):
            show(f"  {letter}. {option}")
        while True:
            choice = ask("A, B or C? ").strip().upper()
            if choice in ("A", "B", "C"):
                break
            show("Enter one letter.")
        if choice == "ABC"[correct]:
            show("Correct. " + explanation)
        else:
            missed.append(number)
            show(f"Review {options[correct]}. {explanation}")
    score = len(QUESTIONS) - len(missed)
    show(f"\nPractice score {score}/{len(QUESTIONS)}")
    if missed:
        show("Revisit questions " + ", ".join(map(str, missed)))
    return score


if __name__ == "__main__":
    try:
        review()
    except (EOFError, KeyboardInterrupt):
        print("\nPractice stopped. No results saved.")
