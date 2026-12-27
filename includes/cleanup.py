# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # Clean up
# MAGIC Removes everything this course creates in the workspace, except the notebooks themselves. It previews first;
# MAGIC set **mode** to `delete` to remove. One thing it can't reach: a service policy you added by hand in Unity
# MAGIC Gateway (Labs 17 and 31); delete that on the same screen.

# COMMAND ----------

# DBTITLE 1,Libraries this lab uses
# MAGIC %pip install -q --prefer-binary databricks-sdk==0.166.0 mlflow[databricks]==3.18.0
# MAGIC # Install only what this lab imports, at the versions the course was tested with
# MAGIC # -q keeps the output short; --prefer-binary takes ready-built packages, so nothing has to compile

# COMMAND ----------

# Restart Python so the libraries just installed are the ones loaded
dbutils.library.restartPython()

# COMMAND ----------

dbutils.widgets.dropdown("mode", "preview", ["preview", "delete"])
MODE = dbutils.widgets.get("mode")
CATALOG = "kavach"

# COMMAND ----------

from databricks.sdk import WorkspaceClient

w = WorkspaceClient()
AGENT_ENDPOINT = "agents_kavach-gold-claims_assistant"
AI_SEARCH_ENDPOINT = "kavach_search"
LAKEBASE_PROJECT = "kavach-memory"
APP_NAME = "kavach-claims-chat"
GENIE_TITLE = "Kavach claims"
LABELING_SESSION = "kavach_claims_review"
LABEL_SCHEMAS = ["expert_correct", "expected_response"]
# Files the agent and app labs write next to their notebooks
LAB_FILES = {"agent_config.yml", "claims_agent.py", "kavach_agent.py", "claims_chain.py", "app.py", "app.yaml"}


# Runs one removal, or only prints it in preview mode. A failure is reported and the rest carry on
def remove(what, action):
    if MODE != "delete":
        print(f"Would remove {what}")
        return
    try:
        action()
        print(f"Removed {what}")
    except Exception as error:
        print(f"Not removed: {what} ({type(error).__name__})")

# COMMAND ----------

remove(f"serving endpoint {AGENT_ENDPOINT}", lambda: w.serving_endpoints.delete(AGENT_ENDPOINT))
remove(f"Databricks App {APP_NAME}", lambda: w.apps.delete(APP_NAME))
remove(f"AI Search endpoint {AI_SEARCH_ENDPOINT} and its indexes",
       lambda: w.vector_search_endpoints.delete_endpoint(AI_SEARCH_ENDPOINT))
remove(f"Lakebase project {LAKEBASE_PROJECT}",
       lambda: w.postgres.delete_project(name=f"projects/{LAKEBASE_PROJECT}"))
# s=space keeps each space in its own lambda; without it every lambda would see the last one
for space in w.genie.list_spaces().spaces or []:
    if space.title == GENIE_TITLE:
        remove(f"Genie Agent {GENIE_TITLE}", lambda s=space: w.genie.trash_space(s.space_id))


def remove_labeling_session():
    from mlflow.genai.labeling import delete_labeling_session, get_labeling_sessions
    for session in get_labeling_sessions():
        if session.name == LABELING_SESSION:
            delete_labeling_session(session)


remove(f"labeling session {LABELING_SESSION}", remove_labeling_session)


def remove_label_schemas():
    import mlflow.genai.label_schemas as schemas
    for name in LABEL_SCHEMAS:
        schemas.delete_label_schema(name)


remove(f"label schemas {', '.join(LABEL_SCHEMAS)}", remove_label_schemas)

# COMMAND ----------

# MAGIC %md
# MAGIC Each lab notebook has its own MLflow experiment: the runs, traces, logged models and monitoring scorers.
# MAGIC The agent labs also write three small files next to the notebooks.

# COMMAND ----------

import os

import mlflow

notebook_path = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()
# The course folder is two levels above this notebook; only experiments and files under it are removed
COURSE_FOLDER = os.path.dirname(os.path.dirname(notebook_path))
for experiment in mlflow.search_experiments():
    if experiment.name.startswith(COURSE_FOLDER + "/"):
        remove(f"MLflow experiment {os.path.basename(experiment.name)}",
               lambda e=experiment: mlflow.delete_experiment(e.experiment_id))
for folder, _, files in os.walk("/Workspace" + COURSE_FOLDER):
    for name in files:
        if name in LAB_FILES:
            path = os.path.join(folder, name)
            remove(f"file {name}", lambda f=path: os.remove(f))

# COMMAND ----------

# MAGIC %md
# MAGIC The catalog holds every table, view, volume, function, model and prompt the course creates
# MAGIC (policy chunks, claim letters, masked copies, evaluation sets, the registered claims assistant, its prompt,
# MAGIC and the model service with its payload table).

# COMMAND ----------

exists = spark.sql(f"SHOW CATALOGS LIKE '{CATALOG}'").count() > 0
if not exists:
    print(f"Nothing to remove: catalog {CATALOG} does not exist")
elif MODE == "delete":
    spark.sql(f"DROP CATALOG {CATALOG} CASCADE")
    print(f"Catalog {CATALOG} removed")
else:
    print(f"Would remove catalog {CATALOG} and everything in it. Set mode to delete to remove it.")
