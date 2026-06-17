from django import forms

from .models import DeviceStation, Employee


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = [
            "employee_no",
            "first_name",
            "last_name",
            "department",
            "position",
            "contact_number",
            "email",
            "employment_status",
        ]


class FaceRegistrationForm(forms.Form):
    employee = forms.ModelChoiceField(queryset=Employee.objects.filter(employment_status="active"))
    sample_image = forms.ImageField(required=False)
    demo_seed = forms.CharField(
        required=False,
        help_text="Prototype fallback: enter employee number or name when webcam image is unavailable.",
    )


class AttendanceScanForm(forms.Form):
    ACTIONS = [("time_in", "Time-In"), ("time_out", "Time-Out")]

    action = forms.ChoiceField(choices=ACTIONS)
    station = forms.ModelChoiceField(queryset=DeviceStation.objects.filter(is_authorized=True))
    sample_image = forms.ImageField(required=False)
    demo_seed = forms.CharField(
        required=False,
        help_text="Prototype fallback: enter the registered demo seed to simulate face match.",
    )


class FailedReviewForm(forms.Form):
    remarks = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False)


class ManualOverrideForm(forms.Form):
    TIME_TYPES = [("time_in", "Time-In"), ("time_out", "Time-Out")]

    employee = forms.ModelChoiceField(queryset=Employee.objects.filter(employment_status="active"))
    station = forms.ModelChoiceField(queryset=DeviceStation.objects.filter(is_authorized=True))
    attendance_date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    attendance_time = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time"}))
    time_type = forms.ChoiceField(choices=TIME_TYPES)
    reason = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}))
    remarks = forms.CharField(widget=forms.Textarea(attrs={"rows": 2}), required=False)


class DTRReportForm(forms.Form):
    employee = forms.ModelChoiceField(queryset=Employee.objects.filter(employment_status="active"))
    date_from = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    date_to = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))


class DeviceStationForm(forms.ModelForm):
    class Meta:
        model = DeviceStation
        fields = [
            "station_name",
            "device_identifier",
            "station_token_hash",
            "location",
            "is_authorized",
        ]
