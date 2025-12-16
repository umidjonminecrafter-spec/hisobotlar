from django.urls import path
from .views import (
    BoardViewSet, ColumnViewSet, CardViewSet, TagViewSet, KursViewSet,
    CommentViewSet, SMSViewSet, CallViewSet, ActivityViewSet
)

urlpatterns = [
    # Board endpoints
    path('boardlar/', BoardViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='board-list'),

    path('boardlar/<int:pk>/', BoardViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='board-detail'),

    # Column endpoints
    path('ustunlar/', ColumnViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='ustun-list'),

    path('ustunlar/<int:pk>/', ColumnViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='ustun-detail'),

    # Card endpoints
    path('kartochkalar/', CardViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='card-list'),

    path('kartochkalar/<int:pk>/', CardViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='card-detail'),

    path('kartochkalar/<int:pk>/kochirish/', CardViewSet.as_view({
        'post': 'kochirish'
    }), name='card-kochirish'),

    path('kartochkalar/<int:pk>/qulflash/', CardViewSet.as_view({
        'post': 'qulflash'
    }), name='card-qulflash'),

    path('kartochkalar/<int:pk>/faoliyat/', CardViewSet.as_view({
        'get': 'faoliyat'
    }), name='card-faoliyat'),

    # Tag endpoints
    path('teglar/', TagViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='tag-list'),

    path('teglar/<int:pk>/', TagViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='tag-detail'),

    # Kurs endpoints
    path('kurslar/', KursViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='kurs-list'),

    path('kurslar/<int:pk>/', KursViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='kurs-detail'),

    # Comment endpoints
    path('izohlar/', CommentViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='comment-list'),

    path('izohlar/<int:pk>/', CommentViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='comment-detail'),

    # SMS endpoints
    path('sms/', SMSViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='sms-list'),

    path('sms/<int:pk>/', SMSViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='sms-detail'),

    path('sms/<int:pk>/qayta-yuborish/', SMSViewSet.as_view({
        'post': 'qayta_yuborish'
    }), name='sms-qayta-yuborish'),

    # Call endpoints
    path('qongiroqlar/', CallViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='call-list'),

    path('qongiroqlar/<int:pk>/', CallViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='call-detail'),

    path('qongiroqlar/statistika/', CallViewSet.as_view({
        'get': 'statistika'
    }), name='call-statistika'),

    # Activity endpoints
    path('faoliyat/', ActivityViewSet.as_view({
        'get': 'list'
    }), name='activity-list'),

    path('faoliyat/<int:pk>/', ActivityViewSet.as_view({
        'get': 'retrieve'
    }), name='activity-detail'),
]