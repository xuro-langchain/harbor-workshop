# Harbor workshop

A hands-on workshop on evaluating agents with [Harbor](https://www.harborframework.com/) and LangSmith. It is one notebook, [`harbor-workshop/01_harbor.ipynb`](harbor-workshop/01_harbor.ipynb), and it takes about 45 minutes.

Most evals read an agent's answer and score it. This workshop covers agents whose job is to leave files behind. You'll run an agent that gives a correct answer and hands over a script that breaks the following month. Then, you'll catch that failure with a test the agent never saw.

The notebook is saved with its outputs from a run in RBC's LangSmith workspace, so you can read it from top to bottom without running anything, and its links open for members of that workspace. The [workshop's README](harbor-workshop/README.md) lists what you'll do, what a run costs and what each file is.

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
# Edit .env: add your LangSmith API key and your Anthropic API key

# 4. Open the workshop
uv run jupyter lab harbor-workshop/01_harbor.ipynb
```

| Key | Purpose | Source |
|---|---|---|
| `LANGSMITH_API_KEY` | Tracing, datasets, experiments and sandboxes | <https://smith.langchain.com> |
| `LANGSMITH_WORKSPACE_ID` | Which workspace to use | Already set to RBC's workspace in `.env.example` |
| `ANTHROPIC_API_KEY` | The models | <https://console.anthropic.com> |

## Where it lands in LangSmith

Everything the workshop makes goes under one agent, **Workshops**. The notebook makes the agent if it is missing.

| What | Where |
|---|---|
| The agent | [Workshops](https://smith.langchain.com/o/54b80873-d53c-45af-bb07-81a66af307d0/a/workshops) |
| Traces of the local run in part 1 | The agent's Development environment, project `workshops-development` |
| The four tasks | The dataset [`harbor-workshop-month-end`](https://smith.langchain.com/o/54b80873-d53c-45af-bb07-81a66af307d0/datasets/72660c54-faf0-4046-b4a6-30450a86bf7f) |
| Each Harbor job | One experiment on that dataset, named after the agent that ran, for example `reconciler-e791be` |

The links above and the links in the notebook's outputs point at RBC's workspace, where we last ran it on December 7. They open for members of that workspace. When you run the notebook yourself, it prints links to your own experiments.

Your `.env` is the only thing to fill in. The model is called with your Anthropic API key directly, so there is no gateway or model configuration to set up.

All data is synthetic.
