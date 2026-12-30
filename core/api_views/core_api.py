import os, json
from rest_framework.response import Response
from rest_framework.generics import GenericAPIView

from apps.base.utilities.hotel_utilities import get_hotel_extension
from apps.res.models import HotelExtension, ClientExtension
from apps.static.models import Process, Hotel, Type
from constants import constants, status_constants, role_constants, type_constants, currency_constants
from constants import hotel_constants
from apps.base.models import User, UserRole, RoleProcess
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.permissions import BasePermission
from decimal import Decimal, InvalidOperation
from django.http import JsonResponse
from core.services.core_service import CoreService
from core.services.log_service import LogService

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema_view

from core.api_views.api_params import ParamSpec, _to_str, PARAM_DEFINITIONS
from dataclasses import replace
from django.utils import timezone
from core.utilities.api_utilities import process_supports_method, required_flag_for_method
from core.utilities.api_utilities import get_client_ip
from core.utilities.data_transformation_utilities import flat_record, transform_keys, format_response
from core.utilities.api_docs_utilties import override_parameters, params_for
from typing import Optional, Type as TypingType, cast
from django.db.models import Q, F
from core.utilities.data_transformation_utilities import transform_records
from core.utilities.date_utilities import end_of_time
from django.core.exceptions import ObjectDoesNotExist


class CoreAPIView(GenericAPIView):
    # 1. Static docs / schema config
    DOC_CONTEXT = {
        # 'user_id': '002149',
        'username': 'Acme API Consumer, Inc.',
    }
    DOC_PARAMETERS = [
        OpenApiParameter(
            name='shape',
            type=OpenApiTypes.STR,
            default='nested',
            location='query',
            required=False,
            description='Result shape. (nested or flat)'
        ),
    ]
    DOC_PARAMETER_OVERRIDES = {}
    DOC_GET_ONLY_PARAMETERS = []
    DOC_POST_ONLY_PARAMETERS = []
    RECORD_DICT = []

    # 2. Static runtime/config
    PARAM_DEFINITIONS = PARAM_DEFINITIONS
    PARAM_NAMES = ('shape', 'debugFlag', 'hotelId')
    PARAM_OVERRIDES = {
        'hotelId': dict(
            required_get=False,
            required_post=False,
            required_patch=False,
            default=None
        ),
        # 'debugFlag': dict(required_get=True, allowed=('Y', 'N'))
    }

    process_id = None
    request_method = None
    patchable_fields = set()
    patch_fields_whitelist = []
    home_currency = {
        'currency_id': currency_constants.USD,
        'code': 'USD',
    }

    # 3.Class methods / static methods
    @classmethod
    def get_doc_context(cls):
        context = {}

        for base in reversed(cls.__mro__):
            if hasattr(base, 'DOC_CONTEXT'):
                context.update(getattr(base, 'DOC_CONTEXT', {}))

        return context

    # @classmethod
    # def get_doc_parameters(cls):
    #     parameters = []
    #
    #     for base in reversed(cls.__mro__):
    #         if hasattr(base, 'DOC_PARAMETERS'):
    #             parameters.extend(getattr(base, 'DOC_PARAMETERS', []))
    #
    #     for base in reversed(cls.__mro__):
    #         overrides = getattr(base, 'DOC_PARAMETER_OVERRIDES', {})
    #         for name, override_dict in overrides.items():
    #             print(f'override_dict: {override_dict}')
    #             parameters = override_parameters(parameters, name, **override_dict)
    #
    #     return list(parameters)

    @classmethod
    def get_doc_parameters(cls):
        parameters = []

        for base in reversed(cls.__mro__):
            if hasattr(base, 'DOC_PARAMETERS'):
                parameters.extend(getattr(base, 'DOC_PARAMETERS', []))

        excluded_names = set()

        for base in reversed(cls.__mro__):
            overrides = getattr(base, 'DOC_PARAMETER_OVERRIDES', {})
            for name, override_dict in overrides.items():
                if override_dict.get('exclude'):
                    excluded_names.add(name)
                else:
                    parameters = override_parameters(parameters, name, **override_dict)

        parameters = [p for p in parameters if p.name not in excluded_names]

        return list(parameters)

    @classmethod
    def get_doc_post_only_parameters(cls):
        post_only_parameters = []

        for base in reversed(cls.__mro__):
            if hasattr(base, 'DOC_POST_ONLY_PARAMETERS'):
                post_only_parameters.extend(getattr(base, 'DOC_POST_ONLY_PARAMETERS', []))

        return list(post_only_parameters)

    @classmethod
    def get_doc_get_only_parameters(cls):
        get_only_parameters = []

        for base in reversed(cls.__mro__):
            if hasattr(base, 'DOC_GET_ONLY_PARAMETERS'):
                get_only_parameters.extend(getattr(base, 'DOC_GET_ONLY_PARAMETERS', []))

        return list(get_only_parameters)

    @classmethod
    def get_schema(cls):
        return extend_schema_view()

    def initial(self, request, *args, **kwargs):
        # safe default
        self.access_user_id = None
        self.request_method = request.method.upper()
        # allow child classes to decide how to handle authentication
        try:
            super().initial(request, *args, **kwargs)
        except Exception as e:
            self.add_message(f'{str(e)} [core_api.initial() error]', http_status_id=status_constants.HTTP_UNAUTHORIZED)

    # def dispatch(self, request, *args, **kwargs):
    #     # Set third_party_flag before the view logic runs
    #     # self.third_party_flag = kwargs.pop('thirdPartyFlag', 'N')
    #     return super().dispatch(request, *args, **kwargs)
    def dispatch(self, request, *args, **kwargs):
        response = None
        error = None

        try:
            response = super().dispatch(request, *args, **kwargs)
            return response

        except Exception as exc:
            error = exc
            raise

        finally:
            LogService.log(
                message='Request completed' if not error else str(error),
                level='ERROR' if error else 'INFO',
                request=request,
                response=response,
                error=error,
                process_id=self.process_id,
            )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        CoreService.seed_database()
        self.http_status_id = status_constants.HTTP_OK
        # self.http_status = status.HTTP_200_OK
        self.http_statuses = CoreService.get_http_statuses()
        self.third_party_flag = 'N'
        self.debug_flag = None
        self.params = {}
        self.message = None
        self.messages = []
        self.context = {}
        self.data = {}
        self.request_id = ''
        self.user_id = None
        self.user = None
        self.access_user_id = None
        self.access_user = None
        self.response_format = 'camel_case'
        self.redirect = None
        self.result_shape = '#'
        self.today = timezone.localdate()
        self.client_ip = '000.000.000.000'
        self.request_data = None
        self.request_data_required = False
        self.client_id = None
        self.hotel_id = None
        self.hotel: Optional[Hotel] = None
        self.hotel_extension: Optional[HotelExtension] = None
        self.client_extension: Optional[ClientExtension] = None
        self.role_id = None
        self.type_id = None
        self.lookups = {}

    def is_get(self):
        return self.request_method == 'GET'

    def is_post(self):
        return self.request_method == 'POST'

    def is_patch(self):
        is_patch = self.request_method == 'PATCH'

        return is_patch

    def get_param_overrides(self):
        merged = {}

        # base → subclass so subclass wins
        for cls in reversed(self.__class__.mro()):
            overrides_map = getattr(cls, 'PARAM_OVERRIDES', None)
            if overrides_map:
                merged.update(overrides_map)

        return merged

    def get_param_spec(self, key, param_overrides=None):
        param_overrides = param_overrides or {}
        spec = self.PARAM_DEFINITIONS[key]

        if key in param_overrides:
            overrides = param_overrides[key]
            spec = replace(self.PARAM_DEFINITIONS[key], **overrides)

        return spec

    def get_param_from_spec(self, spec):
        if self.is_get():
            required = spec.required_get
        elif self.is_post():
            required = spec.required_post
        elif self.is_patch():
            required = spec.required_patch
        else:
            required = False
        # required = spec.required_get if self.is_get() else spec.required_post

        value = self.get_param(
            key=spec.name,
            default_value=spec.default,
            required=required,
            parameter_type=getattr(spec, 'parameter_type', None),
        )
        # print(f'Processing param: {spec.name}, raw value: {value}')

        if self.success:
            # if value is None:  # or value == '':
            #     return value
            #
            try:
                value = spec.cast(value)
            except Exception as e:
                raise ValueError(f'{spec.name}: {e}')

            if value:
                allowed = spec.allowed
                if allowed is not None:
                    allowed_values = allowed() if callable(allowed) else allowed
                    if value not in allowed_values:
                        valid = ', '.join(str(x) for x in allowed_values)
                        message = f'invalid {spec.name} {value}. valid {spec.name} values: {valid}'
                        self.add_message(message, http_status_id=status_constants.HTTP_BAD_REQUEST)
                        return None

                # Assign to target attribute (new, spec-driven)
            dest = getattr(spec, 'dest', None)
            if dest:
                setattr(self, dest, value)

        return value

    def get_param(self, key, default_value, required=False, parameter_type=None):
        ret_value = default_value
        param_exists = True
        if hasattr(self, 'kwargs') and key in self.kwargs:
            ret_value = self.kwargs.get(key)
        elif key in self.request.GET:
            ret_value = self.request.GET[key]
        else:
            param_exists = False

        if required and not ret_value:
            message = f'missing parameter: {key}'
            self.add_message(message, http_status_id=status_constants.HTTP_BAD_REQUEST)
            ret_value = None
        else:
            # self.params[key] = ret_value

            if parameter_type and parameter_type == 'decimal':
                try:
                    ret_value = Decimal(ret_value)
                    # self.params[key] = ret_value
                except InvalidOperation as e:
                    message = f'{key} format error. expecting {parameter_type}:  {str(e)}'
                    self.add_message(message, http_status_id=status_constants.HTTP_BAD_REQUEST)

        # if ret_value or required:
        if required or param_exists:
            self.params[key] = ret_value

        # print(f'{key} = {ret_value}')
        return ret_value

    def load_request(self, request, *args, **kwargs):
        self.request_id = getattr(request, "request_id", "unknown")

        try:
            param_overrides = self.get_param_overrides()

            for key in dict.fromkeys(self.PARAM_NAMES):  # doing this to eliminate duplicates
                spec = self.get_param_spec(key, param_overrides)
                self.get_param_from_spec(spec)
        except Exception as e:
            message = f'error loading request parameters: {str(e)}'
            self.add_message(message, http_status_id=status_constants.HTTP_BAD_REQUEST)

        if hasattr(request.user, 'user_id'):
            self.user_id = request.user.user_id
        else:
            self.user_id = None  # or 'anonymous', or skip setting it

        self.access_user_id = self.user_id

        if self.success:
            self.client_ip = get_client_ip(request)
        if self.success:
            self.load_request_data(request)

    def load_request_data(self, request):
        try:
            data = request.data
            # data = json.loads(request.body.decode('utf-8'))
            if data and not isinstance(data, list):
                data = [data, ]

            if self.request_data_required and not data:
                message = f'body missing or invalid format'
                self.set_message(message, http_status_id=status_constants.HTTP_BAD_REQUEST)

            self.request_data = data

        except json.JSONDecodeError as e:
            if self.request_data_required:
                message = f'body missing or invalid format: {str(e)}'
                self.set_message(message, http_status_id=status_constants.HTTP_BAD_REQUEST)
        except Exception as e:
            message = f'error loading request body: {str(e)}'
            self.set_message(message, http_status_id=status_constants.HTTP_BAD_REQUEST)

        if not self.success:
            pass

    def load_models(self, request):
        # self.load_lookups()

        if self.is_get():
            self.load_models_get(request)
        elif self.is_post():
            self.load_models_post(request)
        elif self.is_patch():
            self.load_models_patch(request)

        # even if a public url, the user may be logged in, so we can still get the user object
        try:
            self.user = User.objects.get(pk=self.user_id)
        # except User.DoesNotExist:
        except ObjectDoesNotExist:
            pass

        if self.hotel_id:
            self.hotel = Hotel.objects.filter(
                Q(pk=self.hotel_id) | Q(public_key=self.hotel_id)
            ).first()

            if self.hotel:
                self.hotel_id = self.hotel.hotel_id
                self.client_id = self.hotel.client_id
                # self.params['hotel'] = self.hotel
                self.params['clientId'] = self.hotel.client_id
                self.hotel_extension = get_hotel_extension(self.hotel_id)
                # self.client_extension = get_client_extension(self.client_id)

            else:
                self.add_message('hotel not found', http_status_id=status_constants.HTTP_NOT_FOUND)

    def load_models_get(self, request):
        pass

    def load_models_post(self, request):
        pass

    def load_models_patch(self, request):
        pass

    def validate(self, request):
        if self.is_get():
            self.validate_get(request)
        if self.is_post():
            self.validate_post(request)
        if self.is_patch():
            self.validate_patch(request)

    def validate_get(self, request):
        pass

    def validate_post(self, request):
        pass

    def validate_patch(self, request):
        pass

    def get_response(self):
        response = self.build_response()

        if self.debug_flag == 'Y':
            response['messages'] = ['debug mode is on']

        if self.response_format == 'camel_case':
            response = format_response(
                response,
                shape=self.result_shape,
                join_with='_'
            )

        status_code = self.http_statuses[self.http_status_id]['status_code']
        return Response(response, status=status_code)

    def build_response(self):
        http_status = self.http_statuses[self.http_status_id]

        user_logged_in = self.user_id is not None
        username = self.user.username if self.user else ''
        # self.http_status = http_status['http_status']

        if not self.message:
            self.message = 'Request completed successfully' if self.success else 'Request failed'

        base_context = {
            # 'user_id': self.user_id,
            'username': username,
        }
        if self.context:
            base_context.update(self.context)

        if self.result_shape == 'flat':
            base_context = flat_record(base_context, join_with='_')

        self.data['lookups'] = self.lookups

        # data_transformed = transform_records(self.data, self.result_shape, join_with='.')
        response = {
            'success': http_status['success'],
            'code': http_status['code'],
            'message': self.message,
            # 'result': result,
            # 'redirect': self.redirect,
            'meta': {
                'version': constants.VERSION,
                # '3flag': self.third_party_flag,
                # 'database_key': os.getenv('DATABASE_KEY'),
                # 'database-id':  os.getenv('DATABASE_ID'),
                # 'request-id': self.request_id,
                'parameters': self.params,
            },
            'context': base_context,
            'data': self.data,
            'errors': []
        }

        if len(self.messages) > 0:
            response['messages'] = self.messages

        return response

    def add_message(self, message, http_status_id=None):
        if http_status_id:
            self.http_status_id = http_status_id
        self.messages.append(message)

        if not self.message:
            self.message = message
        # if not self.success:
        #     self.set_message('call failed', success=success, status_code=status_code)

    def set_message(self, message, http_status_id=None):
        if http_status_id:
            self.http_status_id = http_status_id
        self.messages.append(message)
        self.message = message

    def get(self, request, *args, **kwargs):
        try:
            self.load_request(request, *args, **kwargs)

            if self.success:
                self.load_models(request)
                if self.success:
                    self.load_lookups()
                    if self.success:
                        self.validate(request)
                        if self.success:
                            self.pre_get(request)
                            if self.success:
                                self._get(request)
                                if self.success:
                                    self.post_get(request)
        except Exception as e:
            message = f'get() error:  {str(e)}'
            self.add_message(message, http_status_id=status_constants.HTTP_INTERNAL_SERVER_ERROR)
        return self.get_response()

    def pre_get(self, request):
        pass

    def _get(self, request):
        self.set_message('_get() not defined', http_status_id=status_constants.HTTP_NOT_FOUND)

    def post_get(self, request):
        pass

    def post(self, request, *args, **kwargs):
        try:
            self.load_request(request, *args, **kwargs)

            if self.success:
                self.load_models(request)
                if self.success:
                    self.load_lookups()
                    if self.success:
                        # self.validate(request)
                        # if self.success:
                        self.pre_post(request)
                        if self.success:
                            self.validate(request)
                            if self.success:
                                self._post(request)
                                if self.success:
                                    self.post_post(request)
        except Exception as e:
            message = f'post() error:  {str(e)}'
            self.add_message(message, http_status_id=status_constants.HTTP_INTERNAL_SERVER_ERROR)

        return self.get_response()

    def pre_post(self, request):
        pass

    def _post(self, request, *args, **kwargs):
        self.set_message('post() not defined')

    def post_post(self, request):
        pass

    def patch(self, request, *args, **kwargs):
        try:
            self.load_request(request)
            if self.success:
                self.load_models(request)
                if self.success:
                    self.load_lookups()
                    if self.success:
                        self.pre_patch(request)
                        if self.success:
                            self.validate(request)
                            if self.success:
                                self._patch(request)
                                if self.success:
                                    self.post_patch(request)
        except Exception as e:
            message = f'patch() error:  {str(e)}'
            self.add_message(message, http_status_id=status_constants.HTTP_INTERNAL_SERVER_ERROR)

        return self.get_response()

    def pre_patch(self, request):
        pass

    def _patch(self, request, *args, **kwargs):
        self.set_message('patch() not defined', http_status_id=status_constants.HTTP_INTERNAL_SERVER_ERROR)

    def post_patch(self, request):
        pass

    def load_lookups(self):
        self.lookups = {}

    def add_lookup(self, lookup_name, param_name, label, options, selected_id: str | None = None, enabled=True):
        enabled = enabled and len(options) > 1
        self.lookups[lookup_name] = {
            'paramName': param_name,
            'label': label,
            'selectedId': selected_id,
            'enabled': enabled,
            'options': list(options),
        }

    def get_type_lookup(self, grouping=None):
        types = Type.objects.filter(
            grouping=grouping,
        ).values(
            'description',
            id=F('type_id'),
        )
        return types


    @property
    def success(self):
        return self.http_statuses[self.http_status_id]['success']


class AuthorizedAPIView(CoreAPIView):
    http_method_names = ['get', 'post', 'patch', 'options', 'head']
    process_id = None
    permission_classes = [IsAuthenticated, ]
    user_roles = None
    role_processes = None

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)

        # Ensure we have an access user
        if self.success and self.access_user_id is None and getattr(request, 'user',
                                                                    None) and request.user.is_authenticated:
            self.access_user_id = request.user.user_id

        # process_id is required on subclasses
        if self.success and not self.process_id:
            message = f'{self.__class__.__name__} requires process_id but none was defined.'
            self.set_message(message, http_status_id=status_constants.HTTP_ACCESS_DENIED)

        if self.success:
            process = Process.objects.filter(process_id=self.process_id).only('process_id', 'type_id').first()

            if not process:
                message = f'Invalid process_id ({self.process_id}) for {self.__class__.__name__}.'
                self.set_message(message, http_status_id=status_constants.HTTP_ACCESS_DENIED)

            if self.success and not process_supports_method(process, self.request_method):
                message = f'Method {request.method} not allowed for process ({self.process_id}).'
                self.set_message(message, http_status_id=status_constants.HTTP_METHOD_NOT_ALLOWED)  # 405

            if self.success:
                # if process.type_id != type_constants.PROCESS_ENDPOINT_USER_REQUIRED:
                if process.user_required_flag != 'Y':
                    pass
                elif not self.user_has_access(request.user, self.process_id):
                    username = request.user.username
                    method = self.request_method
                    message = f'User {username} is not authorized for process {process.description}. {method} ({self.process_id}).'
                    self.set_message(message, http_status_id=status_constants.HTTP_ACCESS_DENIED)
        return

    def _load_user_access(self):
        user_id = self.access_user_id

        if not user_id:
            self.user_roles = UserRole.objects.none()
            self.role_processes = RoleProcess.objects.none()
        else:
            if not self.user_roles:
                self.user_roles = UserRole.objects.filter(
                    user_id=user_id,
                    status_id=status_constants.ACTIVE,
                    effective_status_id=status_constants.EFFECTIVE_STATUS_CURRENT,
                )

                if not self.user_roles.filter(role_id=role_constants.ALL_USERS).exists():
                    user_role, created = UserRole.objects.update_or_create(
                        user_id=user_id,
                        role_id=role_constants.ALL_USERS,
                        defaults={
                            'end_date': end_of_time(),
                            'status_id': status_constants.ACTIVE,
                            'effective_status_id': status_constants.EFFECTIVE_STATUS_CURRENT,
                        }
                    )

                    self.user_roles = UserRole.objects.filter(
                        user_id=user_id,
                        status_id=status_constants.ACTIVE,
                        effective_status_id=status_constants.EFFECTIVE_STATUS_CURRENT,
                    )

            if not self.role_processes:
                self.role_processes = RoleProcess.objects.filter(
                    role_id__in=self.user_roles.values_list('role_id', flat=True),
                    process__status_id=status_constants.ACTIVE,
                )

        return

    # def _load_user_access(self):
    #     user_id = self.access_user_id
    #     user_roles = UserRole.objects.none()
    #     role_processes = RoleProcess.objects.none()
    #
    #     if not user_id:
    #         pass
    #     else:
    #         if not self.user_roles:
    #             user_roles = UserRole.objects.filter(
    #                 user_id=user_id,
    #                 status_id=status_constants.ACTIVE,
    #                 effective_status_id=status_constants.EFFECTIVE_STATUS_CURRENT
    #                 # ).values(
    #                 #     'role_id',
    #                 #     'role__description'
    #             )
    #         if not self.role_processes:
    #             roles = user_roles.values('role_id')
    #             role_processes = RoleProcess.objects.filter(
    #                 role__in=user_roles.values('role_id'),
    #                 process__status_id=status_constants.ACTIVE,
    #             )
    #
    #         self.user_roles = user_roles
    #         self.role_processes = role_processes
    #         return

    # def _required_flag_for_method(self, request_method: str) -> str | None:
    #     method = (request_method or '').upper()
    #     if method in ('GET', 'HEAD', 'OPTIONS'):
    #         return 'can_read'
    #     if method == 'POST':
    #         return 'can_create'
    #     if method in ('PUT', 'PATCH'):
    #         return 'can_update'
    #     if method == 'DELETE':
    #         return 'can_delete'
    #     return None

    def user_has_access(self, user, process_id: str) -> bool:
        if not user or not user.is_authenticated:
            return False

        self._load_user_access()

        # System admin bypass
        if self.user_roles.filter(role_id=role_constants.SYSTEM_ADMINISTRATOR).exists():
            return True

        flag = required_flag_for_method(self.request_method)
        if flag is None:
            return False

        # Process-level row must exist AND flag must be true
        return self.role_processes.filter(process_id=process_id, **{flag: True}).exists()

    # def user_has_access(self, user, process_id: str) -> bool:
    #     has_access = False
    #     self._load_user_access()
    #     v = list(self.role_processes.values())
    #     if user and user.is_authenticated:
    #         if self.user_roles.filter(role_id=role_constants.SYSTEM_ADMINISTRATOR).exists():
    #             has_access = True
    #         elif self.role_processes.filter(process_id=process_id).exists():
    #             has_access = True
    #
    #     return has_access

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def load_request(self, request, *args, **kwargs):
        super().load_request(request, *args, **kwargs)

        self.user_id = request.user.user_id

    def load_models(self, request):
        super().load_models(request)
        # self.user = User.objects.get(pk=self.user_id)
        self.access_user = User.objects.get(pk=self.access_user_id)


class PublicAPIView(CoreAPIView):
    permission_classes = [AllowAny]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)


class TestAPI(PublicAPIView):
    def __init__(self):
        super().__init__()
        self.param1 = False

    def load_request(self, request, *args, **kwargs):
        super().load_request(request, *args, **kwargs)
        self.param1 = self.get_param('param1', None, True)

    def _get(self, request):
        self.add_message('_get() successful')
        self.data['status'] = 'some status'
        # try:
        #     status_obj = Status.objects.get(pk='00s1')
        #     self.data['status'] = status_obj.description
        # except Exception as e:
        #     self.add_message(f'error {str(e)}', success=False)

    # def post(self, request):
    #     if not request.data.get("name"):
    #         return self.error_response(message="Name is required", errors=["Missing 'name' field"])
    #     return self.success_response(data={"name": request.data["name"]}, message="Data received")


class GuestRoomAPI(AuthorizedAPIView):
    def __init__(self):
        super().__init__()
        self.hotel_id = ''
        self.room_id = False

    def load_request(self, request, *args, **kwargs):
        super().load_request(request, *args, **kwargs)
        self.hotel_id = self.get_param('hotel_id', '', True)
        self.room_id = self.get_param('room_id', '', True)

    def _get(self, request):
        # status = Status.objects.get(pk='001')
        self.message = 'under construction'

        # manifests = Manifest.objects.filter(
        # )
        # record1 = manifests[0]
        # self.data['Status'] = '001'
        # self.data['HotelId'] = record1.hotel.hotel_id
        # self.data['HotelName'] = record1.hotel.description
        # self.data['ReservationId'] = record1.res_identifier
        # self.data['ReservationStatus'] = record1.res_status_identifier
        # self.data['ChannelId'] = record1.channel_identifier
        # self.data['BookingPlatform'] = record1.booking_platform
        # self.data['CreatedDate'] = '2025-02-15'
        # self.data['CreatedTime'] = '09:12:34'
        # self.data['CheckInDate'] = record1.check_in_date
        # self.data['CheckOutDate'] = record1.check_out_date
        # self.data['CheckOutDate'] = record1.check_out_date
        # self.data['Pax'] = manifests.count()
        # self.data['PMSIRooms']: []

        # rooms = self.data['PMSIRooms'] = {
        #     'RoomNumber': record1.room_number,
        #     'RoomType': record1.room_type,
        #     'PMSIGuests': []
        # }
        # guests = rooms['PMSIGuests']
        #
        # for manifest in manifests:
        #     guests.append(
        #         {
        #             "GuestName": f"{manifest.first_name} {manifest.last_name}",
        #             "GuestId": manifest.guest_identifier,
        #             "FirstName": manifest.first_name,
        #             "LastName": manifest.last_name,
        #             "Email": manifest.email,
        #             "Gender": manifest.gender,
        #             "Birthday": manifest.birth_date,
        #             "Mobile": manifest.mobile_phone_number,
        #             "Nationality": manifest.nationality,
        #             "DocumentNumber": manifest.document_number,
        #             "DocumentType": manifest.document_type,
        #
        #         }
        #     )
        #
        # print(guests)


class IsThirdPartyUser(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.groups.filter(name='ThirdParty').exists()


class ThirdPartyAuthorizedAPIView(AuthorizedAPIView):
    permission_classes = AuthorizedAPIView.permission_classes + [IsThirdPartyUser]


# JSON response
# {
#    "Status":1,
#    "HotelId":"HOTEL1",
#    "HotelName":"Hotel Inn",
#    "ReservationId":"0005897961",
#    "ReservationStatus":6,
#    "ChannelId":"OTA",
#    "BookingPlatform":"Booking.com",
#    "CreatedDate":"2022-11-23",
#    "CreatedTime":"11:33:44",
#    "CheckInDate":"2022-12-05",
#    "CheckOutDate":"0000-00-00",
#    "Pax":1,
#    "PMSIRooms":[
#       {
#          "RoomNumber":"301",
#          "RoomType":"STD",
#          "PMSIGuests":[
#             {
#                "GuestName":"John Doe",
#                "GuestId":"0021141211",
#                "FirstName":"John",
#                "LastName":"Doe",
#                "Email":"John@Doe.com",
#                "Gender":1,
#                "Birthday":"2000-11-20",
#                "Mobile":"1234567890",
#                "Nationality":"Bahamas",
#                "DocumentNumber":"P0001241512",
#                "DocumentType":1
#             }
#          ]
#       }
#    ]
# }


def health_check(request):
    return JsonResponse({'status': 'ok'})


# def is_http_success(code_key: str) -> bool:
#     entry = API_CODES.get(code_key)
#     if not entry:
#         # Unknown code? treat as unsuccessful.
#         return False
#     _, declared_success, http_status = entry
#     # 2xx responses are always successful, even if declared_success was mis-set
#     return 200 <= http_status < 300


class RecordAPIView(CoreAPIView):
    PARAM_NAMES = CoreAPIView.PARAM_NAMES + ('recordId',)
    PARAM_OVERRIDES = {
        **getattr(CoreAPIView, 'PARAM_OVERRIDES', {}),
        'recordId': dict(
            required_get=True,
            required_post=True,
        )
    }

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.record_id = None

    def load_request(self, request, *args, **kwargs):
        super().load_request(request)


class AuthorizedRecordOLDAPIView(AuthorizedAPIView, RecordAPIView):
    PARAM_NAMES = AuthorizedAPIView.PARAM_NAMES + ('recordId', 'action')

    def _get(self, request):
        filters = self.get_query_filter()


    def get_query_filter(self):
        filters = {}
        filters['pk'] = self.record_id

        return filters  # This will be used in queryset.filter()

    def get_value_list(self):
        values_list = []

        return values_list


