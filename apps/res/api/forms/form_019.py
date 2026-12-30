from typing import Optional
from anova_api import settings
from apps.base.utilities.user_utilities import get_user_travel_agency_company
from apps.res.models import ReservationRoom, ReservationRoomGuest, Event
from apps.static.table_api_views.form_api_views import AuthorizedResFormAPIView
from apps.static.utilities.client_utilities import get_client_extension
from constants import form_constants, process_constants, company_constants, status_constants, type_constants, \
    client_constants
from collections import defaultdict
from copy import deepcopy


class Form019APIView(AuthorizedResFormAPIView):
    process_id = process_constants.FORM_019
    form_id = form_constants.BOOKING

    def __init__(self):
        super().__init__()
        self.currency = None

    def load_request(self, request, *args, **kwargs):
        super().load_request(request, *args, **kwargs)

    def load_models(self, request):
        super().load_models(request)

        self.client_extension = get_client_extension(self.client_id)

    def get_field_value(self, field):
        test_data = RESERVATION_TEST_DATA.get(self.client_id, None)

        if settings.DEBUG and test_data and field.name in test_data:
            value = test_data[field.name]
        elif field.name == 'travel_agency_company_id':
            company = get_user_travel_agency_company(self.user_id, self.client_id)
            if company:
                value = company['company_id']
            else:
                value = company_constants.NOT_APPLICABLE
        elif field.name == 'currency_id':
            value = self.client_extension.currency_id if self.client_extension else None
        else:
            value = super().get_field_value(field)

        return value

    def get_collection(self, field):
        collection = []

        if field.name == 'reservation_rooms':
            reservation_rooms = ReservationRoom.objects.filter(
                reservation_id=self.record_id,
                status_id=status_constants.ACTIVE,
            ).order_by(
                'order_by'
            ).values(
                'reservation_room_id',
                'status_id',
                'order_by',
                'adult_count',
                'child_count',
                'infant_count',
                'category_id',
                'room_id',
            )

            reservation_room_guests = ReservationRoomGuest.objects.filter(
                reservation_room__reservation_id=self.record_id,
                reservation_room__status_id=status_constants.ACTIVE,
                status_id=status_constants.ACTIVE,
            ).order_by(
                'guest_number',
            ).values(
                'reservation_room_guest_id',
                'reservation_room_id',
                'status_id',
                'person_id',
                'occupancy_type_id',
                'guest_number',
                'booking_first_name',
                'booking_last_name',
                'booking_middle_name',
                'booking_birth_date',
                'booking_gender_type_id',
            )

            if settings.DEBUG and self.record_id == 'new':
                collection = deepcopy(RESERVATION_ROOMS_TEST_DATA)
                guests = deepcopy(RESERVATION_ROOM_GUESTS_TEST_DATA)
            else:
                collection = list(reservation_rooms)
                guests = list(reservation_room_guests)

            # Group guests by reservation room
            guests_by_room = defaultdict(list)

            for guest in guests:
                guests_by_room[guest['reservation_room_id']].append(guest)

            # Attach guests to their respective rooms
            for room in collection:
                room['reservation_room_guests'] = guests_by_room[room['reservation_room_id']]
        # elif field.name == 'reservation_room_guests':
        #     reservation_room_guests = ReservationRoomGuest.objects.filter(
        #         reservation_room__reservation_id=self.record_id,
        #         reservation_room__status_id=status_constants.ACTIVE,
        #         status_id=status_constants.ACTIVE,
        #     ).order_by(
        #         'reservation_room__order_by',
        #         'guest_number',
        #     ).values(
        #         'reservation_room_guest_id',
        #         'reservation_room_id',
        #         'reservation_room__order_by',
        #         'status_id',
        #         'person_id',
        #         'occupancy_type_id',
        #         'guest_number',
        #         'booking_first_name',
        #         'booking_last_name',
        #         'booking_middle_name',
        #         'booking_birth_date',
        #         'booking_gender_type_id',
        #     )
        #     collection = list(reservation_room_guests)
        #     if settings.DEBUG and self.record_id == 'new':
        #         collection = RESERVATION_ROOM_GUESTS_TEST_DATA
        # elif field.name == 'reservation_prices':
        #     reservation_prices = ReservationPrice.objects.filter(
        #         reservation_id=self.record_id,
        #         status_id=status_constants.ACTIVE,
        #     ).order_by(
        #     ).values(
        #         'reservation_price_id',
        #         'type_id',
        #     )
        #     collection = list(reservation_prices)
        # else:
        #     collection = super().get_collection(field)
        #
        return collection

    def get_reservation_rooms(self):
        if settings.DEBUG and self.record_id == 'new':
            reservation_rooms = deepcopy(RESERVATION_ROOMS_TEST_DATA)
        else:
            reservation_rooms = list(
                ReservationRoom.objects.filter(
                    reservation_id=self.record_id,
                    status_id=status_constants.ACTIVE,
                ).order_by(
                    'order_by'
                ).values(
                    'reservation_room_id',
                    'status_id',
                    'order_by',
                    'adult_count',
                    'child_count',
                    'infant_count',
                    'category_id',
                    'room_id',
                )
            )

        reservation_room_guests = self.get_reservation_room_guests()

        guests_by_room = defaultdict(list)

        for guest in reservation_room_guests:
            guests_by_room[guest['reservation_room_id']].append(guest)

        for room in reservation_rooms:
            room['reservation_room_guests'] = guests_by_room[room['reservation_room_id']]

        return reservation_rooms

    def get_reservation_room_guests(self):
        if settings.DEBUG and self.record_id == 'new':
            return deepcopy(RESERVATION_ROOM_GUESTS_TEST_DATA)

        reservation_room_guests = ReservationRoomGuest.objects.filter(
            reservation_room__reservation_id=self.record_id,
            reservation_room__status_id=status_constants.ACTIVE,
            status_id=status_constants.ACTIVE,
        ).order_by(
            'reservation_room__order_by',
            'guest_number',
        ).values(
            'reservation_room_guest_id',
            'reservation_room_id',
            'status_id',
            'person_id',
            'occupancy_type_id',
            'guest_number',
            'booking_first_name',
            'booking_last_name',
            'booking_middle_name',
            'booking_birth_date',
            'booking_gender_type_id',
        )

        return list(reservation_room_guests)

    # def pre_post(self, request):
    #     super().pre_post(request)
    #
    #     record = self.record
    #
    #     if 'event_id' in record:
    #         event_id = record['event_id']
    #         self.event = Event.objects.filter(event_id=event_id).first()
    #
    #         if self.event:
    #             record['hotel_id'] = self.event.hotel_id
    #
    #
    # def validate(self, request):
    #     super().validate(request)
    #
    #     record = self.record
    #
    #     if 'hotel_id' not in record:
    #         self.add_message('Hotel/Ship Id is required',)

    def _post(self, request, *args, **kwargs):
        # record = self.record
        # print('hi')
        # self.add_message('Under construction', http_status_id=status_constants.HTTP_BAD_REQUEST)
        super()._post(request, *args, **kwargs)


RESERVATION_TEST_DATA = {
    client_constants.ANOVA_SEA: {
        'contact_client_person_id':  '00000C',
        # 'category1_id': '0008V',
        # 'category2_id': '0008W'
    }
}

RESERVATION_ROOMS_TEST_DATA = [
    {
        'reservation_room_id': 'TMP001',
        'status_id': status_constants.ACTIVE,
        'order_by': 1,
        'adult_count': 1,
        'child_count': 0,
        'infant_count': 0,
        'category_id': '0008V',
        'room_id': None,
    },
    {
        'reservation_room_id': 'TMP002',
        'status_id': status_constants.ACTIVE,
        'order_by': 2,
        'adult_count': 1,
        'child_count': 1,
        'infant_count': 0,
        'category_id': '0008W',
        'room_id': None,
    },
]
RESERVATION_ROOM_GUESTS_TEST_DATA = [
    {
        'reservation_room_guest_id': 'TMP001',
        'reservation_room_id': 'TMP001',
        'guest_number': '01',
        'booking_first_name': 'John',
        'booking_last_name': 'Burke',
        'booking_middle_name': '',
        'booking_birth_date': '1965-06-08',
        'occupancy_type_id': type_constants.RESERVATION_ROOM_GUEST_ADULT,
    },
    {
        'reservation_room_guest_id': 'TMP002',
        'reservation_room_id': 'TMP002',
        'guest_number': '01',
        'booking_first_name': 'Emily',
        'booking_last_name': 'Burke',
        'booking_middle_name': '',
        'booking_birth_date': '2002-10-30',
        'occupancy_type_id': type_constants.RESERVATION_ROOM_GUEST_ADULT,
    },
    {
        'reservation_room_guest_id': 'TMP003',
        'reservation_room_id': 'TMP002',
        'guest_number': '02',
        'booking_first_name': 'Evelyn',
        'booking_last_name': 'Burke',
        'booking_middle_name': '',
        'booking_birth_date': '2009-02-11',
        'occupancy_type_id': type_constants.RESERVATION_ROOM_GUEST_CHILD,
    }
]
