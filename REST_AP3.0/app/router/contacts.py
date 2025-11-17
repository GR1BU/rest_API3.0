from slowapi.decorator import rate_limit

@router.post("/", status_code=201)
@rate_limit("10/minute")  # або user-specific: key_func повинен врахувати user id
def create_contact(..., current_user=Depends(get_current_user)):
    ...
