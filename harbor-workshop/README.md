# Harbor: Open Ended Simulations

This is a hands-on workshop on [Harbor](https://www.harborframework.com/), in one notebook. It takes about 45 minutes with a LangChain engineer, or you can work through it on your own.

Most evals read an agent's answer and score it. This workshop covers agents whose job is to leave files behind. You'll run an agent that gives a correct answer and hands over a script that breaks the following month. Then, you'll catch that failure with a test the agent never saw.

## What you'll do

1. Run a finance agent on a month-end reconciliation, and see why its answer can't tell you whether it did the job
2. Take a Harbor task apart: the instruction, the sandbox, and the verifier
3. Run the tasks on LangSmith sandboxes, and read the results as a LangSmith experiment
4. Improve the agent, and prove it on the same tasks
5. Improve the verifier, so that good work and bad work get scores that are far apart

## Setup

Follow the setup in the [top-level README](../README.md), then open the notebook:

```bash
uv run jupyter lab harbor-workshop/01_harbor.ipynb
```

This workshop needs a LangSmith workspace with sandboxes turned on. You don't need Docker, because every trial runs in a LangSmith sandbox.

The agent runs on Claude Haiku 5.5 by default. It's cheap, and a smaller model makes more of the mistakes that this workshop covers. You can change `MODEL` in `.env` to try another one.

## What a run costs

The notebook runs the agent 17 times: once on your machine, and two Harbor jobs of eight trials each. When we ran it from top to bottom, each Harbor job took about two minutes and the reference solutions took 20 seconds.

## What's here

```
harbor-workshop/
├── 01_harbor.ipynb        the workshop
├── run.sh                 the same Harbor runs, from a terminal
├── agent/
│   ├── agent.py           the agent from part 1, as a function that Harbor calls
│   ├── AGENTS.md          the team's guide, used in part 4
│   └── langgraph.json     how Harbor finds the agent
├── tasks/                 four Harbor tasks, one per month
│   └── march-close/
│       ├── instruction.md
│       ├── task.toml
│       ├── environment/   the sandbox: a Dockerfile and the month's two files
│       ├── solution/      a reference solution, to test the task itself
│       └── tests/         the verifier, and a month the agent never sees
└── utils/
    ├── make_tasks.py      generates the tasks. Edit it to add a month of your own
    ├── task_template/     what every task starts from
    ├── langsmith_plugin.py  Harbor's LangSmith plugin, with the agent's files and the verifier's output added
    └── workspace.py       small helpers for the notebook
```

## From a terminal

You can also run everything that the notebook runs directly from a terminal, from this folder:

```bash
./run.sh oracle                      # the reference solutions: every task should score 1.0
./run.sh reconciler -k 2             # the agent, two trials per task
./run.sh reconciler_with_guide -k 2  # the agent with the team's guide
```

## What we saw

These results are from our own runs on Claude Haiku 5.5, with two trials per task. Your results should be close to these, with some variation from run to run.

| | This month's answer | Script works on an unseen month | Reward |
|---|---|---|---|
| The agent | 8 of 8 | 0 of 8 | 0.86 |
| The agent with the team's guide | 8 of 8 | 8 of 8 | 1.00 |
