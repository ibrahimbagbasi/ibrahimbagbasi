from pydantic import BaseModel, Field, ConfigDict, EmailStr, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    CUSTOMER = "customer"
    ADMIN = "admin"
    STAFF = "staff"


class AppointmentStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    NO_SHOW = "no_show"


class PaymentStatus(str, Enum):
    NONE = "none"
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"


class NotificationChannel(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    WHATSAPP = "whatsapp"


class BaseMongoModel(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)


class UserCreate(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    password: Optional[str] = None


class UserResponse(BaseMongoModel):
    id: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    role: UserRole
    isActive: bool = True
    createdAt: datetime


class LoginRequest(BaseModel):
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    password: str


class OTPRequest(BaseModel):
    phone: str


class OTPVerify(BaseModel):
    phone: str
    code: str


class ServiceCreate(BaseModel):
    name: str
    description: str = ""
    category: str
    durationMin: int
    price: float
    isActive: bool = True


class ServiceResponse(BaseMongoModel):
    id: str
    name: str
    description: str
    category: str
    durationMin: int
    price: float
    isActive: bool
    createdAt: datetime


class StaffCreate(BaseModel):
    displayName: str
    specialties: List[str] = []
    isActive: bool = True


class StaffResponse(BaseMongoModel):
    id: str
    displayName: str
    specialties: List[str]
    isActive: bool
    createdAt: datetime


class WorkingHoursCreate(BaseModel):
    dayOfWeek: int = Field(..., ge=0, le=6)
    startTime: str
    endTime: str
    breaks: List[Dict[str, str]] = []
    isClosed: bool = False


class WorkingHoursResponse(BaseMongoModel):
    id: str
    dayOfWeek: int
    startTime: str
    endTime: str
    breaks: List[Dict[str, str]]
    isClosed: bool


class SpecialClosureCreate(BaseModel):
    date: str
    reason: str
    isFullDay: bool = True
    ranges: List[Dict[str, str]] = []


class SpecialClosureResponse(BaseMongoModel):
    id: str
    date: str
    reason: str
    isFullDay: bool
    ranges: List[Dict[str, str]]


class CouponCreate(BaseModel):
    code: str
    type: str = Field(..., pattern="^(percent|fixed)$")
    value: float
    minAmount: float = 0
    startAt: Optional[datetime] = None
    endAt: Optional[datetime] = None
    usageLimitTotal: Optional[int] = None
    usageLimitPerUser: int = 1
    allowedServiceIds: List[str] = []
    allowedCategoryIds: List[str] = []
    allowedStaffIds: List[str] = []
    firstBookingOnly: bool = False
    isActive: bool = True


class CouponResponse(BaseMongoModel):
    id: str
    code: str
    type: str
    value: float
    minAmount: float
    startAt: Optional[datetime]
    endAt: Optional[datetime]
    usageLimitTotal: Optional[int]
    usageLimitPerUser: int
    allowedServiceIds: List[str]
    allowedCategoryIds: List[str]
    allowedStaffIds: List[str]
    firstBookingOnly: bool
    isActive: bool
    currentUsage: int = 0


class CouponValidateRequest(BaseModel):
    code: str
    serviceId: str
    staffId: Optional[str] = None
    amount: float


class CouponValidateResponse(BaseModel):
    valid: bool
    discountAmount: float = 0
    message: str = ""


class AppointmentCreate(BaseModel):
    serviceId: str
    staffId: Optional[str] = None
    startDateTime: datetime
    noteCustomer: str = ""
    couponCode: Optional[str] = None
    loyaltyPointsUsed: int = 0


class AppointmentResponse(BaseMongoModel):
    id: str
    customerId: str
    customerName: str
    serviceId: str
    serviceName: str
    staffId: Optional[str]
    staffName: Optional[str]
    startDateTime: datetime
    endDateTime: datetime
    status: AppointmentStatus
    noteCustomer: str
    noteAdmin: str
    priceSnapshot: float
    durationSnapshot: int
    couponCodeApplied: Optional[str]
    discountAmount: float
    loyaltyPointsUsed: int
    loyaltyDiscountAmount: float
    paymentStatus: PaymentStatus
    providerPaymentRef: Optional[str]
    createdAt: datetime


class AppointmentApprove(BaseModel):
    noteAdmin: str = ""


class AppointmentReject(BaseModel):
    reason: str


class AppointmentCancel(BaseModel):
    reason: str = ""


class AppointmentReschedule(BaseModel):
    newStartDateTime: datetime
    newStaffId: Optional[str] = None
    adminNote: str = ""


class BusinessSettingsResponse(BaseMongoModel):
    timezone: str
    autoApprove: bool
    cancelWindowHours: int
    bufferMin: int
    slotStepMin: int
    loyaltyEarnRate: float
    loyaltyRedemptionRate: float
    loyaltyMaxRedemptionPercent: int


class BusinessSettingsUpdate(BaseModel):
    autoApprove: Optional[bool] = None
    cancelWindowHours: Optional[int] = None
    bufferMin: Optional[int] = None
    slotStepMin: Optional[int] = None
    loyaltyEarnRate: Optional[float] = None
    loyaltyRedemptionRate: Optional[float] = None
    loyaltyMaxRedemptionPercent: Optional[int] = None


class NotificationPreferencesUpdate(BaseModel):
    emailEnabled: bool = True
    smsEnabled: bool = False
    whatsappEnabled: bool = False


class NotificationPreferencesResponse(BaseMongoModel):
    emailEnabled: bool
    smsEnabled: bool
    whatsappEnabled: bool


class PaymentIntentRequest(BaseModel):
    appointmentId: str


class PaymentIntentResponse(BaseModel):
    url: str
    sessionId: str


class LoyaltyBalance(BaseModel):
    balance: int
    transactions: List[Dict[str, Any]] = []
