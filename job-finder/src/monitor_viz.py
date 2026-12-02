"""Stage 6: Monitor & Viz — pipeline metrics and visualization dashboard."""


def get_metrics(db_path: str = "offers.db") -> dict:
    """Fetch status counts from DB (URLs vs Opportunities vs Applied vs Interviews)."""
    raise NotImplementedError("Pipeline depends on earlier stages.")


def analyze_process(metrics: dict) -> str:
    """Analyze pipeline bottlenecks and success rates."""
    raise NotImplementedError("MDA Gap 37 (KPI Definitions) must be resolved first.")


def visualize(metrics: dict) -> None:
    """Render the visualization dashboard (e.g., Streamlit, Dash, or simple plots)."""
    raise NotImplementedError("MDA Gap 36 (Dashboard Framework) must be resolved first.")


if __name__ == "__main__":
    raise NotImplementedError("Pipeline not yet implemented.")
