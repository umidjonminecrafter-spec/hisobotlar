from django.urls import path
from .views import (
    GuruhViewSet, TalabaViewSet, DarsViewSet,
    DavomatViewSet, TarkEtganTalabaViewSet, LeftStudentsView
)
from .views import  CallLogsView, SMSLogsView, WorklySettingsView

urlpatterns = [
    # Guruhlar endpoints
    path('guruhlar/', GuruhViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='guruh-list'),

    path('guruhlar/<int:pk>/', GuruhViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='guruh-detail'),

    # Talabalar endpoints
    path('talabalar/', TalabaViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='talaba-list'),

    path('talabalar/<int:pk>/', TalabaViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='talaba-detail'),

    # Darslar endpoints
    path('darslar/', DarsViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='dars-list'),

    path('darslar/<int:pk>/', DarsViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='dars-detail'),

    # Davomat endpoints
    path('davomat/', DavomatViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='davomat-list'),

    path('davomat/<int:pk>/', DavomatViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='davomat-detail'),

    path('davomat/statistika/', DavomatViewSet.as_view({
        'get': 'statistika'
    }), name='davomat-statistika'),

    path('davomat/talaba-hisoboti/', DavomatViewSet.as_view({
        'get': 'talaba_hisoboti'
    }), name='davomat-talaba-hisoboti'),

    path('davomat/ommaviy-belgilash/', DavomatViewSet.as_view({
        'post': 'ommaviy_belgilash'
    }), name='davomat-ommaviy-belgilash'),

    # Tark etgan talabalar endpoints
    path('tark-etganlar/', TarkEtganTalabaViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='tark-list'),

    path('tark-etganlar/<int:pk>/', TarkEtganTalabaViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='tark-detail'),

    path('tark-etganlar/statistika/', TarkEtganTalabaViewSet.as_view({
        'get': 'statistika'
    }), name='tark-statistika'),

    path('left-students/', LeftStudentsView.as_view()),
    path('call-logs/', CallLogsView.as_view()),
    path('sms-logs/', SMSLogsView.as_view()),
    path('workly/', WorklySettingsView.as_view()),
]




