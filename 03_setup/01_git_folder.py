# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # Lab 1 · Add the course notebooks with a Git folder
# MAGIC
# MAGIC **Exam objective:** none. Course setup: your lab for every tutorial.
# MAGIC
# MAGIC **In this lab, you bring the labs into your workspace:**
# MAGIC   - add the course notebooks as a Git folder
# MAGIC   - attach serverless compute
# MAGIC   - pull to get updates

# COMMAND ----------

# MAGIC %md
# MAGIC ## Set up the notebooks
# MAGIC 1. **Add the notebooks:** Workspace, then **Create > Git folder**. Paste `https://github.com/bronzetogold/bronzetogold-databricks-genai-engineer-labs.git`, then **Create Git folder**.
# MAGIC 2. **Attach compute:** the compute menu at the top right, then **Serverless**.
# MAGIC 3. **Leave the environment as it is:** each lab carries the environment version it was tested on. The **Environment** panel on the right shows it.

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
# MAGIC ## Step 1 · The shared names
# MAGIC Every notebook loads the same names from `includes/setup`, so none of them hard-codes a catalog or a model.

# COMMAND ----------

print("catalog        :", CATALOG, f"(schemas: {BRONZE}, {SILVER}, {GOLD})")
print("working schema :", f"{CATALOG}.{SCHEMA}")
print("documents      :", DOCS_VOLUME)
print("chat model     :", LLM_ENDPOINT)
print("embedding model:", EMBEDDING_ENDPOINT)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2 · Serverless compute
# MAGIC Serverless compute runs each cell and sizes itself: there is no cluster to choose, start or stop.

# COMMAND ----------

# Who and where you are, with your email masked so it never shows on screen
display(spark.sql(
    "SELECT concat(left(session_user(), 1), '***@***') AS me, "
    "current_catalog() AS catalog, current_schema() AS schema"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3 · Get updates
# MAGIC When a lab changes, pull the new version: click the branch name next to the notebook's name, then **Pull**. A pull clears the saved output of the notebooks it changes. To try your own code, work in a copy of the notebook outside this folder.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC - The labs live in one Git folder: add it once, pull to update it.
# MAGIC - Each notebook runs on serverless compute and carries its own environment version.
# MAGIC - Shared names live in `includes/setup`.
# MAGIC - Nothing is created yet. Next: you build the `kavach` catalog in Unity Catalog.
