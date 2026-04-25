# Travel Agent Evals

Evaluation harness for travel-agent test cases.

## Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set `OPENAI_API_KEY`.

Run the evals:

```bash
python run_eval.py
```

## GitHub Actions

The workflow at `.github/workflows/travel-agent-evals.yml` runs CI, executes evals,
uploads JSON reports, and deploys a latest-results dashboard to GitHub Pages.

It runs:

- manually with `workflow_dispatch`
- daily at `09:00 UTC`
- on pushes to `main` that touch eval files
- on pull requests that touch eval files

Before running it in GitHub, add this repository secret:

```text
OPENAI_API_KEY
```

Optional repository variables:

```text
AGENT_MODEL=gpt-4.1-mini
JUDGE_MODEL=gpt-4.1
```

Generated JSON reports are uploaded as workflow artifacts.

## GitHub Pages Deployment

The workflow publishes `site/index.html` to GitHub Pages after successful non-PR
runs. To enable it:

1. Open the GitHub repository settings.
2. Go to `Pages`.
3. Set `Build and deployment` to `GitHub Actions`.
4. Save the setting.

After the workflow runs, the deployment URL appears in the `Deploy report dashboard`
job summary.
