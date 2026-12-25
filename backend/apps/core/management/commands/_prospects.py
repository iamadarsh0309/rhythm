"""Fictional demo prospects. Phone numbers are in the reserved 555-01xx range."""

NORTHSTAR = [
    ("Olivia Bennett", "Linear Labs", "new", "Website"),
    ("Ethan Park", "Orbit Studio", "contacted", "Referral"),
    ("Sophia Chen", "Forma", "qualified", "LinkedIn"),
    ("Liam Brooks", "Atlas Works", "new", "Website"),
    ("Isabella Cruz", "Fieldstone", "contacted", "Event"),
    ("Noah Mitchell", "Brightline", "lost", "Referral"),
    ("Ava Patel", "Kinetic", "qualified", "Website"),
    ("James Wilson", "Foundry", "new", "LinkedIn"),
    ("Amara Okafor", "Meridian", "contacted", "Referral"),
    ("Leo Martin", "Harbor & Co.", "new", "Event"),
    ("Maya Reynolds", "Terra Design", "qualified", "LinkedIn"),
    ("Kai Tanaka", "Arc Systems", "lost", "Other"),
]

SUMMIT = [
    ("Zoe Palmer", "Sequoia Mills", "new", "Event"),
    ("Mateo Diaz", "Prairie Press", "qualified", "Referral"),
]


def prospects(rows):
    for index, (name, company, status, source) in enumerate(rows):
        handle = name.split()[0].lower()
        domain = "".join(c.lower() for c in company if c.isalpha())
        yield {
            "name": name,
            "company": company,
            "status": status,
            "source": source,
            "phone": f"+1 415 555 01{index:02d}",
            "email": f"{handle}@{domain}.example",
        }
