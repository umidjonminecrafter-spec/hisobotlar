from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q
from datetime import datetime, timedelta
from .models import Lid, MijozManbasi, Xodim, KonversiyaBosqich, KonversiyaTarix
from .serializers import (
    LidSerializer, MijozManbasiSerializer, XodimSerializer,
    KonversiyaBosqichSerializer, KonversiyaTarixSerializer,
    KonversiyaStatistikaSerializer, VoronkaSerializer
)


class MijozManbasiViewSet(viewsets.ModelViewSet):
    """Mijoz manbalari CRUD API"""
    queryset = MijozManbasi.objects.all()
    serializer_class = MijozManbasiSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        faol = self.request.query_params.get('faol', None)
        if faol is not None:
            qs = qs.filter(faol=faol.lower() == 'true')
        return qs


class XodimViewSet(viewsets.ModelViewSet):
    """Xodimlar CRUD API"""
    queryset = Xodim.objects.all()
    serializer_class = XodimSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        faol = self.request.query_params.get('faol', None)
        if faol is not None:
            qs = qs.filter(faol=faol.lower() == 'true')
        return qs


class KonversiyaBosqichViewSet(viewsets.ModelViewSet):
    """Konversiya bosqichlari CRUD API"""
    queryset = KonversiyaBosqich.objects.all()
    serializer_class = KonversiyaBosqichSerializer


class LidViewSet(viewsets.ModelViewSet):
    """Lidlar CRUD API"""
    queryset = Lid.objects.select_related('manba', 'xodim').all()
    serializer_class = LidSerializer

    def get_queryset(self):
        qs = super().get_queryset()

        # Holat bo'yicha filter
        holat = self.request.query_params.get('holat', None)
        if holat:
            qs = qs.filter(holat=holat)

        # Manba bo'yicha filter
        manba = self.request.query_params.get('manba', None)
        if manba:
            qs = qs.filter(manba_id=manba)

        # Xodim bo'yicha filter
        xodim = self.request.query_params.get('xodim', None)
        if xodim:
            qs = qs.filter(xodim_id=xodim)

        # Umumiy tur bo'yicha filter
        umumiy_tur = self.request.query_params.get('umumiy_tur', None)
        if umumiy_tur:
            qs = qs.filter(umumiy_tur=umumiy_tur)

        # Sana oralig'i bo'yicha filter
        boshlanish = self.request.query_params.get('boshlanish', None)
        tugash = self.request.query_params.get('tugash', None)
        if boshlanish and tugash:
            qs = qs.filter(yaratilgan__date__gte=boshlanish, yaratilgan__date__lte=tugash)

        return qs

    def perform_create(self, serializer):
        lid = serializer.save()
        # Tarix yaratish
        KonversiyaTarix.objects.create(
            lid=lid,
            yangi_holat=lid.holat,
            izoh="Yangi lid yaratildi"
        )

    def perform_update(self, serializer):
        eski_holat = self.get_object().holat
        lid = serializer.save()

        # Agar holat o'zgargan bo'lsa, tarixga yozish
        if eski_holat != lid.holat:
            KonversiyaTarix.objects.create(
                lid=lid,
                eski_holat=eski_holat,
                yangi_holat=lid.holat,
                izoh=f"Holat o'zgartirildi: {eski_holat} -> {lid.holat}"
            )

    @action(detail=False, methods=['get'])
    def statistika(self, request):
        """Umumiy statistika"""
        boshlanish = request.query_params.get('boshlanish')
        tugash = request.query_params.get('tugash')

        qs = self.get_queryset()
        if boshlanish and tugash:
            qs = qs.filter(yaratilgan__date__gte=boshlanish, yaratilgan__date__lte=tugash)

        jami = qs.count()
        statistika = qs.values('holat').annotate(soni=Count('id'))

        natija = []
        for item in statistika:
            foiz = (item['soni'] / jami * 100) if jami > 0 else 0
            natija.append({
                'bosqich': item['holat'],
                'soni': item['soni'],
                'foiz': round(foiz, 2)
            })

        serializer = KonversiyaStatistikaSerializer(natija, many=True)
        return Response({
            'jami': jami,
            'bosqichlar': serializer.data
        })

    @action(detail=False, methods=['get'])
    def voronka(self, request):
        """Sotuvlar voronkasi ma'lumotlari"""
        boshlanish = request.query_params.get('boshlanish')
        tugash = request.query_params.get('tugash')

        qs = self.get_queryset()
        if boshlanish and tugash:
            qs = qs.filter(yaratilgan__date__gte=boshlanish, yaratilgan__date__lte=tugash)

        sorovlar = qs.filter(holat='sorovlar').count()
        kutish = qs.filter(holat='kutish').count()
        toplam = qs.filter(holat='toplam').count()
        davomat = qs.filter(holat='davomat').count()
        tolangan = qs.filter(holat='tolangan').count()
        jami = qs.count()

        konversiya = (tolangan / sorovlar * 100) if sorovlar > 0 else 0

        data = {
            'sorovlar': sorovlar,
            'kutish': kutish,
            'toplam': toplam,
            'davomat': davomat,
            'tolangan': tolangan,
            'jami': jami,
            'konversiya_foizi': round(konversiya, 2)
        }

        serializer = VoronkaSerializer(data)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def holat_ozgartirish(self, request, pk=None):
        """Lid holatini o'zgartirish"""
        lid = self.get_object()
        yangi_holat = request.data.get('holat')
        izoh = request.data.get('izoh', '')

        if not yangi_holat:
            return Response(
                {'xato': 'Holat kiritilmagan'},
                status=status.HTTP_400_BAD_REQUEST
            )

        eski_holat = lid.holat
        lid.holat = yangi_holat
        lid.save()

        # Tarixga yozish
        KonversiyaTarix.objects.create(
            lid=lid,
            eski_holat=eski_holat,
            yangi_holat=yangi_holat,
            izoh=izoh
        )

        serializer = self.get_serializer(lid)
        return Response(serializer.data)


class KonversiyaTarixViewSet(viewsets.ReadOnlyModelViewSet):
    """Konversiya tarixi (faqat o'qish)"""
    queryset = KonversiyaTarix.objects.select_related('lid').all()
    serializer_class = KonversiyaTarixSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        lid_id = self.request.query_params.get('lid', None)
        if lid_id:
            qs = qs.filter(lid_id=lid_id)
        return qs