import random

from redactor import find_entities

FIRST = ["Karen", "Peter", "Meera", "Liam", "Sophie", "Daniel", "Mei", "Carlos", "Hannah", "Arjun",
         "Chloe", "Marcus", "Priya", "Owen", "Elena", "Lucas", "Ingrid", "Noah"]
LAST = ["Whitfield", "Lawson", "Tremblay", "Nguyen", "Friesen", "Gagnon", "Sandhu", "Martens", "Chen",
        "Dubois", "Kowalski", "Reyes", "Thompson", "Bergeron", "Singh", "MacDonald"]
STREETS = ["Maple Street", "River Road", "Victoria Avenue", "Elm Crescent", "Lakeview Drive",
           "Portage Ave", "Birch Lane", "Main St"]

TEMPLATES = [
    "Please call {NAME} at {PHONE} before Friday.",
    "{NAME} can be reached at {EMAIL}.",
    "The tenant, {NAME}, lives at {ADDRESS}, Brandon, MB {POSTAL CODE}.",
    "Client: {NAME}\nPhone: {PHONE}\nSIN: {SIN}",
    "Payment was made with card {CARD} by {NAME}.",
    "Send the forms to {ADDRESS} and copy {EMAIL}.",
    "Hi, this is {NAME}. My new number is {PHONE}.",
    "Employee SIN {SIN} was entered for {NAME} on Monday.",
    "signed by {NAME}, witness",
    "Mailing address: {ADDRESS}\nPostal code: {POSTAL CODE}",
]

# Text with nothing to redact, to count false alarms
CLEAN = [
    "Invoice 20456 was paid on March 3, 2026.",
    "Order 123 456 789 shipped from the Winnipeg warehouse.",
    "The meeting moved to Room 204 at 3 PM.",
    "Revenue grew 12.5 percent to $4,300,000 last year.",
    "Section 8 of the Lease Agreement covers repairs.",
    "Microsoft Excel was used to prepare the Budget Summary.",
]


def luhn_number(length, rng):
    digits = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(length - 2)]
    for check in range(10):
        total = 0
        for i, digit in enumerate(reversed(digits + [check])):
            if i % 2:
                digit = digit * 2 - 9 if digit > 4 else digit * 2
            total += digit
        if total % 10 == 0:
            return "".join(map(str, digits + [check]))


def fake_value(label, rng):
    first, last = rng.choice(FIRST), rng.choice(LAST)
    if label == "NAME":
        return f"{first} {last}"
    if label == "EMAIL":
        return f"{first}.{last}@example.com".lower()
    if label == "PHONE":
        line = f"01{rng.randint(0, 99):02d}"
        return rng.choice([f"(204) 555-{line}", f"204-555-{line}", f"204.555.{line}"])
    if label == "ADDRESS":
        return f"{rng.randint(1, 999)} {rng.choice(STREETS)}"
    if label == "POSTAL CODE":
        letter = lambda: rng.choice("ABCEGHJKLMNPRSTVXY")
        return f"R{rng.randint(0, 9)}{letter()} {rng.randint(0, 9)}{letter()}{rng.randint(0, 9)}"
    if label == "SIN":
        n = luhn_number(9, rng)
        return f"{n[:3]} {n[3:6]} {n[6:]}"
    n = luhn_number(16, rng)
    return " ".join(n[i:i + 4] for i in range(0, 16, 4))


def build_document(template, rng):
    text = ""
    truth = []
    for i, part in enumerate(template.replace("}", "{").split("{")):
        if i % 2:
            value = fake_value(part, rng)
            truth.append((len(text), len(text) + len(value), part))
            text += value
        else:
            text += part
    return text, truth


def main(rounds=20):
    rng = random.Random(42)
    documents = [build_document(t, rng) for _ in range(rounds) for t in TEMPLATES]
    documents += [(text, []) for text in CLEAN]

    totals, caught, false_alarms = {}, {}, 0
    for text, truth in documents:
        found = find_entities(text)
        hidden = {i for start, end, _ in found for i in range(start, end)}
        for start, end, label in truth:
            totals[label] = totals.get(label, 0) + 1
            # Only counts if every character was blacked out
            caught[label] = caught.get(label, 0) + all(i in hidden for i in range(start, end))
        for start, end, _ in found:
            if not any(start < e and end > s for s, e, _ in truth):
                false_alarms += 1

    print(f"Documents tested: {len(documents)}\n")
    print("| Type | Items | Caught | Rate |")
    print("|---|---|---|---|")
    for label in sorted(totals):
        print(f"| {label.title()} | {totals[label]} | {caught[label]} | {caught[label] / totals[label]:.1%} |")
    all_items, all_caught = sum(totals.values()), sum(caught.values())
    print(f"| All | {all_items} | {all_caught} | {all_caught / all_items:.1%} |")
    print(f"\nFalse alarms: {false_alarms}")


if __name__ == "__main__":
    main()