from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from datetime import datetime, timezone, timedelta
import uuid

from app.database import get_db
from app.schemas.auth import (
    FarmerRegisterRequest, CustomerRegisterRequest, RegisterResponse,
    OTPVerifyRequest, TokenResponse, LoginRequest, ForgotPasswordRequest,
    ResetPasswordRequest, ResendOTPRequest, FcmTokenRequest, UserInfo
)
from app.models.farmer import Farmer
from app.models.customer import Customer
from app.models.notification import Admin, OTP
from app.utils.security import get_password_hash, verify_password, create_access_token
from app.utils.otp import generate_otp, send_otp_sms
from app.dependencies import get_current_user
from slowapi import Limiter
from slowapi.util import get_remote_address

router = APIRouter(prefix="/auth", tags=["Authentication"])
limiter = Limiter(key_func=get_remote_address)


@router.post("/register/farmer", status_code=201, response_model=RegisterResponse)
@limiter.limit("5/minute")
async def register_farmer(request: Request, payload: FarmerRegisterRequest, db: AsyncSession = Depends(get_db)):
    # Check if email or mobile exists
    stmt = select(Farmer).where(or_(Farmer.email == payload.email, Farmer.mobile == payload.mobile))
    result = await db.execute(stmt)
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Email or mobile already registered")
        
    hashed_pwd = get_password_hash(payload.password)
    
    new_farmer = Farmer(
        name=payload.name,
        mobile=payload.mobile,
        email=payload.email,
        password_hash=hashed_pwd,
        farm_name=payload.farm_name,
        farm_address=payload.farm_address,
        village=payload.village,
        district=payload.district,
        state=payload.state,
        pincode=payload.pincode,
        latitude=payload.latitude,
        longitude=payload.longitude,
        aadhaar_number=payload.aadhaar_number,
        bank_account=payload.bank_account,
        ifsc_code=payload.ifsc_code,
        upi_id=payload.upi_id,
        is_active=False,
        is_approved=False
    )
    db.add(new_farmer)
    await db.flush() # to get user_id
    
    otp_code = generate_otp()
    otp_record = OTP(
        mobile=new_farmer.mobile,
        otp=otp_code,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10)
    )
    db.add(otp_record)
    await db.commit()
    
    await send_otp_sms(new_farmer.mobile, otp_code)
    return RegisterResponse(user_id=new_farmer.id, message="OTP sent to mobile")

@router.post("/register/customer", status_code=201, response_model=RegisterResponse)
@limiter.limit("5/minute")
async def register_customer(request: Request, payload: CustomerRegisterRequest, db: AsyncSession = Depends(get_db)):
    stmt = select(Customer).where(or_(Customer.email == payload.email, Customer.phone == payload.phone))
    result = await db.execute(stmt)
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Email or mobile already registered")
        
    hashed_pwd = get_password_hash(payload.password)
    new_customer = Customer(
        name=payload.name,
        phone=payload.phone,
        email=payload.email,
        password_hash=hashed_pwd,
        address=payload.address,
        pincode=payload.pincode,
        latitude=payload.latitude,
        longitude=payload.longitude,
        is_active=False
    )
    db.add(new_customer)
    await db.flush()
    
    otp_code = generate_otp()
    otp_record = OTP(
        mobile=new_customer.phone,
        otp=otp_code,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10)
    )
    db.add(otp_record)
    await db.commit()
    
    await send_otp_sms(new_customer.phone, otp_code)
    return RegisterResponse(user_id=new_customer.id, message="OTP sent to mobile")

@router.post("/verify-otp", response_model=TokenResponse)
async def verify_otp(request: OTPVerifyRequest, db: AsyncSession = Depends(get_db)):
    # Find user first to get mobile number
    user = None
    mobile = None
    is_approved = None
    profile_image = None
    
    if request.user_type == "farmer":
        result = await db.execute(select(Farmer).where(Farmer.id == request.user_id))
        user = result.scalars().first()
        if user:
            mobile = user.mobile
            is_approved = user.is_approved
            profile_image = user.profile_image
    elif request.user_type == "customer":
        result = await db.execute(select(Customer).where(Customer.id == request.user_id))
        user = result.scalars().first()
        if user:
            mobile = user.phone
            is_approved = True
            profile_image = getattr(user, 'profile_image', None)
            
    if not user or not mobile:
        raise HTTPException(status_code=404, detail="User not found")
        
    # Find valid OTP by mobile
    stmt = select(OTP).where(
        OTP.mobile == mobile,
        OTP.otp == request.otp,
        OTP.is_used == False,
        OTP.expires_at > datetime.now(timezone.utc)
    ).order_by(OTP.created_at.desc())
    
    result = await db.execute(stmt)
    otp_record = result.scalars().first()
    
    if not otp_record:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
        
    otp_record.is_used = True
    user.is_active = True
    await db.commit()
    
    # Generate JWT
    token_data = {"sub": str(user.id), "role": request.user_type, "name": user.name}
    token = create_access_token(token_data)
    
    return TokenResponse(
        access_token=token,
        user=UserInfo(
            id=user.id,
            name=user.name,
            email=user.email,
            role=request.user_type,
            is_approved=is_approved,
            profile_image=profile_image
        )
    )

@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
async def login(request: Request, payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = None
    
    if payload.role == "farmer":
        stmt = select(Farmer).where(or_(Farmer.email == payload.identifier, Farmer.mobile == payload.identifier))
        result = await db.execute(stmt)
        user = result.scalars().first()
    elif payload.role == "customer":
        stmt = select(Customer).where(or_(Customer.email == payload.identifier, Customer.phone == payload.identifier))
        result = await db.execute(stmt)
        user = result.scalars().first()
    elif payload.role == "admin":
        stmt = select(Admin).where(Admin.email == payload.identifier)
        result = await db.execute(stmt)
        user = result.scalars().first()
        
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect identifier or password")
        
    # Temporarily bypassed for MVP: allow farmers to login without admin approval
    # if payload.role == "farmer" and not getattr(user, "is_approved", True):
    #     raise HTTPException(status_code=403, detail="Account pending admin approval")
    
    if payload.role == "farmer" and not getattr(user, "is_active", True):
        raise HTTPException(status_code=403, detail="Account not activated. Please verify OTP.")
        
    if hasattr(user, "is_active") and not user.is_active:
        raise HTTPException(status_code=403, detail="Account is inactive. Please verify OTP.")
        
    token_data = {"sub": str(user.id), "role": payload.role, "name": user.name}
    token = create_access_token(token_data)
    
    return TokenResponse(
        access_token=token,
        user=UserInfo(
            id=user.id,
            name=user.name,
            email=user.email,
            role=payload.role,
            is_approved=getattr(user, "is_approved", True),
            profile_image=getattr(user, "profile_image", None)
        )
    )

@router.post("/forgot-password")
async def forgot_password(request: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    user = None
    if request.role == "farmer":
        result = await db.execute(select(Farmer).where(Farmer.mobile == request.mobile))
        user = result.scalars().first()
    elif request.role == "customer":
        result = await db.execute(select(Customer).where(Customer.phone == request.mobile))
        user = result.scalars().first()
        
    if not user:
        # Don't reveal user existence
        return {"message": "If account exists, OTP has been sent."}
        
    otp_code = generate_otp()
    otp_record = OTP(
        mobile=request.mobile,
        otp=otp_code,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10)
    )
    db.add(otp_record)
    await db.commit()
    
    await send_otp_sms(request.mobile, otp_code)
    return {"message": "If account exists, OTP has been sent."}

@router.post("/reset-password")
async def reset_password(request: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    # Find user by mobile
    user = None
    if request.role == "farmer":
        result = await db.execute(select(Farmer).where(Farmer.mobile == request.mobile))
        user = result.scalars().first()
    elif request.role == "customer":
        result = await db.execute(select(Customer).where(Customer.phone == request.mobile))
        user = result.scalars().first()
        
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    # Verify OTP
    stmt = select(OTP).where(
        OTP.mobile == request.mobile,
        OTP.otp == request.otp,
        OTP.is_used == False,
        OTP.expires_at > datetime.now(timezone.utc)
    ).order_by(OTP.created_at.desc())
    
    result = await db.execute(stmt)
    otp_record = result.scalars().first()
    
    if not otp_record:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
        
    otp_record.is_used = True
    user.password_hash = get_password_hash(request.new_password)
    await db.commit()
    
    return {"message": "Password reset successfully"}

@router.post("/resend-otp")
async def resend_otp(request: ResendOTPRequest, db: AsyncSession = Depends(get_db)):
    user = None
    mobile = None
    if request.user_type == "farmer":
        result = await db.execute(select(Farmer).where(Farmer.id == request.user_id))
        user = result.scalars().first()
        if user: mobile = user.mobile
    elif request.user_type == "customer":
        result = await db.execute(select(Customer).where(Customer.id == request.user_id))
        user = result.scalars().first()
        if user: mobile = user.phone
        
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    otp_code = generate_otp()
    otp_record = OTP(
        mobile=mobile,
        otp=otp_code,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10)
    )
    db.add(otp_record)
    await db.commit()
    
    await send_otp_sms(mobile, otp_code)
    return {"message": "OTP resent successfully"}

@router.put("/fcm-token")
async def update_fcm_token(
    request: FcmTokenRequest, 
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    user = current_user["user"]
    user.fcm_token = request.fcm_token
    await db.commit()
    return {"message": "FCM token updated successfully"}
