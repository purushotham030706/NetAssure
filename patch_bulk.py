import re

with open('backend/app/api/configs.py', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace(
    'from app.models.schemas import (\n    AuditRunSummary,',
    'from app.models.schemas import (\n    BulkUploadResult,\n    AuditRunSummary,'
)

text = re.sub(
    r'@router\.post\("/configs/bulk".*?return responses',
    '''@router.post("/configs/bulk", response_model=list[BulkUploadResult], status_code=status.HTTP_201_CREATED)
async def ingest_configurations_bulk(
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
) -> list[BulkUploadResult]:
    """Ingest multiple network device configurations safely without failing the entire batch on a single error."""
    service = IngestionService(db)
    responses = []
    
    for file in files:
        if file.filename:
            raw_bytes = await file.read()
            try:
                # Manage transaction safely per file
                resp = service.ingest(
                    raw_bytes,
                    filename=file.filename,
                    custom_hostname=None,
                )
                responses.append(BulkUploadResult(filename=file.filename, success=True, configuration=resp))
            except Exception as e:
                db.rollback()
                error_msg = getattr(e, 'detail', str(e))
                responses.append(BulkUploadResult(filename=file.filename, success=False, error=error_msg))
            
    return responses''',
    text,
    flags=re.DOTALL
)

with open('backend/app/api/configs.py', 'w', encoding='utf-8') as f:
    f.write(text)
