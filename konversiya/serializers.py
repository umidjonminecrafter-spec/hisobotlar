from rest_framework import serializers
from .models import Lid, MijozManbasi, Xodim, KonversiyaBosqich, KonversiyaTarix


class MijozManbasiSerializer(serializers.ModelSerializer):
    """Mijoz manbalari uchun serializer"""

    class Meta:
        model = MijozManbasi
        fields = ['id', 'nomi', 'faol', 'yaratilgan']
        read_only_fields = ['yaratilgan']


class XodimSerializer(serializers.ModelSerializer):
    """Xodimlar uchun serializer"""
    to_liq_ism = serializers.SerializerMethodField()

    class Meta:
        model = Xodim
        fields = ['id', 'ism', 'familiya', 'to_liq_ism', 'telefon', 'email', 'faol', 'yaratilgan']
        read_only_fields = ['yaratilgan']

    def get_to_liq_ism(self, obj):
        return f"{obj.ism} {obj.familiya}"


class KonversiyaBosqichSerializer(serializers.ModelSerializer):
    """Konversiya bosqichlari uchun serializer"""

    class Meta:
        model = KonversiyaBosqich
        fields = ['id', 'nomi', 'tur', 'tartib', 'rang']


class LidSerializer(serializers.ModelSerializer):
    """Lidlar uchun serializer"""
    manba_nomi = serializers.CharField(source='manba.nomi', read_only=True, allow_null=True)
    xodim_ismi = serializers.SerializerMethodField()

    class Meta:
        model = Lid
        fields = [
            'id', 'fio', 'telefon', 'holat', 'umumiy_tur',
            'manba', 'manba_nomi',
            'xodim', 'xodim_ismi',
            'izoh', 'yaratilgan', 'yangilangan'
        ]
        read_only_fields = ['yaratilgan', 'yangilangan']

    def get_xodim_ismi(self, obj):
        if obj.xodim:
            return f"{obj.xodim.ism} {obj.xodim.familiya}"
        return None


class KonversiyaTarixSerializer(serializers.ModelSerializer):
    """Konversiya tarixi uchun serializer"""
    lid_fio = serializers.CharField(source='lid.fio', read_only=True)

    class Meta:
        model = KonversiyaTarix
        fields = ['id', 'lid', 'lid_fio', 'eski_holat', 'yangi_holat', 'sana', 'izoh']
        read_only_fields = ['sana']


class KonversiyaStatistikaSerializer(serializers.Serializer):
    """Konversiya statistikasi uchun serializer"""
    bosqich = serializers.CharField()
    soni = serializers.IntegerField()
    foiz = serializers.FloatField()


class VoronkaSerializer(serializers.Serializer):
    """Sotuvlar voronkasi uchun serializer"""
    sorovlar = serializers.IntegerField()
    kutish = serializers.IntegerField()
    toplam = serializers.IntegerField()
    davomat = serializers.IntegerField()
    tolangan = serializers.IntegerField()
    jami = serializers.IntegerField()
    konversiya_foizi = serializers.FloatField()