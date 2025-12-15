from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q, Case, When, IntegerField
from datetime import datetime
from .models import Guruh, Talaba, Dars, Davomat, TarkEtganTalaba
from .serializers import (
    GuruhSerializer, TalabaSerializer, DarsSerializer,
    DavomatSerializer, DavomatStatistikaSerializer,
    TalabaHisobotSerializer, TarkEtganTalabaSerializer
)
# views.py
from rest_framework import generics
from rest_framework.response import Response
from django.db.models import Count
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.pagination import PageNumberPagination
from .models import  CallLog, SMSLog, WorklySettings
from .serializers import  CallLogSerializer, SMSLogSerializer, WorklySettingsSerializer


class GuruhViewSet(viewsets.ModelViewSet):
    """Guruhlar CRUD API"""
    queryset = Guruh.objects.all()
    serializer_class = GuruhSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        faol = self.request.query_params.get('faol')
        if faol:
            qs = qs.filter(faol=faol.lower() == 'true')
        return qs


class TalabaViewSet(viewsets.ModelViewSet):
    """Talabalar CRUD API"""
    queryset = Talaba.objects.select_related('guruh').all()
    serializer_class = TalabaSerializer

    def get_queryset(self):
        qs = super().get_queryset()

        holat = self.request.query_params.get('holat')
        if holat:
            qs = qs.filter(holat=holat)

        guruh = self.request.query_params.get('guruh')
        if guruh:
            qs = qs.filter(guruh_id=guruh)

        return qs


class DarsViewSet(viewsets.ModelViewSet):
    """Darslar CRUD API"""
    queryset = Dars.objects.select_related('guruh').all()
    serializer_class = DarsSerializer

    def get_queryset(self):
        qs = super().get_queryset()

        guruh = self.request.query_params.get('guruh')
        if guruh:
            qs = qs.filter(guruh_id=guruh)

        boshlanish = self.request.query_params.get('boshlanish')
        tugash = self.request.query_params.get('tugash')
        if boshlanish and tugash:
            qs = qs.filter(sana__gte=boshlanish, sana__lte=tugash)

        return qs


class DavomatViewSet(viewsets.ModelViewSet):
    """Davomat CRUD API"""
    queryset = Davomat.objects.select_related('talaba', 'dars', 'dars__guruh').all()
    serializer_class = DavomatSerializer

    def get_queryset(self):
        qs = super().get_queryset()

        talaba = self.request.query_params.get('talaba')
        if talaba:
            qs = qs.filter(talaba_id=talaba)

        dars = self.request.query_params.get('dars')
        if dars:
            qs = qs.filter(dars_id=dars)

        guruh = self.request.query_params.get('guruh')
        if guruh:
            qs = qs.filter(dars__guruh_id=guruh)

        holat = self.request.query_params.get('holat')
        if holat:
            qs = qs.filter(holat=holat)

        boshlanish = self.request.query_params.get('boshlanish')
        tugash = self.request.query_params.get('tugash')
        if boshlanish and tugash:
            qs = qs.filter(dars__sana__gte=boshlanish, dars__sana__lte=tugash)

        return qs

    @action(detail=False, methods=['get'])
    def statistika(self, request):
        """Umumiy davomat statistikasi"""
        boshlanish = request.query_params.get('boshlanish')
        tugash = request.query_params.get('tugash')
        guruh = request.query_params.get('guruh')

        qs = self.get_queryset()

        # Sana filter
        if boshlanish and tugash:
            qs = qs.filter(dars__sana__gte=boshlanish, dars__sana__lte=tugash)

        # Guruh filter
        if guruh:
            qs = qs.filter(dars__guruh_id=guruh)

        # Statistika
        kelgan = qs.filter(holat='kelgan').count()
        kelmagan = qs.filter(holat='kelmagan').count()
        kechikkan = qs.filter(holat='kechikkan').count()
        sababli = qs.filter(holat='sababli').count()

        # Sana oralig'idagi barcha darslar va talabalar
        darslar_qs = Dars.objects.all()
        if boshlanish and tugash:
            darslar_qs = darslar_qs.filter(sana__gte=boshlanish, sana__lte=tugash)
        if guruh:
            darslar_qs = darslar_qs.filter(guruh_id=guruh)

        jami_darslar = darslar_qs.count()

        talabalar_qs = Talaba.objects.filter(holat='aktiv')
        if guruh:
            talabalar_qs = talabalar_qs.filter(guruh_id=guruh)

        jami_talabalar = talabalar_qs.count()
        kutilgan_jami = jami_darslar * jami_talabalar

        # Davomat belgisiz (kelmaganlar va belgisizlar)
        belgisiz = kutilgan_jami - (kelgan + kelmagan + kechikkan + sababli)

        kelish_foizi = (kelgan / kutilgan_jami * 100) if kutilgan_jami > 0 else 0

        data = {
            'kelgan_talabalar': kelgan,
            'kelmagan_talabalar': kelmagan,
            'kechikkan': kechikkan,
            'sababli': sababli,
            'davomat_belgisiz': belgisiz,
            'jami': kutilgan_jami,
            'kelish_foizi': round(kelish_foizi, 2)
        }

        serializer = DavomatStatistikaSerializer(data)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def talaba_hisoboti(self, request):
        """Har bir talaba uchun alohida hisobot"""
        boshlanish = request.query_params.get('boshlanish')
        tugash = request.query_params.get('tugash')
        guruh = request.query_params.get('guruh')

        talabalar_qs = Talaba.objects.filter(holat='aktiv')
        if guruh:
            talabalar_qs = talabalar_qs.filter(guruh_id=guruh)

        hisobot = []
        for talaba in talabalar_qs:
            davomat_qs = Davomat.objects.filter(talaba=talaba)

            if boshlanish and tugash:
                davomat_qs = davomat_qs.filter(
                    dars__sana__gte=boshlanish,
                    dars__sana__lte=tugash
                )

            jami_darslar = davomat_qs.count()
            kelgan = davomat_qs.filter(holat='kelgan').count()
            kelmagan = davomat_qs.filter(holat='kelmagan').count()

            davomat_foizi = (kelgan / jami_darslar * 100) if jami_darslar > 0 else 0

            hisobot.append({
                'talaba_id': talaba.id,
                'ism': f"{talaba.ism} {talaba.familiya}",
                'holat': talaba.holat,
                'guruh': talaba.guruh.nomi if talaba.guruh else '',
                'jami_darslar': jami_darslar,
                'kelgan': kelgan,
                'kelmagan': kelmagan,
                'davomat_foizi': round(davomat_foizi, 2)
            })

        serializer = TalabaHisobotSerializer(hisobot, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def ommaviy_belgilash(self, request):
        """Bir darsda barcha talabalarni belgilash"""
        dars_id = request.data.get('dars_id')
        holat = request.data.get('holat', 'kelgan')

        if not dars_id:
            return Response(
                {'xato': 'Dars ID kiritilmagan'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            dars = Dars.objects.get(id=dars_id)
        except Dars.DoesNotExist:
            return Response(
                {'xato': 'Dars topilmadi'},
                status=status.HTTP_404_NOT_FOUND
            )

        talabalar = Talaba.objects.filter(
            guruh=dars.guruh,
            holat='aktiv'
        )

        yaratilgan = 0
        for talaba in talabalar:
            davomat, created = Davomat.objects.get_or_create(
                talaba=talaba,
                dars=dars,
                defaults={'holat': holat}
            )
            if created:
                yaratilgan += 1

        return Response({
            'muvaffaqiyat': True,
            'yaratilgan': yaratilgan,
            'jami': talabalar.count()
        })


class TarkEtganTalabaViewSet(viewsets.ModelViewSet):
    """Tark etgan talabalar CRUD API"""
    queryset = TarkEtganTalaba.objects.select_related('talaba', 'guruh').all()
    serializer_class = TarkEtganTalabaSerializer

    def get_queryset(self):
        qs = super().get_queryset()

        guruh = self.request.query_params.get('guruh')
        if guruh:
            qs = qs.filter(guruh_id=guruh)

        sabab = self.request.query_params.get('sabab')
        if sabab:
            qs = qs.filter(sabab=sabab)

        boshlanish = self.request.query_params.get('boshlanish')
        tugash = self.request.query_params.get('tugash')
        if boshlanish and tugash:
            qs = qs.filter(tark_sana__gte=boshlanish, tark_sana__lte=tugash)

        return qs

    @action(detail=False, methods=['get'])
    def statistika(self, request):
        """Tark etish statistikasi"""
        boshlanish = request.query_params.get('boshlanish')
        tugash = request.query_params.get('tugash')

        qs = self.get_queryset()
        if boshlanish and tugash:
            qs = qs.filter(tark_sana__gte=boshlanish, tark_sana__lte=tugash)

        # Guruh bo'yicha
        guruh_stat = qs.values('guruh__nomi').annotate(soni=Count('id'))

        # Sabab bo'yicha
        sabab_stat = qs.values('sabab').annotate(soni=Count('id'))

        return Response({
            'jami': qs.count(),
            'guruh_kesimida': list(guruh_stat),
            'sabab_kesimida': list(sabab_stat)
        })




# views.py
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.db.models import Count
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import LeftStudent, CallLog, SMSLog, WorklySettings
from .serializers import LeftStudentSerializer, CallLogSerializer, SMSLogSerializer, WorklySettingsSerializer

class StandardPagination(PageNumberPagination):
    page_size = 20

class LeftStudentsView(generics.ListCreateAPIView):
    queryset = LeftStudent.objects.all()
    serializer_class = LeftStudentSerializer
    pagination_class = StandardPagination

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['kurs', 'oqituvchi', 'sabab', 'tark_etgan_sana']
    search_fields = ['ism', 'telefon']
    ordering_fields = ['tark_etgan_sana']

    def list(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)

        all_qs = self.filter_queryset(LeftStudent.objects.all())

        grafiklar = {
            "ustoz_kesimida": list(all_qs.values('oqituvchi').annotate(count=Count('id'))),
            "kurs_kesimida": list(all_qs.values('kurs').annotate(count=Count('id'))),
            "oylik_kesimida": list(all_qs.extra(select={'oy': "strftime('%%Y-%%m', tark_etgan_sana)"}).values('oy').annotate(count=Count('id'))),
            "sabab_kesimida": list(all_qs.values('sabab').annotate(count=Count('id'))),
        }

        return Response({
            "talabalar": serializer.data,
            "grafiklar": grafiklar
        })


class CallLogsView(generics.ListCreateAPIView):
    queryset = CallLog.objects.all()
    serializer_class = CallLogSerializer

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]

    # To‘g‘ri sintaksis – dict formatida
    filterset_fields = {
        'turi': ['exact'],
        'kim': ['exact', 'icontains'],
        'kimga': ['exact', 'icontains'],
        'shlyuz': ['exact', 'icontains'],
        'natija': ['exact'],
        'vaqt': ['exact', 'gte', 'lte', 'date', 'date__gte', 'date__lte'],  # ← shu qator muhim!
    }

    search_fields = ['kim', 'kimga', 'shlyuz']
    ordering_fields = ['vaqt']
    ordering = ['-vaqt']

    def list(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)

        if not queryset.exists():
            return Response({
                "message": "Ko‘rsatiladigan ma’lumotlar yo‘q",
                "qongiroqlar": []
            })

        return Response({
            "qongiroqlar": serializer.data
        })

class SMSLogsView(generics.ListCreateAPIView):
    queryset = SMSLog.objects.all()
    serializer_class = SMSLogSerializer

    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['sana']

    def list(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)

        if not queryset.exists():
            return Response({
                "message": "Ko‘rsatiladigan ma’lumotlar yo‘q",
                "smslar": []
            })

        return Response({
            "smslar": serializer.data
        })

class WorklySettingsView(generics.RetrieveUpdateAPIView):
    queryset = WorklySettings.objects.all()
    serializer_class = WorklySettingsSerializer

    def get_object(self):
        obj, created = WorklySettings.objects.get_or_create(id=1)
        return obj