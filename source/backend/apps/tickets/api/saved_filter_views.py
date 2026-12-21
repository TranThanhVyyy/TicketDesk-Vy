from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated

from ..filtering import normalise_params
from ..models import SavedFilter
from ..saved_filters import store_filter


class SavedFilterSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedFilter
        fields = ("id", "name", "params", "is_default")
        read_only_fields = ("id",)
        validators: list = []  # owner comes from the request; checked by store_filter

    def validate_params(self, value):
        try:
            return normalise_params(value)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages) from error

    def validate(self, attrs):
        if set(self.initial_data) - {"name", "params", "is_default"}:
            raise serializers.ValidationError("Unsupported or protected field.")
        return attrs

    def create(self, validated_data):
        validated_data.setdefault("params", {})
        try:
            return store_filter(self.context["request"].user, **validated_data)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages) from error

    def update(self, instance, validated_data):
        values = {
            key: validated_data.get(key, getattr(instance, key))
            for key in ("name", "params", "is_default")
        }
        try:
            return store_filter(self.context["request"].user, pk=instance.pk, **values)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages) from error


class SavedFilterViewSet(viewsets.ModelViewSet):
    serializer_class = SavedFilterSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return SavedFilter.objects.none()
        return SavedFilter.objects.filter(owner=self.request.user)
