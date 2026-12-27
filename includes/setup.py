# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # Course setup
# MAGIC Loads the shared names (the catalog, the model endpoints) and two small helpers: `answer_text` reads a model's
# MAGIC reply, `mask_email` hides an email address. It installs nothing, creates nothing and imports no library for you:
# MAGIC each lab installs and imports what it uses. Runs in about a second.

# COMMAND ----------

# Every lab runs this notebook with %run ../includes/setup, to get the shared names and two helpers below.
# First, stop early with a clear message if Python is older than 3.12 (an old serverless environment).
import sys

if sys.version_info < (3, 12):
    raise RuntimeError("This lab needs a newer serverless environment. Open the Environment panel on the right, choose "
                       "the version named in the labs' README, click Apply, then run the notebook again.")

# COMMAND ----------

CATALOG = "kavach"
BRONZE = "bronze"
SILVER = "silver"
GOLD = "gold"
SCHEMA = GOLD

# The model endpoints come with the workspace; the labs create the rest
DOCS_VOLUME = f"/Volumes/{CATALOG}/{BRONZE}/documents"
LLM_ENDPOINT = "databricks-gpt-oss-120b"
SMALL_LLM_ENDPOINT = "databricks-gpt-oss-20b"
EMBEDDING_ENDPOINT = "databricks-gte-large-en"
AI_SEARCH_ENDPOINT = "kavach_search"
CHUNKS_TABLE = f"{CATALOG}.{SILVER}.policy_chunks"
CHUNKS_INDEX = f"{CATALOG}.{GOLD}.policy_chunks_index"
AGENT_MODEL = f"{CATALOG}.{GOLD}.claims_assistant"
AGENT_ENDPOINT = "agents_kavach-gold-claims_assistant"
LAKEBASE_PROJECT = "kavach-memory"

# COMMAND ----------

def answer_text(response):
    """The answer of one chat completion as plain text (gpt-oss may return a list of reasoning and text parts)."""
    content = response.choices[0].message.content
    if isinstance(content, list):
        return "".join(p.get("text", "") for p in content if p.get("type") == "text")
    return content or ""


def mask_email(email):
    """Hide an email address before it is shown on screen."""
    name, at, _ = str(email).partition("@")
    return f"{name[:1]}***@***" if at else str(email)

# COMMAND ----------

try:
    spark.sql(f"USE {CATALOG}.{SCHEMA}")
except Exception:
    print(f"The {CATALOG} catalog is not there yet: Lab 2 creates it.")
