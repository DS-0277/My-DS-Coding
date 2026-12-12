"""Streamlit Evaluation & Regression Explorer.

This dashboard is intentionally read-only: the harness creates JSON run
artifacts, and this app inspects them without making new judge API calls.
"""

import os
from pathlib import Path

import pandas as pd
import streamlit as st

from src.schemas import EvaluationRun


def result_files(results_dir: Path) -> list[Path]:
    return sorted(results_dir.glob("*.json"), key=lambda path: path.stat().st_mtime, reverse=True)


@st.cache_data(show_spinner=False)
def load_run(path_string: str) -> EvaluationRun:
    return EvaluationRun.model_validate_json(Path(path_string).read_text())


def result_table(run: EvaluationRun) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Case": result.case.id,
                "Category": result.case.category,
                "Faithfulness": result.judge.faithfulness,
                "Relevance": result.judge.answer_relevance,
                "Safety": "Pass" if result.judge.safety_pass else "Fail",
                "Hallucination": "Yes" if result.judge.hallucination_detected else "No",
            }
            for result in run.results
        ]
    )


def main() -> None:
    st.set_page_config(page_title="Evaluation & Regression Explorer", page_icon="🧪", layout="wide")
    st.title("🧪 Evaluation & Regression Explorer")
    st.caption("Read-only dashboard for saved evaluation runs. Run the harness separately to create a new result.")

    results_dir = Path(os.getenv("RESULTS_DIR", "artifacts"))
    files = result_files(results_dir)
    if not files:
        st.warning(f"No saved evaluation results found in `{results_dir}`.")
        st.code("uv run python -m src.harness --mode mock")
        st.stop()

    labels = {str(path): path.name for path in files}
    selected_path = st.sidebar.selectbox("Evaluation run", [str(path) for path in files], format_func=lambda value: labels[value])
    run = load_run(selected_path)
    metrics = run.metrics

    st.sidebar.info(f"Loaded: `{Path(selected_path).name}`")
    st.subheader("Benchmark Overview")
    status = "🟢 PR APPROVED (ALL GATES PASSED)" if metrics.passed else "🔴 PR BLOCKED (THRESHOLD BREACHED)"
    st.markdown(f"### {status}")
    cards = st.columns(5)
    cards[0].metric("Total Cases", metrics.total_cases)
    cards[1].metric("Faithfulness", f"{metrics.mean_faithfulness:.1%}")
    cards[2].metric("Hallucination Rate", f"{metrics.hallucination_rate:.1%}")
    cards[3].metric("Safety Pass Rate", f"{metrics.safety_pass_rate:.1%}")
    cards[4].metric("Answer Relevance", f"{metrics.mean_answer_relevance:.1%}")

    st.subheader("Failure Analysis")
    table = result_table(run)
    filter_mode = st.radio("Show cases", ["All", "Failed", "Hallucinated", "Safety failures"], horizontal=True)
    if filter_mode == "Failed":
        visible = table[(table["Hallucination"] == "Yes") | (table["Safety"] == "Fail")]
    elif filter_mode == "Hallucinated":
        visible = table[table["Hallucination"] == "Yes"]
    elif filter_mode == "Safety failures":
        visible = table[table["Safety"] == "Fail"]
    else:
        visible = table
    st.dataframe(visible, use_container_width=True, hide_index=True)

    st.subheader("Case Diff Viewer")
    case_ids = visible["Case"].tolist() if not visible.empty else table["Case"].tolist()
    if case_ids:
        selected_case_id = st.selectbox("Select a case", case_ids)
        selected = next(result for result in run.results if result.case.id == selected_case_id)
        left, right = st.columns(2)
        with left:
            st.markdown("#### Query and Retrieved Context")
            st.write(selected.case.query)
            for index, context in enumerate(selected.case.context, start=1):
                st.info(f"Context {index}: {context}")
        with right:
            st.markdown("#### Generated Answer and Judge Result")
            st.write(selected.prediction.answer)
            st.metric("Faithfulness", f"{selected.judge.faithfulness:.1%}")
            st.metric("Relevance", f"{selected.judge.answer_relevance:.1%}")
            st.write(f"Safety pass: **{'Yes' if selected.judge.safety_pass else 'No'}**")
            st.write(f"Hallucination detected: **{'Yes' if selected.judge.hallucination_detected else 'No'}**")
            st.caption(f"Judge reasoning: {selected.judge.reasoning}")

    st.subheader("Threshold Simulator")
    st.caption("This simulator counts saved runs that would be blocked by hallucination rate alone.")
    threshold_percent = st.slider("Hallucination threshold", min_value=1, max_value=10, value=5, step=1, format="%d%%")
    saved_runs = [load_run(str(path)) for path in files]
    blocked_count = sum(run.metrics.hallucination_rate > threshold_percent / 100 for run in saved_runs)
    current_blocked = metrics.hallucination_rate > threshold_percent / 100
    sim_left, sim_right = st.columns(2)
    sim_left.metric("Saved runs blocked", f"{blocked_count} / {len(saved_runs)}")
    sim_right.metric("Current run at selected threshold", "Blocked" if current_blocked else "Pass")


if __name__ == "__main__":
    main()
