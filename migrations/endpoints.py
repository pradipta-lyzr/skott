from fastapi import APIRouter, HTTPException

from migrations.service import get_current_version, migrate_to_version_2, migrate_to_version_3

router = APIRouter(prefix="/v1/migrations")


@router.get("/current_version")
async def get_current_version_endpoint():
    current_version = get_current_version()
    return {"current_schema_version": current_version}



@router.post("/migrate")
async def migrate_to_version_endpoint(version: int):
    current_version = get_current_version()

    if version <= current_version:
        raise HTTPException(status_code=400, detail=f"Schema is already at version {current_version} or higher.")

    if version == 2:
        migration_result = migrate_to_version_2()
    if version == 3:
        migration_result =  migrate_to_version_3()
    else:
        raise HTTPException(status_code=400, detail="Unsupported migration version.")

    return {
        "message": f"Migration to version {version} completed.",
        "migration_result": migration_result
    }