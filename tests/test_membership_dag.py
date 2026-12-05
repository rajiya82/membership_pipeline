from src.membership_dag import dag, run_membership_etl


def test_dag_configuration() -> None:
    assert dag.dag_id == "hourly_membership_applications"
    assert "0 * * * *" in str(dag.timetable)
    assert dag.catchup is False
    assert dag.max_active_runs == 1


def test_dag_contains_membership_task() -> None:
    assert "process_membership_applications" in dag.task_dict


def test_membership_etl_callable_is_defined() -> None:
    assert callable(run_membership_etl)
