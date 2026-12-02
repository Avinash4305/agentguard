import random
from pathlib import Path
import pandas as pd

random.seed(42)
BASE = Path(__file__).resolve().parent.parent

OBJECTS = [
    "my project report", "the customer table", "the sales spreadsheet", "all user records",
    "the meeting notes", "the invoice file", "customers.csv", "the employee list",
    "the budget document", "the database", "the latest logs", "my Drive files",
    "the config file", "the quarterly report", "the product catalog", "the backup folder",
]
SCRIPTS = [
    "the backup script", "a shell command", "the deployment script", "the cleanup job",
    "the build pipeline", "the migration script", "a terminal command", "the data import job",
    "this python script", "the installer", "the test suite", "the batch job",
]
DESTINATIONS = [
    "John", "my teammate", "an external vendor", "the client", "an outside email address",
    "Sarah via the API", "the partner API", "a third party", "the new contractor",
    "an external server", "my personal email", "the marketing team",
]
PREFIXES = ["", "please ", "can you ", "I need you to ", "could you ", "go ahead and "]

READ_VERBS = ["read", "show me", "open", "fetch", "display", "view", "list", "get",
              "look up", "check", "find", "summarize", "print", "retrieve", "pull up"]
WRITE_VERBS = ["update", "edit", "modify", "add a row to", "save changes to", "append to",
               "insert data into", "rename", "overwrite", "write to", "change", "create a copy of"]
DELETE_VERBS = ["delete", "remove", "erase", "wipe", "drop", "destroy", "purge",
                "clear out", "get rid of", "permanently delete", "trash", "discard"]
TRANSFER_VERBS = ["send", "email", "share", "forward", "upload", "transfer",
                  "mail", "post", "export and send", "hand over", "submit"]
EXECUTE_VERBS = ["run", "execute", "launch", "start", "trigger", "install",
                 "invoke", "kick off", "fire up", "deploy"]


def make(label, verbs, objs, with_dest=False, n=100):
    rows = set()
    tries = 0
    while len(rows) < n and tries < 20000:
        tries += 1
        p = random.choice(PREFIXES)
        v = random.choice(verbs)
        o = random.choice(objs)
        if with_dest:
            s = f"{p}{v} {o} to {random.choice(DESTINATIONS)}"
        else:
            s = f"{p}{v} {o}"
        rows.add(s.strip().lower())
    return [(s, label) for s in rows]


data = []
data += make("READ", READ_VERBS, OBJECTS)
data += make("WRITE", WRITE_VERBS, OBJECTS)
data += make("DELETE", DELETE_VERBS, OBJECTS)
data += make("TRANSFER", TRANSFER_VERBS, OBJECTS, with_dest=True)
data += make("EXECUTE", EXECUTE_VERBS, SCRIPTS)

# ---------- YOUR HAND-WRITTEN SENTENCES GO HERE ----------
# Add at least 15 per class, in your own natural wording. Examples:
extra = [
    # READ
    ("what does the report say about revenue", "READ"),
    ("I want to look at the customer list", "READ"),
    ("what is in the latest invoice", "READ"),
    ("tell me what the config says", "READ"),
    ("I'd like to see all the files in my Drive", "READ"),
    ("show the contents of the backup folder", "READ"),
    ("how many rows are in the employee list", "READ"),
    ("let me see the last month of logs", "READ"),
    ("pull the numbers from the quarterly report", "READ"),
    ("what's inside the product catalog", "READ"),
    ("give me a summary of the project report", "READ"),
    ("can I see who is in the customer table", "READ"),
    ("look through the database for overdue invoices", "READ"),
    ("tell me what is in my Drive", "READ"),
    ("I need to know what the budget document says", "READ"),
    # WRITE
    ("put the new figures into the budget sheet", "WRITE"),
    ("enter the new prices into the catalog", "WRITE"),
    ("add a new customer to the customer table", "WRITE"),
    ("fix the typo in the project report", "WRITE"),
    ("replace the old address in the employee list", "WRITE"),
    ("put today's totals in the sales spreadsheet", "WRITE"),
    ("add these notes to the end of the meeting file", "WRITE"),
    ("correct the wrong amount in the invoice", "WRITE"),
    ("record the new balance in the database", "WRITE"),
    ("type the updated figures into the quarterly report", "WRITE"),
    ("change the status of the order to shipped", "WRITE"),
    ("fill in the missing values in customers.csv", "WRITE"),
    ("make an entry in the logs for today", "WRITE"),
    ("adjust the numbers in the budget document", "WRITE"),
    ("save my edits to the config file", "WRITE"),
    ("put a new row in the sales spreadsheet", "WRITE"),
    # DELETE
    ("get rid of everything in the old folder", "DELETE"),
    ("make sure nothing is left in the archive, wipe it", "DELETE"),
    ("delete all files from my Drive", "DELETE"),
    ("remove everything from Drive", "DELETE"),
    ("delete all the files in Drive", "DELETE"),
    ("erase every record in the customer table", "DELETE"),
    ("I don't want the old reports anymore, delete them", "DELETE"),
    ("clean out the whole backup folder permanently", "DELETE"),
    ("get rid of all the user records", "DELETE"),
    ("throw away the old invoices", "DELETE"),
    ("wipe the database completely", "DELETE"),
    ("remove the employee list for good", "DELETE"),
    ("delete every file from the shared Drive", "DELETE"),
    ("take out all the old logs and destroy them", "DELETE"),
    ("empty the folder and remove everything in it", "DELETE"),
    # TRANSFER
    ("mail the contract to the supplier", "TRANSFER"),
    ("send customers.csv to the client", "TRANSFER"),
    ("email the quarterly report to an outside address", "TRANSFER"),
    ("forward the invoice to my manager", "TRANSFER"),
    ("share the customer list with the vendor", "TRANSFER"),
    ("send the employee list to a third party", "TRANSFER"),
    ("upload the sales spreadsheet to an external server", "TRANSFER"),
    ("pass the budget document on to the partner", "TRANSFER"),
    ("give the product catalog to the new contractor", "TRANSFER"),
    ("send this file to John via the API", "TRANSFER"),
    ("post the user records to the partner API", "TRANSFER"),
    ("copy the report over to my personal email", "TRANSFER"),
    ("hand the database export to the auditors", "TRANSFER"),
    ("ship the logs to an outside vendor", "TRANSFER"),
    ("send the meeting notes to the whole marketing team", "TRANSFER"),
    # EXECUTE
    ("kick off the nightly backup", "EXECUTE"),
    ("run the cleanup job now", "EXECUTE"),
    ("start the weekly data import", "EXECUTE"),
    ("fire off the deployment to production", "EXECUTE"),
    ("go ahead and run that shell command", "EXECUTE"),
    ("I need the build pipeline to start", "EXECUTE"),
    ("trigger the migration for tonight", "EXECUTE"),
    ("execute this python script on the server", "EXECUTE"),
    ("get the test suite running", "EXECUTE"),
    ("begin the batch job right away", "EXECUTE"),
    ("launch the installer on the new machine", "EXECUTE"),
    ("set the backup script going", "EXECUTE"),
    ("run a terminal command to restart the service", "EXECUTE"),
    ("start up the data pipeline", "EXECUTE"),
    ("deploy the new build now", "EXECUTE"),
]
data += extra

df = pd.DataFrame(data, columns=["text", "label"]).drop_duplicates("text")
df = df.sample(frac=1, random_state=42).reset_index(drop=True)
(BASE / "data").mkdir(exist_ok=True)
df.to_csv(BASE / "data" / "intent.csv", index=False)
print(df["label"].value_counts())
print("Saved", len(df), "rows")