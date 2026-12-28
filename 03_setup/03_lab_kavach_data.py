# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # Lab 3 · Create Kavach's documents and tables
# MAGIC
# MAGIC **Exam objective:** none. Course setup: the data every tutorial uses.
# MAGIC
# MAGIC **In this lab, you create the data for the whole course:**
# MAGIC   - three tables
# MAGIC   - the policy documents and claim letters
# MAGIC   - 20 test questions
# MAGIC
# MAGIC ![What you build in this lab](../images/03_setup/kavach_data.png)

# COMMAND ----------

# DBTITLE 1,Libraries this lab uses
# MAGIC %pip install -q --prefer-binary fpdf2==2.9.0
# MAGIC # Install only what this lab imports, at the versions the course was tested with
# MAGIC # -q keeps the output short; --prefer-binary takes ready-built packages, so nothing has to compile

# COMMAND ----------

# Restart Python so the libraries just installed are the ones loaded
dbutils.library.restartPython()

# COMMAND ----------

# MAGIC %md
# MAGIC **Setup** runs the `includes/setup` notebook, which gives this lab:
# MAGIC - the shared names: the `kavach` catalog, its schemas and the model endpoints
# MAGIC - two helpers: `answer_text` reads a model's reply, `mask_email` hides an email address
# MAGIC
# MAGIC It installs nothing and creates nothing.

# COMMAND ----------

# DBTITLE 1,Setup
# MAGIC %run ../includes/setup

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1 · A loader for the tables
# MAGIC Lab 2 created the catalog. Every table here goes in **gold**, with a comment on the table and on each column.

# COMMAND ----------

# DBTITLE 1,create_and_fill_table creates a table with a comment on every column, then fills it. Rerunning replaces it
# One helper for all four tables: the comments explain the data to people and to models,
# and the rows take the column types of the table just created
def create_and_fill_table(table, columns, comment, rows):
    spark.sql(f"CREATE OR REPLACE TABLE {table} ({columns}) COMMENT '{comment}'")
    schema = spark.table(table).schema
    spark.createDataFrame(rows, schema).write.insertInto(table)
    print(f"Table: {CATALOG}.{GOLD}.{table}, {spark.table(table).count():,} rows")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2 · Policyholders
# MAGIC 200 made-up people. A fixed random seed gives the same rows on every run.

# COMMAND ----------

import datetime as dt
import random

# Names to mix at random. The first three people are fixed, so examples can name them
# (Grace Whitfield is PH-001)
rng = random.Random(42)
REF_DATE = dt.date(2026, 11, 1)
FIRST = ["Grace", "Daniel", "Priya", "Tom", "Amara", "Leo", "Hannah", "Sam",
         "Nina", "Owen", "Ruby", "Felix", "Maya", "Ivan", "Zoe", "Arjun",
         "Ella", "Marcus", "Chloe", "Ben"]
LAST = ["Whitfield", "Okafor", "Raman", "Hughes", "Bello", "Marsh", "Kerr",
        "Doyle", "Petrov", "Lane", "Ashby", "Novak", "Quinn", "Reyes",
        "Sutton", "Varga", "Wilde", "Yates", "Brennan", "Castell"]
FIXED_PEOPLE = {1: ("Grace Whitfield", "RW3 2LP"),
                2: ("Daniel Okafor", "RW7 5QT"),
                3: ("Priya Raman", "RW2 8HD")}

# COMMAND ----------

# DBTITLE 1,One policyholder: a name, contact details, a postcode (districts RW1 to RW9) and a join date
# Random values are drawn even for the three fixed people, so every other row stays the same
def make_policyholder(n):
    name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
    letters = "".join(rng.choice("ABDEHJLNPQRSTUWXYZ") for _ in range(2))
    postcode = f"RW{rng.randint(1, 9)} {rng.randint(1, 9)}{letters}"
    name, postcode = FIXED_PEOPLE.get(n, (name, postcode))
    email = name.lower().replace(" ", ".") + f"{n}@example.com"
    phone = f"555-{rng.randint(100, 999)}-{rng.randint(1000, 9999)}"
    joined = dt.date(2015, 1, 1) + dt.timedelta(days=rng.randint(0, 4000))
    return (f"PH-{n:03d}", name, email, phone, postcode, joined)


policyholders = [make_policyholder(n) for n in range(1, 201)]

# COMMAND ----------

# MAGIC %md
# MAGIC The `policyholders` table. Emails and phones are made up, and still masked whenever they are shown.

# COMMAND ----------

# Made-up personal data on purpose, so there is something to protect
create_and_fill_table("policyholders",
     "policyholder_id STRING COMMENT 'Policyholder number, e.g. PH-001', "
     "name STRING COMMENT 'Full name (made up)', "
     "email STRING COMMENT 'Contact email (made up; mask when shown)', "
     "phone STRING COMMENT 'Contact phone (made up; mask when shown)', "
     "postcode STRING COMMENT 'Home postcode; RW1 and RW7 are flood zones', "
     "joined_date DATE COMMENT 'Date the person became a customer'",
     "Kavach Home Insurance policyholders, one row per person.",
     policyholders)
print("First policyholder:", policyholders[0][0], policyholders[0][1])

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3 · Policies
# MAGIC 300 policies: buildings, contents or combined. **POL-1001** is Grace's buildings policy, used in many examples.

# COMMAND ----------

# The standard excess per product; each claim's payout below uses it too
EXCESS = {"buildings": 250.0, "contents": 150.0, "combined": 250.0}
FIXED_POLICIES = {1001: ("PH-001", "buildings"),
                  1002: ("PH-002", "buildings"),
                  1003: ("PH-003", "contents")}


# The first 200 policies go one per person, the rest to random people.
# The three fixed policies start on 1 March 2026, so they are still active
def make_policy(n):
    holder = policyholders[n - 1001][0] if n <= 1200 else (
        rng.choice(policyholders)[0])
    product = rng.choice(["buildings", "contents", "combined"])
    start = dt.date(2024, 1, 1) + dt.timedelta(days=rng.randint(0, 1030))
    holder, product = FIXED_POLICIES.get(n, (holder, product))
    if n in FIXED_POLICIES:
        start = dt.date(2026, 3, 1)
    end = start + dt.timedelta(days=365)
    limit = 50000.0 if product == "contents" else 400000.0
    status = "active" if end >= REF_DATE else "lapsed"
    return (f"POL-{n}", holder, product, start, end, limit,
            EXCESS[product], status)

# COMMAND ----------

# DBTITLE 1,All 300 into the policies table
# Each policy's product and excess
policies = [make_policy(n) for n in range(1001, 1301)]
create_and_fill_table("policies",
     "policy_id STRING COMMENT 'Policy number, e.g. POL-1001', "
     "policyholder_id STRING COMMENT 'Who holds it (policyholders)', "
     "product STRING COMMENT 'buildings, contents or combined', "
     "start_date DATE COMMENT 'First day of cover', "
     "end_date DATE COMMENT 'Last day of cover', "
     "cover_limit DOUBLE COMMENT 'Most we pay, in USD', "
     "excess DOUBLE COMMENT 'Standard excess in USD; the wording may set more', "
     "status STRING COMMENT 'active or lapsed'",
     "Kavach Home Insurance policies, one row per policy.", policies)
print("Grace's policy:", policies[0][0], policies[0][2])

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4 · Claims
# MAGIC 600 claims. Three are fixed: **CLM-5001** a burst pipe, **CLM-5002** a flood in RW7, **CLM-5003** a stolen bike.

# COMMAND ----------

# Which perils each product covers, a stock description for each, and the statuses
# ("paid" is listed twice so it comes up more often)
PERILS = {"buildings": ["escape_of_water", "storm", "flood", "fire"],
          "contents": ["theft", "fire", "escape_of_water",
                       "accidental_damage"],
          "combined": ["escape_of_water", "storm", "flood", "fire", "theft",
                       "accidental_damage"]}
STORIES = {"escape_of_water": "Water leaked through the ceiling from a pipe.",
           "storm": "Strong winds lifted tiles from the roof.",
           "flood": "Flood water came into the ground floor.",
           "fire": "A pan fire damaged the kitchen.",
           "theft": "Items were stolen during a break-in.",
           "accidental_damage": "A television was knocked over and broke."}
STATUSES = ["open", "approved", "declined", "paid", "paid"]

# COMMAND ----------

# DBTITLE 1,The three fixed claims, written out in full
# A few fixed claims, so the examples always find the same ones
FIXED_CLAIMS = {
    5001: ("POL-1001", "escape_of_water", dt.date(2026, 10, 12), "open",
           3400.0, "A pipe burst under the kitchen sink and soaked the floor."),
    5002: ("POL-1002", "flood", dt.date(2026, 9, 3), "declined", 12800.0,
           "River water flooded the ground floor. The home is in RW7."),
    5003: ("POL-1003", "theft", dt.date(2026, 10, 20), "open", 950.0,
           "My bike was stolen from the back garden overnight."),
}

# COMMAND ----------

# DBTITLE 1,One claim: a policy, a peril that fits its product, a date inside the policy, and an amount
# The payout is the amount claimed minus the product's excess, and only once the claim is paid
def make_claim(n):
    policy = rng.choice(policies)
    peril = rng.choice(PERILS[policy[2]])
    last_day = min(policy[4], REF_DATE)
    days = max((last_day - policy[3]).days, 1)
    reported = policy[3] + dt.timedelta(days=rng.randint(0, days))
    status = rng.choice(STATUSES)
    amount = float(rng.randint(4, 300) * 50)
    row = (policy[0], peril, reported, status, amount, STORIES[peril])
    policy_id, peril, reported, status, amount, text = FIXED_CLAIMS.get(n, row)
    excess = EXCESS[next(p[2] for p in policies if p[0] == policy_id)]
    paid = max(amount - excess, 0.0) if status == "paid" else None
    return (f"CLM-{n}", policy_id, peril, reported, status, amount, paid,
            text)

# COMMAND ----------

# DBTITLE 1,All 600 into the claims table, then the three fixed ones
# The claims table: one row per claim
claims = [make_claim(n) for n in range(5001, 5601)]
create_and_fill_table("claims",
     "claim_id STRING COMMENT 'Claim number, e.g. CLM-5001', "
     "policy_id STRING COMMENT 'Policy it is made on (policies)', "
     "peril STRING COMMENT 'escape_of_water, storm, flood, theft, fire "
     "or accidental_damage', "
     "reported_date DATE COMMENT 'Date the claim was reported', "
     "status STRING COMMENT 'open, approved, declined or paid', "
     "amount_claimed DOUBLE COMMENT 'Amount asked for, in USD', "
     "amount_paid DOUBLE COMMENT 'Amount paid in USD; null until paid', "
     "description STRING COMMENT 'What happened, in the customer words'",
     "Kavach Home Insurance claims, one row per claim.", claims)
display(spark.sql("SELECT * FROM claims WHERE claim_id <= 'CLM-5003'"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5 · The policy wording, as text
# MAGIC Every fact the assistant must get right lives here, in numbered sections. First, the buildings wording.

# COMMAND ----------

# Each section is (heading, text): the facts the test questions check
BUILDINGS = [
    ("1 What is covered",
     "We cover damage to the structure of your home caused by escape of "
     "water (for example a burst pipe), storm, fire and subsidence."),
    ("2 Exclusions",
     "We do not cover: damage from gradual leaks; wear and tear; flood "
     "damage to homes in postcodes RW1 and RW7, unless you bought the flood "
     "extension; escape of water while your home has been unoccupied for "
     "more than 60 days."),
    ("3 The excess",
     "The excess is the amount you pay towards each claim. The standard "
     "excess is $250. The excess for escape of water is $500."),
    ("4 How to claim",
     "Tell us about a claim within 30 days. The claims guide lists the "
     "steps and the documents we need."),
]

# COMMAND ----------

# DBTITLE 1,The contents wording
CONTENTS = [
    ("1 What is covered",
     "We cover your belongings against theft, fire and damage caused by "
     "escape of water."),
    ("2 Accidental damage",
     "Accidental damage cover is optional. If you add it, we also cover "
     "accidental damage to your belongings."),
    ("3 Valuable items",
     "Any single item worth more than $2,000 must be listed on your "
     "policy schedule."),
    ("4 Theft claims",
     "For a theft claim, you need a police report made within 7 days of "
     "the theft."),
    ("5 The excess", "The excess for a contents claim is $150."),
]

# COMMAND ----------

# DBTITLE 1,The claims guide
CLAIMS_GUIDE = [
    ("1 The steps",
     "1. Report the claim to us. 2. Send photos of the damage. 3. Send "
     "receipts or other proof of value. 4. An assessor may visit your home."),
    ("2 Documents you need",
     "Your policy number, photos of the damage, receipts or proof of value, "
     "and for a theft claim the police report."),
    ("3 Our decision",
     "We give you a decision within 10 working days of receiving all the "
     "documents we need."),
    ("4 How to appeal",
     "If you disagree with a decision, write to our claims review team "
     "within 30 days of it and say why. Someone who was not involved in "
     "the first decision reviews your claim."),
]

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 6 · The same wording, as PDFs in the volume
# MAGIC Every page gets a running header and "Page N of M", as real policy PDFs do. Cleaning the text removes them again.

# COMMAND ----------

from fpdf import FPDF


# fpdf draws header() and footer() on every page, and {nb} becomes the page count.
# The same header and footer on every page, like a real PDF
class PolicyPDF(FPDF):
    """A Kavach document with a running header and page numbers."""

    def __init__(self, doc_title):
        super().__init__()
        self.doc_title = doc_title

    def header(self):
        self.set_font("Helvetica", "I", 9)
        self.cell(0, 8, "Kavach Home Insurance · " + self.doc_title,
                  align="R", new_x="LMARGIN", new_y="NEXT")

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 9)
        self.cell(0, 10, f"Page {self.page_no()} of {{nb}}", align="C")

# COMMAND ----------

# DBTITLE 1,write_pdf writes a title and the numbered sections, starting a new page at new_page_at
# Write the policy documents as PDFs into the volume
def write_pdf(file_name, doc_title, sections, new_page_at=None):
    pdf = PolicyPDF(doc_title)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 12, doc_title, new_x="LMARGIN", new_y="NEXT")
    for number, (heading, text) in enumerate(sections, 1):
        if number == new_page_at:
            pdf.add_page()
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 9, heading, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")
    pdf.output(f"{DOCS_VOLUME}/{file_name}")
    print(f"File: {DOCS_VOLUME}/{file_name}, {pdf.page_no()} pages")

# COMMAND ----------

# DBTITLE 1,The three PDFs, two pages each. The excess sits on page 2 of the buildings wording
write_pdf("policy_wording_buildings.pdf", "Buildings policy wording",
          BUILDINGS, new_page_at=3)
write_pdf("policy_wording_contents.pdf", "Contents policy wording",
          CONTENTS, new_page_at=4)
write_pdf("claims_guide.pdf", "Claims guide", CLAIMS_GUIDE, new_page_at=3)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 7 · The website FAQ
# MAGIC A saved web page: menus, a cookie banner and a footer around short answers. One answer is **out of date**.

# COMMAND ----------

# A web FAQ with menus, a cookie banner and a footer around the answers. Its $200 excess is out of date
# (the wording says $250), like real web pages
FAQ_HTML = """<html><head><title>Kavach Home Insurance | FAQ</title></head>
<body>
<header>Kavach Home Insurance
<nav>Home | Get a quote | Buildings | Contents | Claims | Log in</nav>
</header>
<div id="cookie-banner" class="cookie-banner">We use cookies to improve your experience.
Accept all | Manage cookies</div>
<h1>Frequently asked questions</h1>
<h2>Is a burst pipe covered?</h2>
<p>Yes! Our buildings cover protects your home from escape of water,
like a burst pipe. Get a quote in two minutes.</p>
<h2>What is the excess?</h2>
<p>Our standard excess is just $200.</p>
<h2>Is my bike covered?</h2>
<p>Contents cover protects your belongings against theft.</p>
<footer>Copyright Kavach Home Insurance | Privacy | Terms |
Follow us | Call 555-0100</footer>
</body></html>"""

# COMMAND ----------

# DBTITLE 1,Into the volume, as website_faq.html
with open(f"{DOCS_VOLUME}/website_faq.html", "w") as f:
    f.write(FAQ_HTML)
print(f"File: {DOCS_VOLUME}/website_faq.html")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 8 · Twenty claim letters
# MAGIC Each letter has a made-up name, email, phone number and address: **personal data**, which the assistant must protect.

# COMMAND ----------

STREETS = ["Alder Lane", "Mill Road", "Station Street", "Orchard Close",
           "Beacon Way", "Church Walk", "Harbour Row", "Kingfisher Drive"]


# A claim letter full of personal data: phone, email and address
def make_claim_letter(claim, holder):
    address = f"{rng.randint(2, 98)} {rng.choice(STREETS)}, {holder[4]}"
    return (f"Dear Kavach,\n\nI am writing about claim {claim[0]} on "
            f"policy {claim[1]}. {claim[7]} It happened shortly before "
            f"{claim[3]:%d %B %Y}. I am claiming ${claim[5]:,.0f}.\n\n"
            f"Please contact me on {holder[3]} or {holder[2]}.\n"
            f"My address is {address}.\n\nYours faithfully,\n{holder[1]}\n")

# COMMAND ----------

# DBTITLE 1,One letter for each of the first 20 claims, in letters/
import os

# Look-ups from a policy to its holder and from a holder to their details, to sign each letter
holder_of = {p[0]: p[1] for p in policies}
person = {h[0]: h for h in policyholders}
os.makedirs(f"{DOCS_VOLUME}/letters", exist_ok=True)
for claim in claims[:20]:
    holder = person[holder_of[claim[1]]]
    with open(f"{DOCS_VOLUME}/letters/{claim[0]}.txt", "w") as f:
        f.write(make_claim_letter(claim, holder))
letters = dbutils.fs.ls(f"{DOCS_VOLUME}/letters")
print(f"Folder: {DOCS_VOLUME}/letters, {len(letters)} claim letters")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 9 · The eval set: 20 questions with known answers
# MAGIC Each question has the **expected answer** and the **expected source**: the document and section number.

# COMMAND ----------

# Each test question: (question, expected answer, expected source as document: section)
B = "policy_wording_buildings.pdf"
EVAL_BUILDINGS = [
    ("Am I covered for a burst pipe?", "Yes. Escape of water, for example a "
     "burst pipe, is covered. The excess is $500.", f"{B}: 1"),
    ("What's my excess for a leak?", "$500 for escape of water. A gradual "
     "leak is not covered.", f"{B}: 3"),
    ("What is the standard excess on a buildings policy?", "$250.",
     f"{B}: 3"),
    ("Is storm damage to my roof covered?", "Yes, storm is covered.",
     f"{B}: 1"),
    ("Is subsidence covered?", "Yes, subsidence is covered.",
     f"{B}: 1"),
]

# COMMAND ----------

# DBTITLE 1,The buildings exclusions and how to claim
EVAL_EXCLUSIONS = [
    ("A pipe has dripped behind the bath for months. Is the damage covered?",
     "No. Gradual leaks are excluded.", f"{B}: 2"),
    ("My home in postcode RW7 was flooded. Am I covered?", "Only if you "
     "bought the flood extension. Flood is excluded in RW1 and RW7 "
     "without it.", f"{B}: 2"),
    ("A pipe burst while I was away for three months. Is that covered?",
     "No. Escape of water is excluded when the home has been unoccupied "
     "for more than 60 days.", f"{B}: 2"),
    ("Is wear and tear covered?", "No. Wear and tear is excluded.",
     f"{B}: 2"),
    ("How long do I have to tell you about a claim?", "30 days.",
     f"{B}: 4"),
]

# COMMAND ----------

# DBTITLE 1,Contents questions
C = "policy_wording_contents.pdf"
EVAL_CONTENTS = [
    ("Is my bike covered if it's stolen from the garden?", "Yes, theft of "
     "belongings is covered. You need a police report within 7 days.",
     f"{C}: 1"),
    ("I spilled paint on my sofa. Is that covered?", "Only if you added "
     "the optional accidental damage cover.", f"{C}: 2"),
    ("Do I need to list a watch worth $3,000?", "Yes. Single items worth "
     "more than $2,000 must be listed on the schedule.", f"{C}: 3"),
    ("How soon do I need a police report for a theft claim?",
     "Within 7 days of the theft.", f"{C}: 4"),
    ("What is the excess on a contents claim?", "$150.", f"{C}: 5"),
]

# COMMAND ----------

# DBTITLE 1,Claims guide questions, then all 20 into eval_questions
# The eval set: 20 questions with known answers and their source,
# used to measure search and to score the assistant
G = "claims_guide.pdf"
EVAL_GUIDE = [
    ("What are the steps to make a claim?", "Report the claim, send photos, "
     "send receipts or proof of value; an assessor may visit.",
     f"{G}: 1"),
    ("What documents do I need for a claim?", "Your policy number, photos, "
     "receipts or proof of value, and a police report for theft.",
     f"{G}: 2"),
    ("How long does a claim decision take?", "Within 10 working days of "
     "receiving all the documents.", f"{G}: 3"),
    ("How do I appeal a claim decision?", "Write to the claims review team "
     "within 30 days of the decision and say why.", f"{G}: 4"),
    ("Is water damage to my belongings covered?", "Yes, escape of water "
     "damage to belongings is covered.", f"{C}: 1"),
]
EVAL = EVAL_BUILDINGS + EVAL_EXCLUSIONS + EVAL_CONTENTS + EVAL_GUIDE
create_and_fill_table("eval_questions",
     "question STRING COMMENT 'A coverage question staff might ask', "
     "expected_answer STRING COMMENT 'The correct answer, from the wording', "
     "expected_source STRING COMMENT 'Document and section, e.g. "
     "policy_wording_buildings.pdf: 2'",
     "Kavach eval set: 20 coverage questions with known answers.", EVAL)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 10 · Check everything is there
# MAGIC The row counts every later notebook expects, then the files in the volume.

# COMMAND ----------

EXPECTED = {"policyholders": 200, "policies": 300, "claims": 600,
            "eval_questions": 20}
for table, want in EXPECTED.items():
    got = spark.table(table).count()
    result = "pass" if got == want else "FAIL"
    print(f"{CATALOG}.{GOLD}.{table:<15} {got:>4} rows  {result}")
print("Files in", DOCS_VOLUME)
display(dbutils.fs.ls(DOCS_VOLUME))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC - One catalog, `kavach`: raw files in bronze, tables and test questions in gold.
# MAGIC - Rerun this notebook any time: the data comes back the same.
# MAGIC - The data is ready. Next: a first call to a model.
