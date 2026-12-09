"""The form of the "Google Tag Manager" tab in the shop management."""

from django import forms

from lfs_gtm.models import GtmSettings


class GtmSettingsForm(forms.ModelForm):
    """Edits the shop's container ID; the model's validator rejects anything but ``GTM-`` plus capitals and digits."""

    class Meta:
        model = GtmSettings
        fields = ("container_id",)
