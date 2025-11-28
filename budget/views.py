from rest_framework import viewsets, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.db.models import Sum
from .models import Transaction, Budget
from .serializers import UserSerializer, TransactionSerializer, BudgetSerializer
from django.utils import timezone
import datetime

# Auth Views
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register_user(request):
    # Node expects: name, email, password
    # We map email to username for Django auth
    data = request.data.copy()
    if 'email' in data:
        data['username'] = data['email']
    
    serializer = UserSerializer(data=data)
    if serializer.is_valid():
        user = serializer.save()
        if 'name' in data:
            user.first_name = data['name']
            user.save()
        
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': {
                'id': user.id,
                'name': user.first_name,
                'email': user.email
            }
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_user(request):
    email = request.data.get('email')
    password = request.data.get('password')
    
    # Authenticate expects username, so we pass email as username
    user = authenticate(username=email, password=password)
    
    if user:
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': {
                'id': user.id,
                'name': user.first_name,
                'email': user.email
            }
        })
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)

from django.core.paginator import Paginator, EmptyPage

# Transaction Views
class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Transaction.objects.filter(user=self.request.user).order_by('-date')
        
        # Filtering
        type_param = self.request.query_params.get('type')
        if type_param:
            queryset = queryset.filter(type=type_param)
            
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
            
        start_date = self.request.query_params.get('startDate')
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
            
        end_date = self.request.query_params.get('endDate')
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
            
        min_amount = self.request.query_params.get('minAmount')
        if min_amount:
            queryset = queryset.filter(amount__gte=min_amount)
            
        max_amount = self.request.query_params.get('maxAmount')
        if max_amount:
            queryset = queryset.filter(amount__lte=max_amount)
            
        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        
        page = request.query_params.get('page')
        limit = request.query_params.get('limit')
        
        if page and limit:
            page = int(page)
            limit = int(limit)
            paginator = Paginator(queryset, limit)
            try:
                page_obj = paginator.page(page)
            except EmptyPage:
                 return Response({
                    'data': [],
                    'pagination': {
                        'total': paginator.count,
                        'totalPages': paginator.num_pages
                    }
                })
            
            serializer = self.get_serializer(page_obj, many=True)
            return Response({
                'data': serializer.data,
                'pagination': {
                    'total': paginator.count,
                    'totalPages': paginator.num_pages
                }
            })
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_transaction_stats(request):
    user = request.user
    # Simple stats: total income, total expense
    income = Transaction.objects.filter(user=user, type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    expense = Transaction.objects.filter(user=user, type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    
    return Response({
        'totalIncome': income,
        'totalExpense': expense,
        'balance': income - expense
    })

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_categories(request):
    user = request.user
    categories = Transaction.objects.filter(user=user).values_list('category', flat=True).distinct()
    return Response(list(categories))

# Budget Views
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def set_budget(request):
    user = request.user
    month = request.data.get('month')
    year = request.data.get('year')
    amount = request.data.get('amount')

    if not all([month, year, amount]):
        return Response({'error': 'Missing fields'}, status=status.HTTP_400_BAD_REQUEST)

    budget, created = Budget.objects.update_or_create(
        user=user, month=month, year=year,
        defaults={'amount': amount}
    )
    
    return Response(BudgetSerializer(budget).data)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_budget_summary(request):
    user = request.user
    # Default to current month/year if not provided? Or maybe the frontend sends query params?
    # Node implementation likely checks query params or body. Let's check query params.
    # If not provided, use current date.
    now = timezone.now()
    month = int(request.query_params.get('month', now.month))
    year = int(request.query_params.get('year', now.year))

    try:
        budget = Budget.objects.get(user=user, month=month, year=year)
        budget_amount = budget.amount
    except Budget.DoesNotExist:
        budget_amount = 0

    # Calculate actual expenses for this month/year
    expenses = Transaction.objects.filter(
        user=user, 
        type='expense',
        date__month=month,
        date__year=year
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    income = Transaction.objects.filter(
        user=user, 
        type='income',
        date__month=month,
        date__year=year
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    return Response({
        'budget': budget_amount,
        'totalIncome': income,
        'totalExpenses': expenses,
        'balance': income - expenses
    })
