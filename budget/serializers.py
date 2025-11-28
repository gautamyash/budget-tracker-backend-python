from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Transaction, Budget

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password')

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['email'], # Using email as username to match Node behavior if needed, or just map email to username
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('name', '') # Assuming name is passed
        )
        return user

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'
        read_only_fields = ('user',)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['_id'] = instance.id
        return data

class BudgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Budget
        fields = '__all__'
        read_only_fields = ('user',)
