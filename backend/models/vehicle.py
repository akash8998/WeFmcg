from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum
import uuid

class VehicleType(str, Enum):
    TRUCK = "truck"
    VAN = "van"
    PICKUP = "pickup"
    MOTORCYCLE = "motorcycle"
    BICYCLE = "bicycle"
    OTHER = "other"

class VehicleStatus(str, Enum):
    ACTIVE = "active"
    MAINTENANCE = "maintenance"
    INACTIVE = "inactive"

class Vehicle(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    owner_id: str  # Reference to User with role=owner
    vehicle_number: str
    vehicle_type: VehicleType
    status: VehicleStatus = VehicleStatus.ACTIVE
    make: str
    model: str
    year: int
    capacity: Optional[str] = None  # e.g., "500 kg", "2 tons"
    fuel_type: Optional[str] = None  # petrol, diesel, electric, etc.
    license_expiry: Optional[datetime] = None
    insurance_expiry: Optional[datetime] = None
    puc_expiry: Optional[datetime] = None  # Pollution Under Control
    driver_name: Optional[str] = None
    driver_phone: Optional[str] = None
    driver_license: Optional[str] = None
    current_location: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class VehicleCreate(BaseModel):
    vehicle_number: str
    vehicle_type: VehicleType
    make: str
    model: str
    year: int
    capacity: Optional[str] = None
    fuel_type: Optional[str] = None
    license_expiry: Optional[datetime] = None
    insurance_expiry: Optional[datetime] = None
    puc_expiry: Optional[datetime] = None
    driver_name: Optional[str] = None
    driver_phone: Optional[str] = None
    driver_license: Optional[str] = None
    current_location: Optional[str] = None

class VehicleUpdate(BaseModel):
    vehicle_number: Optional[str] = None
    vehicle_type: Optional[VehicleType] = None
    status: Optional[VehicleStatus] = None
    make: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    capacity: Optional[str] = None
    fuel_type: Optional[str] = None
    license_expiry: Optional[datetime] = None
    insurance_expiry: Optional[datetime] = None
    puc_expiry: Optional[datetime] = None
    driver_name: Optional[str] = None
    driver_phone: Optional[str] = None
    driver_license: Optional[str] = None
    current_location: Optional[str] = None

class VehicleResponse(BaseModel):
    id: str
    owner_id: str
    owner_name: Optional[str] = None
    vehicle_number: str
    vehicle_type: VehicleType
    status: VehicleStatus
    make: str
    model: str
    year: int
    capacity: Optional[str] = None
    fuel_type: Optional[str] = None
    license_expiry: Optional[datetime] = None
    insurance_expiry: Optional[datetime] = None
    puc_expiry: Optional[datetime] = None
    driver_name: Optional[str] = None
    driver_phone: Optional[str] = None
    driver_license: Optional[str] = None
    current_location: Optional[str] = None
    created_at: datetime