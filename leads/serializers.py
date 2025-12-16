from rest_framework import serializers
from .models import Board, Column, Card, Tag, Kurs, Comment, Activity, SMS, Call


class TagSerializer(serializers.ModelSerializer):
    """Tag serializer"""

    class Meta:
        model = Tag
        fields = ['id', 'nomi', 'rang', 'yaratilgan']


class KursSerializer(serializers.ModelSerializer):
    """Kurs serializer"""

    class Meta:
        model = Kurs
        fields = ['id', 'nomi', 'tavsif', 'narx', 'davomiyligi', 'faol']


class CommentSerializer(serializers.ModelSerializer):
    """Comment serializer"""
    xodim_ismi = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'kartochka', 'xodim', 'xodim_ismi', 'matn', 'yaratilgan']

    def get_xodim_ismi(self, obj):
        if obj.xodim:
            return f"{obj.xodim.ism} {obj.xodim.familiya}"
        return None


class ActivitySerializer(serializers.ModelSerializer):
    """Activity serializer"""
    xodim_ismi = serializers.SerializerMethodField()

    class Meta:
        model = Activity
        fields = ['id', 'kartochka', 'xodim', 'xodim_ismi', 'harakat',
                  'eski_qiymat', 'yangi_qiymat', 'tavsif', 'yaratilgan']

    def get_xodim_ismi(self, obj):
        if obj.xodim:
            return f"{obj.xodim.ism} {obj.xodim.familiya}"
        return None


class SMSSerializer(serializers.ModelSerializer):
    """SMS serializer"""
    xodim_ismi = serializers.SerializerMethodField()

    class Meta:
        model = SMS
        fields = ['id', 'kartochka', 'xodim', 'xodim_ismi', 'telefon',
                  'matn', 'yuborildi', 'yuborilgan_vaqt', 'xato', 'yaratilgan']

    def get_xodim_ismi(self, obj):
        if obj.xodim:
            return f"{obj.xodim.ism} {obj.xodim.familiya}"
        return None


class CallSerializer(serializers.ModelSerializer):
    """Call serializer"""
    xodim_ismi = serializers.SerializerMethodField()

    class Meta:
        model = Call
        fields = ['id', 'kartochka', 'xodim', 'xodim_ismi', 'telefon',
                  'holat', 'davomiyligi', 'izoh', 'yaratilgan']

    def get_xodim_ismi(self, obj):
        if obj.xodim:
            return f"{obj.xodim.ism} {obj.xodim.familiya}"
        return None


class CardSerializer(serializers.ModelSerializer):
    """Card serializer"""
    teglar_info = TagSerializer(source='teglar', many=True, read_only=True)
    kurs_nomi = serializers.CharField(source='kurs.nomi', read_only=True)
    xodim_ismi = serializers.SerializerMethodField()
    manba_nomi = serializers.CharField(source='manba.nomi', read_only=True)
    progress_foiz = serializers.ReadOnlyField()
    izohlar_soni = serializers.SerializerMethodField()

    class Meta:
        model = Card
        fields = [
            'id', 'ustun', 'sarlavha', 'tavsif', 'tartib',
            'ism', 'telefon', 'email',
            'kurs', 'kurs_nomi', 'xodim', 'xodim_ismi',
            'manba', 'manba_nomi',
            'jami_vazifalar', 'bajarilgan_vazifalar', 'progress_foiz',
            'teglar', 'teglar_info', 'qulflangan',
            'muddati', 'yaratilgan', 'yangilangan', 'izohlar_soni'
        ]

    def get_xodim_ismi(self, obj):
        if obj.xodim:
            return f"{obj.xodim.ism} {obj.xodim.familiya}"
        return None

    def get_izohlar_soni(self, obj):
        return obj.izohlar.count()


class CardDetailSerializer(CardSerializer):
    """Card batafsil ma'lumotlar bilan"""
    izohlar = CommentSerializer(many=True, read_only=True)
    faoliyatlar = ActivitySerializer(many=True, read_only=True)
    smslar = SMSSerializer(many=True, read_only=True)
    qongiroqlar = CallSerializer(many=True, read_only=True)

    class Meta(CardSerializer.Meta):
        fields = CardSerializer.Meta.fields + ['izohlar', 'faoliyatlar', 'smslar', 'qongiroqlar']


class ColumnSerializer(serializers.ModelSerializer):
    """Column serializer"""
    kartochkalar = CardSerializer(many=True, read_only=True)
    kartochkalar_soni = serializers.SerializerMethodField()

    class Meta:
        model = Column
        fields = ['id', 'board', 'nomi', 'rang', 'tartib', 'limit',
                  'kartochkalar', 'kartochkalar_soni']

    def get_kartochkalar_soni(self, obj):
        return obj.kartochkalar.count()


class BoardSerializer(serializers.ModelSerializer):
    """Board serializer"""
    ustunlar = ColumnSerializer(many=True, read_only=True)

    class Meta:
        model = Board
        fields = ['id', 'nomi', 'tavsif', 'tartib', 'faol', 'yaratilgan', 'ustunlar']


class CardMoveSerializer(serializers.Serializer):
    """Kartochkani ko'chirish uchun"""
    yangi_ustun_id = serializers.IntegerField()
    yangi_tartib = serializers.IntegerField(required=False)