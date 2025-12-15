from django.db import models
from django.utils import timezone


class MijozManbasi(models.Model):
    """Mijoz manbalari (Instagram, Telegram, va boshqalar)"""
    nomi = models.CharField(max_length=100, unique=True)
    faol = models.BooleanField(default=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'mijoz_manbasi'
        verbose_name = 'Mijoz manbasi'
        verbose_name_plural = 'Mijoz manbalari'

    def __str__(self):
        return self.nomi


class Xodim(models.Model):
    """Xodimlar (sotuvchilar)"""
    ism = models.CharField(max_length=100)
    familiya = models.CharField(max_length=100)
    telefon = models.CharField(max_length=20, unique=True)
    email = models.EmailField(blank=True, null=True)
    faol = models.BooleanField(default=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'xodim'
        verbose_name = 'Xodim'
        verbose_name_plural = 'Xodimlar'

    def __str__(self):
        return f"{self.ism} {self.familiya}"


class KonversiyaBosqich(models.Model):
    """Konversiya bosqichlari (So'rovlar, Kutish, To'plam, va h.k.)"""
    BOSQICH_TURLARI = (
        ('sorovlar', "So'rovlar"),
        ('kutish', 'Kutish'),
        ('toplam', "To'plam"),
        ('davomat', 'Davomat'),
        ('tolangan', "To'langan"),
    )

    nomi = models.CharField(max_length=100)
    tur = models.CharField(max_length=20, choices=BOSQICH_TURLARI)
    tartib = models.IntegerField(default=0)
    rang = models.CharField(max_length=7, default='#FF6B6B')  # HEX rang

    class Meta:
        db_table = 'konversiya_bosqich'
        verbose_name = 'Konversiya bosqichi'
        verbose_name_plural = 'Konversiya bosqichlari'
        ordering = ['tartib']

    def __str__(self):
        return self.nomi


class Lid(models.Model):
    """Lidlar (potensial mijozlar)"""
    HOLAT_TURLARI = (
        ('sorovlar', "So'rovlar"),
        ('kutish', 'Kutish'),
        ('toplam', "To'plam"),
        ('davomat', 'Davomat'),
        ('tolangan', "To'langan"),
    )

    UMUMIY_TUR = (
        ('umumiy', 'Umumiy'),
        ('kochirilgan', "Ko'chirilgan"),
        ('ushbu_bolimdagi', 'Ushbu bo\'limdagi'),
    )

    fio = models.CharField(max_length=200, verbose_name='F.I.O')
    telefon = models.CharField(max_length=20)
    holat = models.CharField(max_length=20, choices=HOLAT_TURLARI, default='sorovlar')
    umumiy_tur = models.CharField(max_length=20, choices=UMUMIY_TUR, default='umumiy', verbose_name='Umumiy tur')

    # Foreign keys
    manba = models.ForeignKey(
        MijozManbasi,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lidlar'
    )
    xodim = models.ForeignKey(
        Xodim,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lidlar'
    )

    # Qo'shimcha ma'lumotlar
    izoh = models.TextField(blank=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)
    yangilangan = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lid'
        verbose_name = 'Lid'
        verbose_name_plural = 'Lidlar'
        ordering = ['-yaratilgan']

    def __str__(self):
        return f"{self.fio} - {self.telefon}"


class KonversiyaTarix(models.Model):
    """Lidning konversiya tarixi"""
    lid = models.ForeignKey(
        Lid,
        on_delete=models.CASCADE,
        related_name='tarix'
    )
    eski_holat = models.CharField(max_length=20, null=True, blank=True)
    yangi_holat = models.CharField(max_length=20)
    sana = models.DateTimeField(auto_now_add=True)
    izoh = models.TextField(blank=True)

    class Meta:
        db_table = 'konversiya_tarix'
        verbose_name = 'Konversiya tarixi'
        verbose_name_plural = 'Konversiya tarixlari'
        ordering = ['-sana']

    def __str__(self):
        return f"{self.lid.fio}: {self.eski_holat} -> {self.yangi_holat}"