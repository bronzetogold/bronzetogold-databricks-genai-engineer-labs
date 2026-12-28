# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # Lab 2 · Unity Catalog in plain words
# MAGIC
# MAGIC **Exam objective:** none of its own. The groundwork for the governance questions.
# MAGIC
# MAGIC **In this lab, you build in Unity Catalog:**
# MAGIC   - a catalog
# MAGIC   - three schemas (bronze, silver, gold)
# MAGIC   - a table and a volume
# MAGIC   - comments, tags and a grant
# MAGIC
# MAGIC ![The Unity Catalog object model, redrawn from the Databricks docs](../images/03_setup/unity_catalog.png)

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
# MAGIC ## Step 1 · Create a catalog
# MAGIC A **catalog** is the top level of Unity Catalog. Everything this course makes goes in one catalog, `kavach`.

# COMMAND ----------

spark.sql(f"CREATE CATALOG IF NOT EXISTS {CATALOG} COMMENT 'Kavach Home Insurance: course data'")
print("Catalog:", CATALOG)
display(spark.sql(f"SHOW CATALOGS LIKE '{CATALOG}'"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2 · Create three schemas
# MAGIC A **schema** groups tables, volumes, functions and models. Raw files go in bronze, prepared data in silver, and what the app may use in gold: the medallion architecture.

# COMMAND ----------

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{BRONZE} COMMENT 'Raw files, as they arrive'")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SILVER} COMMENT 'Cleaned and prepared data'")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{GOLD} COMMENT 'Trusted data the app may use'")
print("Schemas:", ", ".join(f"{CATALOG}.{s}" for s in [BRONZE, SILVER, GOLD]))
display(spark.sql(f"SHOW SCHEMAS IN {CATALOG}"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3 · Create a table
# MAGIC A **table** holds rows. Its full name has three parts: `catalog.schema.table`. The comments say what the table and each column hold; people read them, and so do models.

# COMMAND ----------

spark.sql(f"""
    CREATE OR REPLACE TABLE {CATALOG}.{GOLD}.products (
        product STRING COMMENT 'Product code: buildings, contents or combined',
        covers STRING COMMENT 'What the product insures, in plain words',
        standard_excess INT COMMENT 'What the customer pays towards a claim, in USD')
    COMMENT 'The three home insurance products Kavach sells'""")
spark.sql(f"""
    INSERT INTO {CATALOG}.{GOLD}.products VALUES
        ('buildings', 'The structure of the home: walls, roof, pipes, fitted kitchen', 250),
        ('contents', 'What is inside the home: furniture, electronics, clothes', 150),
        ('combined', 'Buildings and contents in one policy', 250)""")
print("Table:", f"{CATALOG}.{GOLD}.products")
display(spark.table(f"{CATALOG}.{GOLD}.products"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4 · Create a volume
# MAGIC A **volume** holds files, such as PDFs. You read and write them with a `/Volumes/catalog/schema/volume` path.

# COMMAND ----------

spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOG}.{BRONZE}.documents COMMENT 'Policy PDFs, the website FAQ, claim letters'")
print("Volume:", f"{CATALOG}.{BRONZE}.documents")
print("Path  :", DOCS_VOLUME)
print("Files :", len(dbutils.fs.ls(DOCS_VOLUME)))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 5 · What it means: comments and tags
# MAGIC `DESCRIBE` shows the comments we wrote. A **tag** labels an object, for example to mark who owns it or that it holds personal data.

# COMMAND ----------

spark.sql(f"ALTER TABLE {CATALOG}.{GOLD}.products SET TAGS ('domain' = 'products', 'pii' = 'none')")

# Read the tags back from Unity Catalog
tags = spark.sql(f"SELECT tag_name, tag_value FROM {CATALOG}.information_schema.table_tags "
                 f"WHERE schema_name = '{GOLD}' AND table_name = 'products'").collect()
print(f"Tags on {CATALOG}.{GOLD}.products:", ", ".join(f"{t.tag_name} = {t.tag_value}" for t in tags))
display(spark.sql(f"DESCRIBE TABLE {CATALOG}.{GOLD}.products"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 6 · Who may use it: grants
# MAGIC A **grant** lets a user, a group or an app read or change an object. Reading a table takes three: `USE CATALOG` on the catalog, `USE SCHEMA` on the schema and `SELECT` on the table. An app has an identity too, so it reads only what it was granted. Row filters and column masks go further and hide rows and values.

# COMMAND ----------

spark.sql(f"GRANT USE CATALOG ON CATALOG {CATALOG} TO `account users`")
spark.sql(f"GRANT USE SCHEMA ON SCHEMA {CATALOG}.{GOLD} TO `account users`")
spark.sql(f"GRANT SELECT ON TABLE {CATALOG}.{GOLD}.products TO `account users`")

# Read the three grants back, one from each level
for level in [f"CATALOG {CATALOG}", f"SCHEMA {CATALOG}.{GOLD}", f"TABLE {CATALOG}.{GOLD}.products"]:
    grants = spark.sql(f"SHOW GRANTS `account users` ON {level}").collect()
    print(f"{level:<30} {', '.join(g.ActionType for g in grants)}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 7 · Work in kavach.gold
# MAGIC `USE` sets the default catalog and schema, so the short name `products` means `kavach.gold.products`. From now on, the setup cell runs it for you.

# COMMAND ----------

spark.sql(f"USE {CATALOG}.{SCHEMA}")
print("Working in:", spark.sql("SELECT concat(current_catalog(), '.', current_schema())").first()[0])
display(spark.sql("SELECT product, standard_excess FROM products"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC - Data lives in `catalog.schema.object`: tables for rows, volumes for files.
# MAGIC - Comments, tags and grants decide what an app understands and what it may read. Lineage, in Catalog Explorer, shows where a table came from.
# MAGIC - Next, the lab: fill the catalog with Kavach's tables and documents.
