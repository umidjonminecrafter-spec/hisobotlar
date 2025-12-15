from django.urls import path
from .views import (
    LidViewSet, MijozManbasiViewSet, XodimViewSet,
    KonversiyaBosqichViewSet, KonversiyaTarixViewSet
)

# ViewSet'lardan path'lar yaratish
urlpatterns = [
    # Lidlar endpoints
    path('lidlar/', LidViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='lid-list'),

    path('lidlar/<int:pk>/', LidViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='lid-detail'),

    path('lidlar/statistika/', LidViewSet.as_view({
        'get': 'statistika'
    }), name='lid-statistika'),

    path('lidlar/voronka/', LidViewSet.as_view({
        'get': 'voronka'
    }), name='lid-voronka'),

    path('lidlar/<int:pk>/holat-ozgartirish/', LidViewSet.as_view({
        'post': 'holat_ozgartirish'
    }), name='lid-holat-ozgartirish'),

    # Mijoz manbalari endpoints
    path('manba/', MijozManbasiViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='manba-list'),

    path('manba/<int:pk>/', MijozManbasiViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='manba-detail'),

    # Xodimlar endpoints
    path('xodimlar/', XodimViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='xodim-list'),

    path('xodimlar/<int:pk>/', XodimViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='xodim-detail'),

    # Konversiya bosqichlari endpoints
    path('bosqichlar/', KonversiyaBosqichViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='bosqich-list'),

    path('bosqichlar/<int:pk>/', KonversiyaBosqichViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='bosqich-detail'),

    # Konversiya tarixi endpoints
    path('tarix/', KonversiyaTarixViewSet.as_view({
        'get': 'list'
    }), name='tarix-list'),

    path('tarix/<int:pk>/', KonversiyaTarixViewSet.as_view({
        'get': 'retrieve'
    }), name='tarix-detail'),
]