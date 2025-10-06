from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class ApartmentDetails:
    number_of_rooms: Optional[str] = None
    total_area: Optional[float] = None  # в м²
    kitchen_area: Optional[float] = None  # в м²
    living_area: Optional[float] = None  # в м²
    floor: Optional[str] = None
    balcony: Optional[str] = None
    additional_features: Optional[str] = None
    room_types: Optional[str] = None
    bathroom: Optional[str] = None
    renovation: Optional[str] = None
    furniture: Optional[str] = None
    appliances: Optional[str] = None
    internet_tv: Optional[str] = None

@dataclass
class RentalConditions:
    deposit: Optional[str] = None
    utility_payments: Optional[str] = None
    other_utilities: Optional[str] = None

@dataclass
class Rules:
    children_allowed: Optional[bool] = None
    pets_allowed: Optional[bool] = None
    smoking_allowed: Optional[bool] = None

@dataclass
class RosreestrVerification:
    owners_count: Optional[int] = None
    last_owner_change: Optional[str] = None
    restrictions: Optional[str] = None,
    another_problems: Optional[str] = None

@dataclass
class Location:
    address: List[str] = field(default_factory=list)
    metro_proximity: List[str] = field(default_factory=list)
    latitude: Optional[str] = None
    longitude: Optional[str] = None

@dataclass
class Apartment:
    price: str = field(default_factory=str)
    details: ApartmentDetails = field(default_factory=ApartmentDetails)
    rental_conditions: RentalConditions = field(default_factory=RentalConditions)
    rules: Rules = field(default_factory=Rules)
    rosreestr: RosreestrVerification = field(default_factory=RosreestrVerification)
    location: Location = field(default_factory=Location)


