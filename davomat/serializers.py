from rest_framework import serializers
from .models import Guruh, Talaba, Dars, Davomat, TarkEtganTalaba
# serializers.py
from .models import  CallLog, SMSLog, WorklySettings


class GuruhSerializer(serializers.ModelSerializer):
    """Guruhlar uchun serializer"""
    talabalar_soni = serializers.SerializerMethodField()

    class Meta:
        model = Guruh
        fields = ['id', 'nomi', 'kurs', 'boshlanish_sana', 'tugash_sana',
                  'faol', 'talabalar_soni', 'yaratilgan']

    def get_talabalar_soni(self, obj):
        return obj.talabalar.filter(holat='aktiv').count()


class TalabaSerializer(serializers.ModelSerializer):
    """Talabalar uchun serializer"""
    guruh_nomi = serializers.CharField(source='guruh.nomi', read_only=True)
    to_liq_ism = serializers.SerializerMethodField()

    class Meta:
        model = Talaba
        fields = ['id', 'ism', 'familiya', 'to_liq_ism', 'telefon',
                  'holat', 'guruh', 'guruh_nomi', 'qoshilgan_sana', 'tark_etgan_sana']

    def get_to_liq_ism(self, obj):
        return f"{obj.ism} {obj.familiya}"


class DarsSerializer(serializers.ModelSerializer):
    """Darslar uchun serializer"""
    guruh_nomi = serializers.CharField(source='guruh.nomi', read_only=True)

    class Meta:
        model = Dars
        fields = ['id', 'guruh', 'guruh_nomi', 'mavzu', 'sana',
                  'boshlanish_vaqti', 'tugash_vaqti', 'yaratilgan']


class DavomatSerializer(serializers.ModelSerializer):
    """Davomat uchun serializer"""
    talaba_ismi = serializers.SerializerMethodField()
    guruh_nomi = serializers.CharField(source='dars.guruh.nomi', read_only=True)
    dars_mavzu = serializers.CharField(source='dars.mavzu', read_only=True)
    dars_sana = serializers.DateField(source='dars.sana', read_only=True)

    class Meta:
        model = Davomat
        fields = ['id', 'talaba', 'talaba_ismi', 'dars', 'dars_mavzu',
                  'dars_sana', 'guruh_nomi', 'holat', 'izoh', 'yaratilgan']

    def get_talaba_ismi(self, obj):
        return f"{obj.talaba.ism} {obj.talaba.familiya}"


class DavomatStatistikaSerializer(serializers.Serializer):
    """Davomat statistikasi"""
    kelgan_talabalar = serializers.IntegerField()
    kelmagan_talabalar = serializers.IntegerField()
    kechikkan = serializers.IntegerField()
    sababli = serializers.IntegerField()
    davomat_belgisiz = serializers.IntegerField()
    jami = serializers.IntegerField()
    kelish_foizi = serializers.FloatField()


class TalabaHisobotSerializer(serializers.Serializer):
    """Talaba hisoboti (detalni)"""
    talaba_id = serializers.IntegerField()
    ism = serializers.CharField()
    holat = serializers.CharField()
    guruh = serializers.CharField()
    jami_darslar = serializers.IntegerField()
    kelgan = serializers.IntegerField()
    kelmagan = serializers.IntegerField()
    davomat_foizi = serializers.FloatField()


class TarkEtganTalabaSerializer(serializers.ModelSerializer):
    """Tark etgan talabalar uchun serializer"""
    talaba_ismi = serializers.SerializerMethodField()
    guruh_nomi = serializers.CharField(source='guruh.nomi', read_only=True)

    class Meta:
        model = TarkEtganTalaba
        fields = ['id', 'talaba', 'talaba_ismi', 'guruh', 'guruh_nomi',
                  'sabab', 'tark_sana', 'izoh', 'yaratilgan']

    def get_talaba_ismi(self, obj):
        return f"{obj.talaba.ism} {obj.talaba.familiya}"


class TarkStatistikaSerializer(serializers.Serializer):
    """Tark etish statistikasi"""
    ustoz_kesimida = serializers.IntegerField()
    kurs_kesimida = serializers.IntegerField()
    oylik_kesimida = serializers.IntegerField()
    sabab_kesimida = serializers.IntegerField()








# serializers.py
from rest_framework import serializers
from .models import LeftStudent, CallLog, SMSLog, WorklySettings

class LeftStudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeftStudent
        fields = '__all__'

class CallLogSerializer(serializers.ModelSerializer):
    vaqt = serializers.DateTimeField(format="%d.%m.%Y %H:%M", read_only=True)

    class Meta:
        model = CallLog
        fields = '__all__'

class SMSLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = SMSLog
        fields = '__all__'

class WorklySettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorklySettings
        fields = '__all__'