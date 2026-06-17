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
    sample_image_1 = forms.ImageField(label="Sample face image 1", widget=forms.FileInput(attrs={"accept": "image/*"}))
    sample_image_2 = forms.ImageField(label="Sample face image 2", widget=forms.FileInput(attrs={"accept": "image/*"}))
    sample_image_3 = forms.ImageField(label="Sample face image 3", widget=forms.FileInput(attrs={"accept": "image/*"}))
    sample_image_4 = forms.ImageField(label="Sample face image 4", widget=forms.FileInput(attrs={"accept": "image/*"}))
    sample_image_5 = forms.ImageField(label="Sample face image 5", widget=forms.FileInput(attrs={"accept": "image/*"}))
    demo_seed = forms.CharField(
        required=False,
        help_text="Optional prototype fallback seed. Real enrollment still requires five clear face images.",
    )

    def clean(self):
        cleaned_data = super().clean()
        missing = [
            str(index)
            for index in range(1, 6)
            if not cleaned_data.get(f"sample_image_{index}")
        ]
        if missing:
            raise forms.ValidationError(
                "Submit 5 images to enroll face registration of the employee."
            )
        return cleaned_data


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
