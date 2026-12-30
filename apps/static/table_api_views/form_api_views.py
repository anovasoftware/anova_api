import json
from typing import Optional, Type as TypingType, cast
from django.db.models import Model
from typing import cast

from apps.res.api_views.res_api_views import ResCoreAPIView
from core.api_views.table_api_views import PublicTableAPIView
from core.utilities.api_utilities import model_to_field_dict
from core.utilities.date_utilities import get_date_from_flag

from apps.static.models import Form, FormField, FormExtra
from apps.base.models import Parameter

from django.utils import timezone
from django.db import models
from django.apps import apps

from core.api_views.core_api import AuthorizedAPIView, CoreAPIView, PublicAPIView
from core.utilities.data_transformation_utilities import transform_records, snake_to_camel
from core.utilities.database_utilties import get_active_dict

from constants import status_constants, type_constants
from django.db.models import Q
from django.db.models import F, Value as V, BooleanField, CharField
from datetime import date

FORM_VALUES = [
    'form_id',
    'type_id',
    'description',
    'header',
    'save_button_label',
    'save_button_action',
]
FORM_FIELD_VALUES = [
    'form_field_id',
    'type_id',
    'control_type',
    'type__type_id',
    'type__description',
    'type__group1',
    'name',
    'mapping_name',
    'label',
    'default_value',
    'required_flag',
    'disabled_create',
    'disabled_update',
    'data_source_allow_create_flag',
    'data_source_form_id',
    'rows',
    'min_length',
    'max_length',
    'custom_flag',
]


class FormAPIView(CoreAPIView):
    process_id = None
    form_id = None

    PARAM_NAMES = PublicTableAPIView.PARAM_NAMES + (
        'recordId',
        'action'
    )
    PARAM_OVERRIDES = {
        'recordId': dict(
            required_get=True,
            required_post=True,
        ),
        'action': dict(
            required_get=True,
            required_post=False,
        ),

    }

    def __init__(self):
        super().__init__()

        # self.base_model: Optional[Model] = None
        self.base_model: type[models.Model]
        self.record_id = None
        self.key_field = 'pk'
        self.record = {}
        self.action = ''
        self.type_id = 'ALL'
        self.external_id_required = False
        self.form = None
        self.form_fields = None
        self.form_dict = {}
        self.form_fields_dict = []
        self.form_extras = []

    def load_request(self, request, *args, **kwargs):
        if not self.form_id:
            self.add_message(f'form_id is not defined.', http_status_id=status_constants.HTTP_OK)
        else:
            super().load_request(request, *args, **kwargs)
            self.action = 'create' if self.record_id == 'new' else self.action

    def load_models(self, request):
        super().load_models(request)
        print('loading models')
        if self.success:
            try:
                self.form = Form.objects.get(pk=self.form_id)
                self.form_fields = FormField.objects.filter(
                    form_id=self.form_id,
                    status_id=status_constants.ACTIVE
                ).order_by(
                    'order_by'
                )
                # self.load_form_fields()
                self.load_form_extras()
                app_name = self.form.data_source_application
                model_name = self.form.data_source_model_name
                self.base_model = apps.get_model(app_name, model_name)
                if self.is_get():
                    self.load_record()
            except Exception as e:
                message = f'error loading form: {str(e)}.'
                self.add_message(message, http_status_id=status_constants.HTTP_INTERNAL_SERVER_ERROR)

    # def load_form_fields(self):
    #     form_fields = FormField.objects.filter(
    #         form_id=self.form_id,
    #         status_id=status_constants.ACTIVE
    #     ).values(
    #         *FORM_FIELD_VALUES
    #     ).order_by(
    #         'order_by'
    #     )

        # action_key = f'disabled_{self.action}'
        # self.form_fields_dict = []
        #
        # for field in form_fields:
        #     disabled_flag = getattr(field, action_key)
        #     field['readonly'] = disabled_flag
        #     self.form_fields_dict.append(field)

        # self.form_fields = list(form_fields)

    def load_form_extras(self):
        form_extras = FormExtra.objects.filter(
            form_id=self.form_id,
            status_id=status_constants.ACTIVE
        ).values(
            'form_extra_id',
            'type__type_id',
            'type__description',
            'description',
            'label',
            'target_form_id',
        ).order_by(
            'order_by'
        )
        self.form_extras = list(form_extras)

    def load_record(self):
        value_fields = self.get_record_values_list()

        if self.action == 'create':
            self.record = self.new_record()
        else:
            # records = self.base_model.objects.filter(pk=self.record_id)

            records = self.base_model.objects.filter(
                **{self.key_field: self.record_id}
            )


            if records.count() == 0:
                self.add_message(f'Record not found. Id {self.record_id}', False)
            elif records.count() > 1:
                self.add_message(f'Multiple records found. Id {self.record_id}', False)
            else:
                self.record = records.values(*value_fields)[0]

    def new_record(self):
        record = {}
        for form_field in self.form_fields:
            value = None
            name = form_field.name
            dv = form_field.default_value

            if form_field.type.group1 == 'char':
                value = dv
            if form_field.type.group1 == 'date':
                value = get_date_from_flag(dv)
            if form_field.type.group1 == 'integer':
                value = int(dv)

            # if fc.type.group1 == 'decimal':
            #     if dv == '':
            #         value = Decimal(0)
            #     else:
            #         value = Decimal(eval(dv))

            if value == '<<CLIENTID>>':
                value = self.client_id

            record[name] = value

        record['pk'] = 'new'

        return record

    def get_record_values_list(self):
        value_fields = []
        for form_field in self.form_fields:
            if form_field.custom_flag == 'Y' or form_field.type_id in [type_constants.CONTROL_CHIPS]:
                pass
            else:
                value_fields.append(form_field.name)

        if 'pk' not in value_fields:
            value_fields.append('pk')
        if 'static_flag' not in value_fields:
            value_fields.append('static_flag')

        return value_fields

    def _get(self, request):
        form_dict = model_to_field_dict(self.form, FORM_VALUES)
        # form_dict['readonly'] = self.record.get('static_flag') == 'Y'
        # form_readonly = form_dict.get('readonly')
        #
        # for field in self.form_fields:
        #     field['readonly'] = field.get('readonly') or form_readonly
        enriched_fields = []
        for field in self.form_fields:
            field_dict = self.enrich_form_field(field)
            enriched_fields.append(field_dict)

        # enriched_fields = [self.enrich_form_field(f) for f in self.form_fields]

        form_dict['form_fields'] = transform_records(enriched_fields, self.result_shape)
        form_dict['form_extras'] = transform_records(self.form_extras, self.result_shape)

        self.form_dict = form_dict

    def enrich_form_field(self, field):
        field_dict = model_to_field_dict(field, FORM_FIELD_VALUES)

        value = self.get_field_value(field)
        data_options = self.get_data_options(field)
        data_options_selected = self.get_data_options_selected(field)
        collection = self.get_collection(field)
        data1pFlag = 'Y' if field.control_type in ['email1p', 'password1p'] else 'N'

        enriched_field = {
            **field_dict,
            'value': value,
            'readonly': self.is_readonly(field, value),
            'data_options': data_options,
            'data_options_selected': data_options_selected,
            'collection': collection,
            'data1pFlag': data1pFlag,
            # 'editable': field['control_type'] == 'TEXTBOX',
            # 'required': field['type_id'] in [602, 603],
        }

        return enriched_field

    def get_field_value(self, field):
        value = ''
        name = field.name
        record = self.record
        if False:
            pass
        elif name == 'username' and self.user:
            value = self.user.username
        elif name == 'hotel_id' and self.hotel_id:
            value = self.hotel_id
        elif record and name in record:
            value = record[name]
        else:
            value = field.default_value or ''
        return value

    def is_readonly(self, field, value):
        if self.action == 'view':
            readonly = True
        else:
            action_key = f'disabled_{self.action}'
            disabled_flag = getattr(field, action_key)

            if self.record.get('static_flag') == 'Y':
                readonly = True
            elif disabled_flag:
                readonly = True
            else:
                readonly = False

        return readonly

    def get_data_options(self, field):
        app_name = field.data_source_application
        model_name = field.data_source_model_name
        data_options = []
        if app_name and model_name:
            model = cast(TypingType[models.Model], apps.get_model(app_name, model_name))
            display_value = field.display_value
            order_by = field.data_source_order or display_value
            fields = field.data_source_fields.replace(' ', '').split(',')

            data_source_key_field = field.data_source_key_field if field.data_source_key_field else model._meta.pk.name
            data_source_filter = get_data_source_filter(field, form_instance=self)
            data_options = model.objects.filter(data_source_filter).values(
                # *fields,
                id=F(data_source_key_field),
                display_value=F(field.display_value)
            ).order_by(
                order_by
            )
            data_options = list(data_options)

        return data_options

    def get_data_options_selected(self, field):
        data_options_selected = []
        return data_options_selected

    def get_collection(self, field):
        collection = []
        return collection


    def pre_post(self, request):
        self.record = self.request_data[0]

    def _post(self, request, *args, **kwargs):
        # model = self.base_model
        # self.save_record(model)
        self.save_record(cast(type[models.Model], self.base_model))

    def pre_patch(self, request, *args, **kwargs):
        self.record = self.request_data[0]

    def _patch(self, request, *args, **kwargs):
        self.patch_record(cast(type[models.Model], self.base_model))

    def split_record(self, record):
        record_dict = {}

        for key, value in record.items():
            if '.' not in key:
                continue

            prefix, field = key.split('.', 1)

            if prefix not in record_dict:
                record_dict[prefix] = {}

            record_dict[prefix][field] = value

        return record_dict

    def save_record(self, model: type[models.Model], record=None, set_pk=True):
        record = record or self.record
        record_id = record['recordId']
        # record_id = self.record_id
        record = get_active_dict(model, record)

        if 'last_updated' not in record:
            record['last_updated'] = timezone.now()

        if 'client_ip' not in record:
            record['client_ip'] = self.client_ip

        record['updated_by_user_id'] = self.access_user_id

        record = get_active_dict(model, record)
        try:
            pk_name = model._meta.pk.name
            record_id = None if record_id == 'new' else record_id

            record, created = model.objects.update_or_create(**{pk_name: record_id}, defaults=record)

            if set_pk:
                self.record_id = record.pk
                self.data['record_id'] = self.record_id
        except Exception as e:
            self.add_message(f'error saving record: {str(e)}.', http_status_id='BAD_REQUEST')

    def patch_record(self, model: type[models.Model], record=None):
        record = record or self.record
        record_id = record["recordId"]
        key_field = self.key_field

        try:
            instance = model.objects.get(**{key_field: record_id})
            instance.updated_by_user_id = self.access_user_id

            patchable_fields = list(self.form_fields.filter(disabled_update=False).values_list("name", flat=True))

            for field in patchable_fields:
                if field in record:
                    setattr(instance, field, record[field])

            instance.save()

            self.record_id = instance.pk
            self.data["record_id"] = self.record_id
        except model.DoesNotExist:
            message = f'record not found: {record_id}.'
            self.add_message(message, http_status_id=status_constants.HTTP_NOT_FOUND)
        except Exception as e:
            message = f'error patching record: {str(e)}.'
            self.add_message(message, http_status_id=status_constants.HTTP_BAD_REQUEST)

    def build_response(self):
        response = super().build_response()

        if self.form:
            # form_field = self.form['form_fields']
            # self.form['form_fields'] = snake_to_camel(form_field)
            response['data']['form'] = self.form_dict

        return response

class PublicFormAPIView(PublicAPIView, FormAPIView):
    pass

class AuthorizedFormAPIView(AuthorizedAPIView, FormAPIView):
    pass

class AuthorizedResFormAPIView(AuthorizedFormAPIView, ResCoreAPIView):
    pass


class FormParameterAPIView(PublicFormAPIView):
    PARAM_NAMES = PublicFormAPIView.PARAM_NAMES
    base_model = Parameter

    def __init__(self):
        super().__init__()

        self.parameters = {}

    # def load_request(self, request):
    #     super().load_request(request)
    #
    # def load_models(self, request):
    #     super().load_models(request)

    def pre_post(self, request):
        self.build_record(request)

    def build_record(self, request):
        record = request.data

        for field in self.form_fields:
            name = field.name
            mapping_name = field.mapping_name
            value = record[name]
            self.parameters[mapping_name] = record[name]
            if field.control_type == 'password':
                record[name] = '#' * len(value)

        self.record = record


def get_data_source_filter(field: FormField, form_instance=None):
    raw = field.data_source_filter or '{}'
    data = json.loads(raw)
    data = resolve_form_instance(data, form_instance)

    resolved = {}
    negations = []

    for key, value in data.items():
        # if isinstance(value, str) and value.startswith('form_instance.'):
        #     _, suffix = value.split('.', 1)
        #     value = get_nested_attr(form_instance, suffix)

        # handle "__ne" keys
        if key.endswith("__ne"):
            field = key[:-4]
            negations.append(~Q(**{field: value}))
        else:
            resolved[key] = value

    q_object = parse_filter_string(json.dumps(resolved)) if resolved else Q()

    # add all the negations
    for nq in negations:
        q_object &= nq

    return q_object

def resolve_form_instance(value, form_instance):
    if isinstance(value, str) and value.startswith("form_instance."):
        _, suffix = value.split(".", 1)
        value = get_nested_attr(form_instance, suffix)

    elif isinstance(value, list):
        value = [resolve_form_instance(v, form_instance) for v in value]

    elif isinstance(value, tuple):
        value = tuple(resolve_form_instance(v, form_instance) for v in value)

    elif isinstance(value, dict):
        value = {
            k: resolve_form_instance(v, form_instance)
            for k, v in value.items()
        }

    return value
def get_nested_attr(obj, attr_path):
    attrs = attr_path.split('.')

    for attr in attrs:
        if isinstance(obj, dict):
            obj = obj[attr]
        else:
            obj = getattr(obj, attr, None)
        if obj is None:
            break

    if isinstance(obj, date):
        obj = obj.strftime("%Y-%m-%d")
    return obj


def parse_filter_string(filter_str):
    if not filter_str:
        filter_str = '{}'
    filter_json = json.loads(filter_str)

    q_objects = Q()

    # Process each key-value pair and update the Q object
    for key, value in filter_json.items():
        if key.startswith('OR:'):
            key = key[len('OR:'):].strip()
            q_objects |= Q(**{key: value})
        else:
            q_objects &= Q(**{key: value})

    return q_objects
