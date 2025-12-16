from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from django.utils import timezone
from .models import Board, Column, Card, Tag, Kurs, Comment, Activity, SMS, Call
from .serializers import (
    BoardSerializer, ColumnSerializer, CardSerializer, CardDetailSerializer,
    TagSerializer, KursSerializer, CommentSerializer, ActivitySerializer,
    SMSSerializer, CallSerializer, CardMoveSerializer
)


class BoardViewSet(viewsets.ModelViewSet):
    """Board CRUD"""
    queryset = Board.objects.prefetch_related('ustunlar').all()
    serializer_class = BoardSerializer


class ColumnViewSet(viewsets.ModelViewSet):
    """Column CRUD"""
    queryset = Column.objects.prefetch_related('kartochkalar').all()
    serializer_class = ColumnSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        board = self.request.query_params.get('board')
        if board:
            qs = qs.filter(board_id=board)
        return qs


class TagViewSet(viewsets.ModelViewSet):
    """Tag CRUD"""
    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class KursViewSet(viewsets.ModelViewSet):
    """Kurs CRUD"""
    queryset = Kurs.objects.all()
    serializer_class = KursSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        faol = self.request.query_params.get('faol')
        if faol:
            qs = qs.filter(faol=faol.lower() == 'true')
        return qs


class CardViewSet(viewsets.ModelViewSet):
    """Card CRUD va barcha operatsiyalar"""
    queryset = Card.objects.select_related('ustun', 'kurs', 'xodim', 'manba').prefetch_related('teglar').all()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CardDetailSerializer
        return CardSerializer

    def get_queryset(self):
        qs = super().get_queryset()

        # Filter'lar
        ustun = self.request.query_params.get('ustun')
        if ustun:
            qs = qs.filter(ustun_id=ustun)

        board = self.request.query_params.get('board')
        if board:
            qs = qs.filter(ustun__board_id=board)

        kurs = self.request.query_params.get('kurs')
        if kurs:
            qs = qs.filter(kurs_id=kurs)

        xodim = self.request.query_params.get('xodim')
        if xodim:
            qs = qs.filter(xodim_id=xodim)

        manba = self.request.query_params.get('manba')
        if manba:
            qs = qs.filter(manba_id=manba)

        tag = self.request.query_params.get('tag')
        if tag:
            qs = qs.filter(teglar__id=tag)

        qidiruv = self.request.query_params.get('qidiruv')
        if qidiruv:
            qs = qs.filter(
                Q(sarlavha__icontains=qidiruv) |
                Q(ism__icontains=qidiruv) |
                Q(telefon__icontains=qidiruv)
            )

        boshlanish = self.request.query_params.get('boshlanish')
        tugash = self.request.query_params.get('tugash')
        if boshlanish and tugash:
            qs = qs.filter(yaratilgan__date__gte=boshlanish, yaratilgan__date__lte=tugash)

        return qs

    def perform_create(self, serializer):
        card = serializer.save()
        # Activity log
        Activity.objects.create(
            kartochka=card,
            harakat='yaratildi',
            tavsif=f"Kartochka yaratildi: {card.sarlavha}"
        )

    def perform_update(self, serializer):
        old_card = self.get_object()
        card = serializer.save()

        # O'zgarishlarni log qilish
        if old_card.ustun != card.ustun:
            Activity.objects.create(
                kartochka=card,
                harakat='kochirdi',
                eski_qiymat=old_card.ustun.nomi,
                yangi_qiymat=card.ustun.nomi,
                tavsif=f"{old_card.ustun.nomi} -> {card.ustun.nomi}"
            )

    def perform_destroy(self, instance):
        Activity.objects.create(
            kartochka=instance,
            harakat='ochirdi',
            tavsif=f"Kartochka o'chirildi: {instance.sarlavha}"
        )
        instance.delete()

    @action(detail=True, methods=['post'])
    def kochirish(self, request, pk=None):
        """Kartochkani boshqa ustunga ko'chirish (Drag & Drop)"""
        card = self.get_object()
        serializer = CardMoveSerializer(data=request.data)

        if serializer.is_valid():
            yangi_ustun_id = serializer.validated_data['yangi_ustun_id']
            yangi_tartib = serializer.validated_data.get('yangi_tartib', 0)

            try:
                yangi_ustun = Column.objects.get(id=yangi_ustun_id)
            except Column.DoesNotExist:
                return Response(
                    {'xato': 'Ustun topilmadi'},
                    status=status.HTTP_404_NOT_FOUND
                )

            eski_ustun = card.ustun
            card.ustun = yangi_ustun
            card.tartib = yangi_tartib
            card.save()

            # Activity log
            Activity.objects.create(
                kartochka=card,
                harakat='kochirdi',
                eski_qiymat=eski_ustun.nomi,
                yangi_qiymat=yangi_ustun.nomi
            )

            return Response({
                'muvaffaqiyat': True,
                'kartochka': CardSerializer(card).data
            })

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def qulflash(self, request, pk=None):
        """Kartochkani qulflash/ochish"""
        card = self.get_object()
        card.qulflangan = not card.qulflangan
        card.save()

        return Response({
            'muvaffaqiyat': True,
            'qulflangan': card.qulflangan
        })

    @action(detail=True, methods=['get'])
    def faoliyat(self, request, pk=None):
        """Kartochka faoliyat tarixi"""
        card = self.get_object()
        activities = card.faoliyatlar.all()
        serializer = ActivitySerializer(activities, many=True)
        return Response(serializer.data)


class CommentViewSet(viewsets.ModelViewSet):
    """Comment CRUD"""
    queryset = Comment.objects.select_related('kartochka', 'xodim').all()
    serializer_class = CommentSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        kartochka = self.request.query_params.get('kartochka')
        if kartochka:
            qs = qs.filter(kartochka_id=kartochka)
        return qs

    def perform_create(self, serializer):
        comment = serializer.save()
        # Activity log
        Activity.objects.create(
            kartochka=comment.kartochka,
            xodim=comment.xodim,
            harakat='izoh_qoshdi',
            tavsif=f"Izoh qo'shdi: {comment.matn[:50]}..."
        )


class SMSViewSet(viewsets.ModelViewSet):
    """SMS CRUD"""
    queryset = SMS.objects.select_related('kartochka', 'xodim').all()
    serializer_class = SMSSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        kartochka = self.request.query_params.get('kartochka')
        if kartochka:
            qs = qs.filter(kartochka_id=kartochka)
        return qs

    def perform_create(self, serializer):
        sms = serializer.save()

        # Bu yerda real SMS yuborish logikasini qo'shing
        # masalan: Eskiz.uz, Playmobile API

        # Activity log
        Activity.objects.create(
            kartochka=sms.kartochka,
            xodim=sms.xodim,
            harakat='sms_yubordi',
            tavsif=f"SMS yuborildi: {sms.telefon}"
        )

    @action(detail=True, methods=['post'])
    def qayta_yuborish(self, request, pk=None):
        """SMS'ni qayta yuborish"""
        sms = self.get_object()

        # SMS yuborish logikasi
        # ...

        sms.yuborildi = True
        sms.yuborilgan_vaqt = timezone.now()
        sms.save()

        return Response({
            'muvaffaqiyat': True,
            'xabar': 'SMS qayta yuborildi'
        })


class CallViewSet(viewsets.ModelViewSet):
    """Call CRUD"""
    queryset = Call.objects.select_related('kartochka', 'xodim').all()
    serializer_class = CallSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        kartochka = self.request.query_params.get('kartochka')
        if kartochka:
            qs = qs.filter(kartochka_id=kartochka)
        return qs

    def perform_create(self, serializer):
        call = serializer.save()

        # Activity log
        Activity.objects.create(
            kartochka=call.kartochka,
            xodim=call.xodim,
            harakat='qongiroq',
            tavsif=f"Qo'ng'iroq: {call.telefon} - {call.holat}"
        )

    @action(detail=False, methods=['get'])
    def statistika(self, request):
        """Qo'ng'iroqlar statistikasi"""
        kartochka = request.query_params.get('kartochka')

        qs = self.get_queryset()
        if kartochka:
            qs = qs.filter(kartochka_id=kartochka)

        jami = qs.count()
        javob_berdi = qs.filter(holat='javob_berdi').count()
        javob_bermadi = qs.filter(holat='javob_bermadi').count()
        band = qs.filter(holat='band').count()
        ochirgan = qs.filter(holat='ochirgan').count()

        return Response({
            'jami': jami,
            'javob_berdi': javob_berdi,
            'javob_bermadi': javob_bermadi,
            'band': band,
            'ochirgan': ochirgan,
            'javob_berish_foizi': round((javob_berdi / jami * 100), 2) if jami > 0 else 0
        })


class ActivityViewSet(viewsets.ReadOnlyModelViewSet):
    """Activity (faqat o'qish)"""
    queryset = Activity.objects.select_related('kartochka', 'xodim').all()
    serializer_class = ActivitySerializer

    def get_queryset(self):
        qs = super().get_queryset()
        kartochka = self.request.query_params.get('kartochka')
        if kartochka:
            qs = qs.filter(kartochka_id=kartochka)
        return qs