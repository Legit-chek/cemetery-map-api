import time
from app.tasks.celery_app import celery_app
from app.db.session import SessionLocal
from app.models import TaskStatus, Cemetery, Burial

@celery_app.task(bind=True)
def generate_report(self, owner_id: int, delayed_seconds: int = 0):
    # delayed_seconds используется API как countdown, здесь повторно не ждем
    db = SessionLocal()
    try:
        row = db.query(TaskStatus).filter(TaskStatus.task_id == self.request.id).first()
        if row:
            row.status = "in_progress"
            db.commit()
        total_cemeteries = db.query(Cemetery).count()
        total_burials = db.query(Burial).count()
        time.sleep(3)  # имитация тяжелого формирования DOC/XLS отчета
        result = f"Отчет сформирован: кладбищ={total_cemeteries}, захоронений={total_burials}"
        if row:
            row.status = "success"
            row.result = result
            db.commit()
        return result
    except Exception as exc:
        if row:
            row.status = "failed"
            row.result = str(exc)
            db.commit()
        raise
    finally:
        db.close()
