from sqlalchemy.orm import Session

from app.repositories import collection_repository, dashboard_repository, report_repository
from app.schemas.dashboard import DashboardSummary, LatestRun


def get_summary(db: Session) -> DashboardSummary:
    latest_report = dashboard_repository.get_latest_report(db)
    latest_runs = []
    for report in report_repository.list_latest_reports(db, limit=5):
        collection = collection_repository.get_by_id(db, report.collection_id) if report.collection_id else None
        latest_runs.append(
            LatestRun(
                report_id=report.id,
                collection_name=collection.name if collection else None,
                status=report.status,
                pass_rate=report.pass_rate,
                duration=report.duration,
                created_at=report.created_at,
            )
        )

    return DashboardSummary(
        project_count=dashboard_repository.count_projects(db),
        endpoint_count=dashboard_repository.count_endpoints(db),
        testcase_count=dashboard_repository.count_testcases(db),
        collection_count=dashboard_repository.count_collections(db),
        report_count=dashboard_repository.count_reports(db),
        today_run_count=dashboard_repository.count_today_reports(db),
        today_failed_count=dashboard_repository.count_today_failed_reports(db),
        pending_queue_count=dashboard_repository.count_queues_by_status(db, "Pending"),
        running_queue_count=dashboard_repository.count_queues_by_status(db, "Running"),
        latest_pass_rate=latest_report.pass_rate if latest_report else 0,
        latest_runs=latest_runs,
    )
