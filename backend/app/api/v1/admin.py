import os
import aiofiles
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.user import User
from app.api.deps import get_current_user
from app.seed.seed_from_yaml import seed_from_yaml

router = APIRouter()

# Admin emails list (configure in .env or here)
ADMIN_EMAILS = os.getenv("ADMIN_EMAILS", "admin@example.com").split(",")

def verify_admin(current_user: User = Depends(get_current_user)):
    """Verify that user is an admin."""
    if current_user.email not in ADMIN_EMAILS:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to perform this action. Admin access required."
        )
    return current_user

@router.post("/courses/seed")
async def seed_course_from_yaml(
    file: UploadFile = File(...),
    admin: User = Depends(verify_admin),
    db: AsyncSession = Depends(get_db)
):
    """Seed course from YAML file upload."""
    
    if not file.filename.endswith(('.yml', '.yaml')):
        raise HTTPException(status_code=400, detail="Only YAML files are accepted.")
        
    # Save the file temporarily
    temp_file_path = f"app/seed/temp_{file.filename}"
    try:
        async with aiofiles.open(temp_file_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)
            
        # Run the seed function
        await seed_from_yaml(temp_file_path, db)
        
        return {"status": "success", "message": f"Successfully seeded course from {file.filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
