# Harbor workshop

A hands-on workshop on evaluating agents with [Harbor](https://www.harborframework.com/) and LangSmith. It is one notebook, [`harbor-workshop/01_harbor.ipynb`](harbor-workshop/01_harbor.ipynb), and it takes about 45 minutes.

Most evals read an agent's answer and score it. This workshop covers agents whose job is to leave files behind. You'll run an agent that gives a correct answer and hands over a script that breaks the following month. Then, you'll catch that failure with a test the agent never saw.

The notebook is saved with its outputs, so you can read it from top to bottom without running anything. The [workshop's README](harbor-workshop/README.md) lists what you'll do, what a run costs and what each file is.

## Pre-requisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- A LangSmith workspace with sandboxes turned on
- An Anthropic API key

You don't need Docker, because every trial runs in a LangSmith sandbox.

## Setup

```bash
# 1. Clone this repository
git clone https://github.com/xuro-langchain/harbor-workshop.git
cd harbor-workshop

# 2. Install dependencies
uv sync

# 3. Add your keys
cp .env.example .env
# Edit .env and fill it in

# 4. Open the workshop
uv run jupyter lab harbor-workshop/01_harbor.ipynb
```

| Key | Purpose | Source |
|---|---|---|
| `LANGSMITH_API_KEY` | Tracing, datasets, experiments and sandboxes | <https://smith.langchain.com> |
| `LANGSMITH_WORKSPACE_ID` | Which workspace to use | LangSmith Settings → Workspace |
| `ANTHROPIC_API_KEY` | The models | <https://console.anthropic.com> |

All data is synthetic. The LangSmith links in the notebook's outputs point at the workspace where it was last run, so they open only for members of that workspace. Run the notebook to get links to your own experiments.
