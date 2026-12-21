from pydantic import BaseModel, EmailStr, ConfigDict, Field
from uuid import UUID
from datetime import datetime

class EmployeeBase(BaseModel):
    full_name: str
    position: str | None = None
    department: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    
class EmployeeCreate(EmployeeBase):
    pass

class EmployeeResponse(EmployeeBase):
    id: UUID
    model_config = ConfigDict(from_attributes=True)
    
class AssetBase(BaseModel):
    name: str
    type: str | None = None
    ip_address: str | None = None
    notes: str | None = None
    
class AssetCreate(AssetBase):
    pass

class AssetResponse(AssetBase):
    id: UUID
    model_config = ConfigDict(from_attributes=True)
    
class CredentialBase(BaseModel):
    asset_id: UUID
    employee_id: UUID | None = None
    login: str
    password: str
    notes: str | None = None

class CredentialCreate(CredentialBase):
    pass

class CredentialResponse(CredentialBase):
    id: UUID
    model_config = ConfigDict(from_attributes=True)
    
class InstructionBase(BaseModel):
    title: str
    content: str
    category: str
    
class InstructionCreate(InstructionBase):
    pass

class InstructionResponse(InstructionBase):
    id: UUID
    model_config = ConfigDict(from_attributes=True)
    
class UserBase(BaseModel):
    username: str
    
class UserCreate(UserBase):
    password: str = Field(min_length=6, max_length=128)
    
    
class UserResponse(UserBase):
    id: UUID
    model_config = ConfigDict(from_attributes=True)
    
class SubscriptionBase(BaseModel):
    name: str
    service_url: str | None = None
    expires_at: datetime
    notify_days_before: int = Field(default=7, ge=0, le=365)
    contact_info: str
    notes: str | None = None
    
class SubscriptionCreate(SubscriptionBase):
    pass

class SubscriptionResponse(SubscriptionBase):
    id: UUID
    is_notified: bool
    model_config = ConfigDict(from_attributes=True)
    
    
class UserLogin(BaseModel):
    username: str
    password: str
    
class UserRegister(BaseModel):
    username: str
    password: str
    
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    
class EmployeeUpdate(BaseModel):
    full_name: str | None = None
    position: str | None = None
    department: str | None = None
    phone: str | None = None
    email: EmailStr | None = None

class AssetUpdate(BaseModel):
    name: str | None = None
    type: str | None = None
    ip_address: str | None = None
    notes: str | None = None

class CredentialUpdate(BaseModel):
    login: str | None = None
    password: str | None = None
    notes: str | None = None
    
class SubscriptionBase(BaseModel):
    name: str
    service_url: str | None = None
    expires_at: datetime
    notify_days_before: int = 7
    contact_info: str
    notes: str | None = None

class SubscriptionCreate(SubscriptionBase):
    pass

class SubscriptionUpdate(BaseModel):
    name: str | None = None
    service_url: str | None = None
    expires_at: datetime | None = None
    notify_days_before: int | None = None
    contact_info: str | None = None
    notes: str | None = None

class SubscriptionResponse(SubscriptionBase):
    id: UUID
    is_notified: bool
    model_config = ConfigDict(from_attributes=True)