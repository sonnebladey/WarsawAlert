from fastapi import APIRouter, HTTPException, Query, Depends
from app.schemas.report import ReportCreate, ReportResponse, ReportUpdate, ReportStatus
from sqlalchemy.orm import Session
from app.database import get_db 
from app.models.report import Report
from sqlalchemy import select 

# APIRouter - create a group of endpoints
# prefix - automatically adds prefix for all endpoints here 
# tags - groups endpoint in swagger
router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)



@router.post("", response_model=ReportResponse, status_code=201)
def post_report(report: ReportCreate, db: Session = Depends(get_db)):
    new_report = Report(
        **report.model_dump()
    )  # convert from pydantic-data into asgumets
    # sqlalchemy constuctors-models (from dictionery into normal code)

    db.add(new_report)
    db.commit()
    db.refresh(new_report)  # reloads the object from the db (adds indexes after commit)
    return new_report


@router.get("", response_model=list[ReportResponse])  # return a list of reports
def get_reports(
    status: ReportStatus | None = None,  # None = None -> the parameter is not essential
    category: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    statement = select(Report)

    if status is not None:
        statement = statement.where(Report.status == status)

    if category is not None:
        statement = statement.where(Report.category == category)

    statement = statement.order_by(Report.id)
    statement = statement.limit(limit)
    statement = statement.offset(offset)

    reports = db.scalars(statement).all()
    return reports


@router.get("/{report_id}", response_model=ReportResponse)
def get_post(report_id: int, db: Session = Depends(get_db)):
    report = db.get(
        Report, report_id
    )  # find by key and can use object which is already in identity map
    # without sending the additional sql request

    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.delete("/{report_id}", status_code=204)
def delete_report(report_id: int, db: Session = Depends(get_db)):
    report = db.get(Report, report_id)

    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    db.delete(report)
    db.commit()


@router.patch("/{report_id}", response_model=ReportResponse)
def update_report(report_id: int, data: ReportUpdate, db: Session = Depends(get_db)):
    report = db.get(Report, report_id)

    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")

    if data.status is not None:
        report.status = data.status.value  # value takes enum value

    db.commit()
    db.refresh(report)

    return report
