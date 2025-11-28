from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'transactions', views.TransactionViewSet, basename='transaction')

urlpatterns = [
    path('auth/register', views.register_user),
    path('auth/login', views.login_user),
    
    # Transaction custom endpoints
    path('transactions/stats', views.get_transaction_stats),
    path('transactions/categories', views.get_categories),
    
    # Include router URLs (this handles /transactions/ CRUD)
    # Note: Router URLs should be last if they conflict, but here stats/categories are specific enough.
    # However, router registers /transactions/ which might swallow /transactions/stats if not careful.
    # DRF routers usually handle this, but explicit paths before include(router.urls) is safer.
    
    path('', include(router.urls)),

    path('budget', views.set_budget), # POST to set
    path('budget/summary', views.get_budget_summary),
]
