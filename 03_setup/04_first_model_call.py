# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # Lab 4 · Call a model from a notebook
# MAGIC
# MAGIC **Exam objective:** none. Course setup: calling a model from Python and from SQL.
# MAGIC
# MAGIC **In this lab, you call a model from Python and from SQL, and see what each call costs in tokens.**

# COMMAND ----------

# DBTITLE 1,Libraries this lab uses
# MAGIC %pip install -q --prefer-binary databricks-openai==0.18.0 databricks-sdk==0.166.0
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
# MAGIC ## Step 1 · List the serving endpoints
# MAGIC The Databricks SDK lists every endpoint in the workspace; we check the course's three are there.

# COMMAND ----------

from databricks.sdk import WorkspaceClient

# Every endpoint by name, then whether each of the three the course uses is ready
endpoints = {e.name: e for e in WorkspaceClient().serving_endpoints.list()}
for name in [LLM_ENDPOINT, SMALL_LLM_ENDPOINT, EMBEDDING_ENDPOINT]:
    endpoint = endpoints.get(name)
    state = "missing"
    if endpoint and endpoint.state and endpoint.state.ready:
        state = endpoint.state.ready.value
    print(f"{name:<28} {state}")
print(f"{len(endpoints)} serving endpoints in this workspace")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2 · Ask one question from Python
# MAGIC `DatabricksOpenAI` is the OpenAI client, already signed in to this workspace.

# COMMAND ----------

from databricks_openai import DatabricksOpenAI

client = DatabricksOpenAI()

# COMMAND ----------

# MAGIC %md
# MAGIC The question every call-centre agent hears. `answer_text`, from `includes/setup`, returns the reply as plain
# MAGIC text: this model can send its reasoning back as a separate part.

# COMMAND ----------

messages = [{"role": "user", "content": "Am I covered for a burst pipe?"}]
response = client.chat.completions.create(model=LLM_ENDPOINT,
                                          messages=messages)
print("Model   :", LLM_ENDPOINT)
print("Question:", messages[0]["content"])
print("Answer  :", answer_text(response))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3 · Read the tokens
# MAGIC Every response reports the tokens it used: this is what you pay for.

# COMMAND ----------

usage = response.usage
print(f"tokens in : {usage.prompt_tokens:>6,}")
print(f"tokens out: {usage.completion_tokens:>6,}")
print(f"{usage.total_tokens:,} tokens for one short question")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4 · Call the model from SQL
# MAGIC `ai_query` calls an endpoint once per row. Here, the small model names the peril in five claim descriptions.

# COMMAND ----------

# ai_query sends each row's prompt to the model and puts the reply in a new column
print("Model:", SMALL_LLM_ENDPOINT)
print("Table:", f"{CATALOG}.{GOLD}.claims")
display(spark.sql(f"""
    SELECT claim_id, peril, description,
           ai_query('{SMALL_LLM_ENDPOINT}',
                    concat('Name the damage in at most three words: ',
                           description)) AS model_label
    FROM claims
    ORDER BY claim_id
    LIMIT 5"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC - A model is a serving endpoint, called by name and paid per token.
# MAGIC - The same model works from Python and from SQL.
# MAGIC - It answers well but has never read Kavach's wording. Next section: designing the app that gives it that.
