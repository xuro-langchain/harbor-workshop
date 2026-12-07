#!/bin/bash
# Run the month-end tasks with Harbor. Each trial runs in its own LangSmith sandbox, and each job is one experiment.
#
#   ./run.sh oracle                        The reference solutions. Proves that each task can be solved.
#   ./run.sh reconciler                    The agent.
#   ./run.sh reconciler_with_guide         The agent with the team's guide.
#   ./run.sh reconciler -k 3               Options after the name go to Harbor. This one runs each task three times.
set -euo pipefail
cd "$(dirname "$0")"
set -a; . ../.env; set +a
export PYTHONPATH=.   # So that Harbor can import the plugin in utils/.
export LANGSMITH_PROJECT=$(uv run python -m utils.workspace)   # The Development project of the agent Workshops.

who=${1:-reconciler}
extra=("${@:2}")
name=$who-$(date +%H%M%S)   # One experiment for each job.
common=(-p tasks --env langsmith -y -o "${HARBOR_JOBS:-jobs}"
        --plugin utils.langsmith_plugin:WorkshopPlugin --pk dataset_name=harbor-workshop-month-end --pk "experiment_name=$name"
        ${extra[@]+"${extra[@]}"})

if [ "$who" = oracle ]; then
  uv run harbor run "${common[@]}" -a oracle
else
  model_settings=(--ae "ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY")
  [ -z "${ANTHROPIC_BASE_URL:-}" ] || model_settings+=(--ae "ANTHROPIC_BASE_URL=$ANTHROPIC_BASE_URL")
  uv run harbor run "${common[@]}" --agent langgraph --ak project_path=./agent --ak "graph=$who" \
    --model "${MODEL:-anthropic:claude-haiku-5-5}" "${model_settings[@]}"
fi
echo "Experiment: $name"
