from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from datetime import datetime
from core.utilities.date_utilities import beginning_of_time, end_of_time, today
from core.models import BaseModel
from core.utilities.database_utilties import ModelUtilities as ModelUtil
# from .models_extended import *


# AUTOGEN_BEGIN_ClientExtension#
class ClientExtension(BaseModel):
    client_extension_id = models.CharField(max_length=  4, blank=False, unique=True , primary_key=True )
    type                = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name="+", default='000')
    status              = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name="+", default='001')
    client              = models.ForeignKey("static.Client", on_delete=models.CASCADE, related_name='client_extensions', default='000')
    currency            = models.ForeignKey("static.Currency", on_delete=models.CASCADE, related_name='+', default='99')
    static_flag         = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment    = models.TextField(blank=True , unique=False, primary_key=False)
    created_date        = models.DateTimeField(auto_now_add=True)
    last_updated        = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_client_extension'
        verbose_name_plural = 'client extension (res_client_extension)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'client_extension'
# AUTOGEN_END_ClientExtension#


# AUTOGEN_BEGIN_Event#
class Event(BaseModel):
    event_id            = models.CharField(max_length=  6, blank=False, unique=False, primary_key=True )
    parent_event        = models.ForeignKey("self", on_delete=models.CASCADE, to_field='event_id', related_name="+", db_column="parent_event_id", default=None, null=True)
    type                = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status              = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    client              = models.ForeignKey("static.Client", on_delete=models.CASCADE, related_name='+', default='999')
    hotel               = models.ForeignKey("static.Hotel", on_delete=models.CASCADE, related_name='+', default='A000')
    code                = models.CharField(max_length= 15, blank=True , unique=False, primary_key=False)
    description         = models.CharField(max_length= 60, blank=True , unique=False, primary_key=False)
    event_start_date    = models.DateField(default=beginning_of_time)
    event_end_date      = models.DateField(default=end_of_time)
    start_date          = models.DateTimeField(default=today)
    end_date            = models.DateTimeField(default=end_of_time)
    effective_status    = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name="+", db_column="effective_status_id", default='021')
    grouping            = models.CharField(max_length= 40, blank=True , unique=False, primary_key=False, default='')
    event_key           = models.CharField(max_length= 70, blank=False, unique=False, primary_key=False, default='')
    static_flag         = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment    = models.TextField(blank=True , unique=False, primary_key=False)
    created_date        = models.DateTimeField(auto_now_add=True)
    last_updated        = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_event'
        verbose_name_plural = 'events (res_event)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'event'
# AUTOGEN_END_Event#


# AUTOGEN_BEGIN_EventCategoryPrice#
class EventCategoryPrice(BaseModel):
    event_category_price_id = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    type                    = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status                  = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    event                   = models.ForeignKey("res.Event", on_delete=models.CASCADE, related_name='+', default='A00000')
    category                = models.ForeignKey("base.Category", on_delete=models.CASCADE, related_name='+', default='A0000')
    currency                = models.ForeignKey("static.Currency", on_delete=models.CASCADE, related_name='+', default='00')
    rate_type               = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='03B')
    occupancy_type          = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    price                   = models.DecimalField(max_digits= 10, decimal_places=  2, blank=False, unique=False, primary_key=False, default=0.00)
    start_date              = models.DateTimeField(default=beginning_of_time)
    end_date                = models.DateTimeField(default=end_of_time)
    effective_status        = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name="+", default='021')
    static_flag             = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment        = models.TextField(blank=True , unique=False, primary_key=False)
    created_date            = models.DateTimeField(auto_now_add=True)
    last_updated            = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_event_category_price'
        verbose_name_plural = 'event category prices (res_event_category_price)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'event_category_price'
# AUTOGEN_END_EventCategoryPrice#


# AUTOGEN_BEGIN_EventCurrency#
class EventCurrency(BaseModel):
    event_currency_id   = models.CharField(max_length=  5, blank=False, unique=False, primary_key=True )
    type                = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status              = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    event               = models.ForeignKey("res.Event", on_delete=models.CASCADE, related_name='+', default='A00000')
    currency            = models.ForeignKey("static.Currency", on_delete=models.CASCADE, related_name='+', default='00')
    start_date          = models.DateTimeField(default=beginning_of_time)
    end_date            = models.DateTimeField(default=end_of_time)
    effective_status    = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name="+", default='021')
    static_flag         = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment    = models.TextField(blank=True , unique=False, primary_key=False)
    created_date        = models.DateTimeField(auto_now_add=True)
    last_updated        = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_event_currency'
        verbose_name_plural = 'event/currencies (res_event_currency)'
        ordering            = []
        constraints         = [
            models.UniqueConstraint(fields=['event', 'currency'], name='unique_event_currency')
        ]
        
    def __str__(self):
        return 'event_currency'
# AUTOGEN_END_EventCurrency#


# AUTOGEN_BEGIN_EventRoom#
class EventRoom(BaseModel):
    event_room_id       = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    type                = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status              = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    event               = models.ForeignKey("res.Event", on_delete=models.CASCADE, related_name='+', default='A00000')
    room                = models.ForeignKey("res.Room", on_delete=models.CASCADE, related_name='+', default='A000')
    inventory_status    = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    notes               = models.TextField(blank=True , unique=False, primary_key=False, default='')
    static_flag         = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment    = models.TextField(blank=True , unique=False, primary_key=False)
    created_date        = models.DateTimeField(auto_now_add=True)
    last_updated        = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_event_room'
        verbose_name_plural = 'Event room inventory (res_event_room)'
        ordering            = []
        constraints         = [
            models.UniqueConstraint(fields=['event', 'room'], name='unique_event_room' )
        ]
        
    def __str__(self):
        return 'event_room'
# AUTOGEN_END_EventRoom#


# AUTOGEN_BEGIN_EventRoomAssignment#
class EventRoomAssignment(BaseModel):
    event_room_assignment_id = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    type                     = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status                   = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    event_room               = models.ForeignKey("res.EventRoom", on_delete=models.CASCADE, related_name='+', default='A00000')
    reservation              = models.ForeignKey("res.Reservation", on_delete=models.CASCADE, related_name='+', default='A00000')
    assignment_start_date    = models.DateField(default=today)
    assignment_end_date      = models.DateField(default=today)
    notes                    = models.TextField(blank=True , unique=False, primary_key=False, default='')
    static_flag              = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment         = models.TextField(blank=True , unique=False, primary_key=False)
    created_date             = models.DateTimeField(auto_now_add=True)
    last_updated             = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_event_room_assignment'
        verbose_name_plural = 'event room assignments (res_event_room_assignment)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'event_room_assignment'
# AUTOGEN_END_EventRoomAssignment#


# AUTOGEN_BEGIN_Floor#
class Floor(BaseModel):
    floor_id            = models.CharField(max_length=  4, blank=False, unique=True , primary_key=True )
    type                = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='999')
    status              = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    hotel               = models.ForeignKey("static.Hotel", on_delete=models.CASCADE, related_name='+', default='A000')
    order_by            = models.CharField(max_length=  2, blank=False, unique=False, primary_key=False, default='99')
    code                = models.CharField(max_length= 15, blank=False, unique=False, primary_key=False, default='')
    description         = models.CharField(max_length= 50, blank=False, unique=False, primary_key=False, default='')
    start_date          = models.DateTimeField(default=beginning_of_time)
    end_date            = models.DateTimeField(default=end_of_time)
    effective_status    = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name="+", default='021')
    grouping            = models.CharField(max_length= 30, blank=False, unique=False, primary_key=False, default='')
    floor_key           = models.CharField(max_length= 50, blank=False, unique=False, primary_key=False, default='')
    static_flag         = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment    = models.TextField(blank=True , unique=False, primary_key=False)
    created_date        = models.DateTimeField(auto_now_add=True)
    last_updated        = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_floor'
        verbose_name_plural = 'floors (res_floor)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'floor'
# AUTOGEN_END_Floor#


# AUTOGEN_BEGIN_Guest#
class Guest(BaseModel):
    guest_id                  = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    reservation               = models.ForeignKey("res.Reservation", on_delete=models.CASCADE, related_name='guests')
    type                      = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status                    = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    person                    = models.ForeignKey("base.Person", on_delete=models.CASCADE, related_name='+', default='A00000')
    responsible_guest         = models.ForeignKey("res.Guest", on_delete=models.CASCADE, related_name="+", default=None, null=True)
    booking_first_name        = models.CharField(max_length= 20, blank=False, unique=False, primary_key=False, default='')
    booking_last_name         = models.CharField(max_length= 20, blank=False, unique=False, primary_key=False, default='')
    booking_middle_name       = models.CharField(max_length= 40, blank=True , unique=False, primary_key=False, default='')
    booking_birth_date        = models.DateField(default=beginning_of_time)
    booking_gender_type       = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='700')
    grouping                  = models.CharField(max_length= 40, blank=True , unique=False, primary_key=False, default='')
    guest_key                 = models.CharField(max_length= 70, blank=False, unique=False, primary_key=False, default='')
    authorized_to_charge_flag = models.CharField(max_length=  1, blank=False, unique=False, primary_key=False, default='N')
    rfid_uid                  = models.CharField(max_length= 32, blank=False, unique=False, primary_key=False, default='')
    static_flag               = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment          = models.TextField(blank=True , unique=False, primary_key=False)
    created_date              = models.DateTimeField(auto_now_add=True)
    last_updated              = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_guest'
        verbose_name_plural = 'guests (res_guest)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'guest'
# AUTOGEN_END_Guest#


# AUTOGEN_BEGIN_GuestActivity#
class GuestActivity(BaseModel):
    guest_activity_id = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    guest             = models.ForeignKey("res.Guest", on_delete=models.CASCADE, related_name='+', default='A99999')
    type              = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status            = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    event             = models.ForeignKey("res.Event", on_delete=models.CASCADE, related_name='+', default='A00000')
    arrival_date      = models.DateTimeField(default=end_of_time)
    static_flag       = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment  = models.TextField(blank=True , unique=False, primary_key=False)
    created_date      = models.DateTimeField(auto_now_add=True)
    last_updated      = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_guest_activity'
        verbose_name_plural = 'guest activities (res_guest_activity)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'guest_activity'
# AUTOGEN_END_GuestActivity#


# AUTOGEN_BEGIN_GuestRoom#
class GuestRoom(BaseModel):
    guest_room_id    = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    guest            = models.ForeignKey("res.Guest", on_delete=models.CASCADE, related_name='guestRooms')
    room             = models.ForeignKey("res.Room", on_delete=models.CASCADE, related_name='+', default='A000')
    type             = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status           = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    arrival_date     = models.DateField(default=end_of_time)
    departure_date   = models.DateField(default=end_of_time)
    static_flag      = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment = models.TextField(blank=True , unique=False, primary_key=False)
    created_date     = models.DateTimeField(auto_now_add=True)
    last_updated     = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_guest_room'
        verbose_name_plural = 'guest rooms (res_guest_room)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'guest_room'
# AUTOGEN_END_GuestRoom#


# AUTOGEN_BEGIN_HotelExtension#
class HotelExtension(BaseModel):
    hotel_extension_id = models.CharField(max_length=  4, blank=False, unique=True , primary_key=True )
    hotel              = models.ForeignKey("static.Hotel", on_delete=models.CASCADE, related_name='hotel_extensions', default='A000')
    type               = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status             = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    current_event      = models.ForeignKey("res.Event", on_delete=models.CASCADE, related_name='+', default='A00000')
    currency           = models.ForeignKey("static.Currency", on_delete=models.CASCADE, related_name='+', default='99')
    static_flag        = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment   = models.TextField(blank=True , unique=False, primary_key=False)
    created_date       = models.DateTimeField(auto_now_add=True)
    last_updated       = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_hotel_extension'
        verbose_name_plural = 'hotels/cruise ships extension (res_hotel_extension)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'hotel_extension'
# AUTOGEN_END_HotelExtension#


# AUTOGEN_BEGIN_HotelItem#
class HotelItem(BaseModel):
    hotel_item_id        = models.CharField(max_length=  3, blank=False, unique=True , primary_key=True )
    hotel                = models.ForeignKey("static.Hotel", on_delete=models.CASCADE, related_name='+', default='A000')
    item                 = models.ForeignKey("base.Item", on_delete=models.CASCADE, related_name='+', default='A00000')
    type                 = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status               = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    special_item_type    = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    start_date           = models.DateTimeField(default=beginning_of_time)
    end_date             = models.DateTimeField(default=end_of_time)
    effective_status     = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name="+", default='021')
    static_flag          = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment     = models.TextField(blank=True , unique=False, primary_key=False)
    created_date         = models.DateTimeField(auto_now_add=True)
    last_updated         = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_hotel_item'
        verbose_name_plural = 'hotel items (special items) (res_hotel_item)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'hotel_item'
# AUTOGEN_END_HotelItem#


# AUTOGEN_BEGIN_Reservation#
class Reservation(BaseModel):
    reservation_id           = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    hotel                    = models.ForeignKey("static.Hotel", on_delete=models.CASCADE, related_name='+', default='A000')
    type                     = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status                   = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    travel_agency_company    = models.ForeignKey("base.Company", on_delete=models.CASCADE, related_name='+', default='A0000')
    event                    = models.ForeignKey("res.Event", on_delete=models.CASCADE, related_name='+', default='A99999')
    person                   = models.ForeignKey("base.Person", on_delete=models.CASCADE, related_name='+', default='A00000')
    contact_client_person    = models.ForeignKey("base.ClientPerson", on_delete=models.CASCADE, related_name='+', default='A00000')
    currency                 = models.ForeignKey("static.Currency", on_delete=models.CASCADE, related_name='+', default='00')
    room_count               = models.PositiveSmallIntegerField(default=0)
    grouping                 = models.CharField(max_length= 15, blank=True , unique=False, primary_key=False, default='')
    reservation_key          = models.CharField(max_length= 25, blank=False, unique=False, primary_key=False, default='')
    static_flag              = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment         = models.TextField(blank=True , unique=False, primary_key=False)
    created_date             = models.DateTimeField(auto_now_add=True)
    last_updated             = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_reservation'
        verbose_name_plural = 'reservation table (res_reservation)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'reservation'
# AUTOGEN_END_Reservation#


# AUTOGEN_BEGIN_ReservationPrice#
class ReservationPrice(BaseModel):
    reservation_price_id      = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    reservation               = models.ForeignKey("res.Reservation", on_delete=models.CASCADE, related_name='reservation_prices')
    type                      = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status                    = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    reservation_room_guest    = models.ForeignKey("res.ReservationRoomGuest", on_delete=models.CASCADE, related_name='+', default='A00000')
    reservation_room          = models.ForeignKey("res.ReservationRoom", on_delete=models.CASCADE, related_name='+', default='A00000')
    currency                  = models.ForeignKey("static.Currency", on_delete=models.CASCADE, related_name='+', default='00')
    quantity                  = models.DecimalField(max_digits= 10, decimal_places=  2, blank=False, unique=False, primary_key=False, default=1.00)
    price                     = models.DecimalField(max_digits= 10, decimal_places=  2, blank=False, unique=False, primary_key=False, default=0.00)
    amount                    = models.DecimalField(max_digits= 10, decimal_places=  2, blank=False, unique=False, primary_key=False, default=0.00)
    static_flag               = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment          = models.TextField(blank=True , unique=False, primary_key=False)
    created_date              = models.DateTimeField(auto_now_add=True)
    last_updated              = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_reservation_price'
        verbose_name_plural = 'reservation prices (res_reservation_price)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'reservation_price'
# AUTOGEN_END_ReservationPrice#


# AUTOGEN_BEGIN_ReservationRoom#
class ReservationRoom(BaseModel):
    reservation_room_id = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    reservation         = models.ForeignKey("res.Reservation", on_delete=models.CASCADE, related_name='reservation_rooms')
    type                = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status              = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    category            = models.ForeignKey("base.Category", on_delete=models.CASCADE, related_name='+', default='A0001')
    room                = models.ForeignKey("res.Room", on_delete=models.CASCADE, related_name='+', default='A999')
    occupancy           = models.PositiveSmallIntegerField(default=0)
    order_by            = models.CharField(max_length=  2, blank=True , unique=False, primary_key=False, default="99")
    adult_count         = models.PositiveSmallIntegerField(default=0)
    child_count         = models.PositiveSmallIntegerField(default=0)
    infant_count        = models.PositiveSmallIntegerField(default=0)
    static_flag         = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment    = models.TextField(blank=True , unique=False, primary_key=False)
    created_date        = models.DateTimeField(auto_now_add=True)
    last_updated        = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_reservation_room'
        verbose_name_plural = 'reservation rooms (res_reservation_room)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'reservation_room'
# AUTOGEN_END_ReservationRoom#


# AUTOGEN_BEGIN_ReservationRoomGuest#
class ReservationRoomGuest(BaseModel):
    reservation_room_guest_id             = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    reservation_room                      = models.ForeignKey("res.ReservationRoom", on_delete=models.CASCADE, related_name='reservation_room_guests')
    type                                  = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='03T')
    status                                = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    person                                = models.ForeignKey("base.Person", on_delete=models.CASCADE, related_name='+', default='A00000')
    responsible_reservation_room_guest    = models.ForeignKey("res.ReservationRoomGuest", on_delete=models.SET_NULL, related_name="+", default=None, null=True)
    occupancy_type                        = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='03Q')
    guest_number                          = models.CharField(max_length=  2, blank=False, unique=False, primary_key=False, default='00')
    booking_first_name                    = models.CharField(max_length= 20, blank=False, unique=False, primary_key=False, default='')
    booking_last_name                     = models.CharField(max_length= 20, blank=False, unique=False, primary_key=False, default='')
    booking_middle_name                   = models.CharField(max_length= 40, blank=True , unique=False, primary_key=False, default='')
    booking_birth_date                    = models.DateField(default=beginning_of_time)
    booking_gender_type                   = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='700')
    grouping                              = models.CharField(max_length= 40, blank=True , unique=False, primary_key=False, default='')
    reservation_room_guest_key            = models.CharField(max_length= 70, blank=False, unique=False, primary_key=False, default='')
    authorized_to_charge_flag             = models.CharField(max_length=  1, blank=False, unique=False, primary_key=False, default='N')
    rfid_uid                              = models.CharField(max_length= 32, blank=False, unique=False, primary_key=False, default='')
    static_flag                           = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment                      = models.TextField(blank=True , unique=False, primary_key=False)
    created_date                          = models.DateTimeField(auto_now_add=True)
    last_updated                          = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_reservation_room_guest'
        verbose_name_plural = 'reservation room guests (res_reservation_room_guest)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'reservation_room_guest'
# AUTOGEN_END_ReservationRoomGuest#


# AUTOGEN_BEGIN_Room#
class Room(BaseModel):
    room_id             = models.CharField(max_length=  4, blank=False, unique=True , primary_key=True )
    type                = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='999')
    status              = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    client              = models.ForeignKey("static.Client", on_delete=models.CASCADE, related_name='+', default='999')
    hotel               = models.ForeignKey("static.Hotel", on_delete=models.CASCADE, related_name='+', default='A000')
    category            = models.ForeignKey("base.Category", on_delete=models.CASCADE, related_name='+', default='A9999')
    floor               = models.ForeignKey("res.Floor", on_delete=models.CASCADE, related_name='+', default='A000')
    order_by            = models.CharField(max_length=  2, blank=False, unique=False, primary_key=False, default='99')
    code                = models.CharField(max_length= 15, blank=False, unique=False, primary_key=False, default='')
    description         = models.CharField(max_length= 50, blank=False, unique=False, primary_key=False, default='')
    start_date          = models.DateTimeField(default=beginning_of_time)
    end_date            = models.DateTimeField(default=end_of_time)
    effective_status    = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name="+", default='021')
    lower_berths        = models.IntegerField(default=0)
    upper_berths        = models.IntegerField(default=0)
    maximum_occupancy   = models.IntegerField(default=0)
    accessible_flag     = models.CharField(max_length=  1, blank=False, unique=False, primary_key=False, default='N')
    static_flag         = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    grouping            = models.CharField(max_length= 30, blank=False, unique=False, primary_key=False, default='')
    internal_comment    = models.TextField(blank=True , unique=False, primary_key=False)
    room_key            = models.CharField(max_length= 50, blank=False, unique=False, primary_key=False, default='')
    created_date        = models.DateTimeField(auto_now_add=True)
    last_updated        = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_room'
        verbose_name_plural = 'rooms (res_room)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'room'
# AUTOGEN_END_Room#


# AUTOGEN_BEGIN_Transaction#
class Transaction(BaseModel):
    transaction_id              = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    type                        = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status                      = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='01N')
    hotel                       = models.ForeignKey("static.Hotel", on_delete=models.CASCADE, related_name='+', default='A000')
    event                       = models.ForeignKey("res.Event", on_delete=models.CASCADE, related_name='+', default='A00000')
    guest                       = models.ForeignKey("res.Guest", on_delete=models.CASCADE, related_name='+')
    server_guest                = models.ForeignKey("res.Guest", on_delete=models.CASCADE, related_name='+')
    currency                    = models.ForeignKey("static.Currency", on_delete=models.CASCADE, related_name='+', default='00')
    user                        = models.ForeignKey("base.User", on_delete=models.CASCADE, related_name='+', default='A99999')
    description                 = models.CharField(max_length= 50, blank=True , unique=False, primary_key=False)
    external_reference          = models.CharField(max_length= 50, blank=True , unique=False, primary_key=False, default='')
    external_authorization_code = models.CharField(max_length= 25, blank=True , unique=False, primary_key=False, default='')
    static_flag                 = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment            = models.TextField(blank=True , unique=False, primary_key=False)
    created_date                = models.DateTimeField(auto_now_add=True)
    last_updated                = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_transaction'
        verbose_name_plural = 'transactions: sales and payments (res_transaction)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'transaction'
# AUTOGEN_END_Transaction#


# AUTOGEN_BEGIN_TransactionItem#
class TransactionItem(BaseModel):
    transaction_item_id   = models.CharField(max_length=  6, blank=False, unique=True , primary_key=True )
    transaction           = models.ForeignKey("res.Transaction", on_delete=models.CASCADE, related_name='transaction_items')
    item                  = models.ForeignKey("base.Item", on_delete=models.CASCADE, related_name='+')
    type                  = models.ForeignKey("static.Type", on_delete=models.CASCADE, related_name='+', default='000')
    status                = models.ForeignKey("static.Status", on_delete=models.CASCADE, related_name='+', default='001')
    description           = models.CharField(max_length= 60, blank=True , unique=False, primary_key=False)
    description_extension = models.CharField(max_length= 60, blank=True , unique=False, primary_key=False)
    quantity              = models.DecimalField(max_digits= 10, decimal_places=  2, blank=False, unique=False, primary_key=False, default=0.00)
    price                 = models.DecimalField(max_digits= 10, decimal_places=  2, blank=False, unique=False, primary_key=False, default=0.00)
    service_rate          = models.DecimalField(max_digits=  8, decimal_places=  4, blank=False, unique=False, primary_key=False, default=0.00)
    discount_rate         = models.DecimalField(max_digits=  8, decimal_places=  4, blank=False, unique=False, primary_key=False, default=0.00)
    discount_flat         = models.DecimalField(max_digits= 10, decimal_places=  2, blank=False, unique=False, primary_key=False, default=0.00)
    allowance             = models.DecimalField(max_digits= 10, decimal_places=  2, blank=False, unique=False, primary_key=False, default=0.00)
    static_flag           = models.CharField(max_length=  1, blank=True , unique=False, primary_key=False, default='N')
    internal_comment      = models.TextField(blank=True , unique=False, primary_key=False)
    created_date          = models.DateTimeField(auto_now_add=True)
    last_updated          = models.DateTimeField(auto_now=True)

    class Meta:
        db_table            = 'res_transaction_item'
        verbose_name_plural = 'Transaction Items (res_transaction_item)'
        ordering            = []
        constraints         = []
        
    def __str__(self):
        return 'transaction_item'
# AUTOGEN_END_TransactionItem#


