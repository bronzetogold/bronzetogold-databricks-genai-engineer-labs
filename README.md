# Labs: Databricks Generative AI Engineer Associate

The lab notebooks for the crash course. They run on [Databricks Free Edition](https://www.databricks.com/learn/free-edition).

## Get the labs
1. In your Databricks workspace, click **Workspace**, then **Create > Git folder**.
2. Paste `https://github.com/bronzetogold/bronzetogold-databricks-genai-engineer-labs.git` and click **Create Git folder**. You don't need a GitHub account.
3. Open a lab and choose **Serverless** in the compute menu.

Each lab carries the serverless environment version it was tested on (now **6**), so leave it as it is. If a lab says
it needs a newer one, open the **Environment** panel, pick that version under **Base environment** and click **Apply**.

Run the labs in order: later labs use what earlier ones create.

## Get updates
Click the branch name next to the notebook's name, then **Pull**. A pull clears the saved output of the
notebooks it changes. To try your own code, work in a copy of the notebook outside this folder, so a pull has nothing
to conflict with.

## Labs

| Section | Lab |
|---|---|
| Set up your lab | [Lab 1 · Add the course notebooks with a Git folder](03_setup/01_git_folder.py) |
|  | [Lab 2 · Unity Catalog in plain words](03_setup/02_unity_catalog_basics.py) |
|  | [Lab 3 · Create Kavach's documents and tables](03_setup/03_lab_kavach_data.py) |
|  | [Lab 4 · Call a model from a notebook](03_setup/04_first_model_call.py) |

`includes/setup` holds the names every lab shares. `includes/cleanup` removes what the course creates; it only shows a
preview until you set its **mode** to `delete`.

What changed and when: [CHANGELOG.md](CHANGELOG.md). Questions: please ask in the course's Q&A.

## Good to know
Kavach Home Insurance is imaginary: every name, policy and claim is made up.

This is an independent course, not affiliated with, sponsored or endorsed by Databricks. Databricks, Unity Catalog,
MLflow and the other product names are trademarks of their owners.
