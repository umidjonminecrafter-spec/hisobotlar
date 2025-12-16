from django.db import models
from django.utils import timezone


class Board(models.Model):
    """Board (masalan: Leads Board, Tasks Board)"""
    nomi = models.CharField(max_length=100)
    tavsif = models.TextField(blank=True)
    tartib = models.IntegerField(default=0)
    faol = models.BooleanField(default=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'board'
        verbose_name = 'Board'
        verbose_name_plural = 'Board\'lar'
        ordering = ['tartib']

    def __str__(self):
        return self.nomi


class Column(models.Model):
    """Ustunlar (LEADS, EXPECTATION, SET)"""
    board = models.ForeignKey(
        Board,
        on_delete=models.CASCADE,
        related_name='ustunlar'
    )
    nomi = models.CharField(max_length=100)
    rang = models.CharField(max_length=7, default='#3B82F6')  # HEX rang
    tartib = models.IntegerField(default=0)
    limit = models.IntegerField(null=True, blank=True)  # Maksimal kartochkalar soni

    class Meta:
        db_table = 'column'
        verbose_name = 'Ustun'
        verbose_name_plural = 'Ustunlar'
        ordering = ['tartib']

    def __str__(self):
        return f"{self.board.nomi} - {self.nomi}"


class Tag(models.Model):
    """Teglar (Tag'lar)"""
    nomi = models.CharField(max_length=50)
    rang = models.CharField(max_length=7, default='#10B981')
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tag'
        verbose_name = 'Tag'
        verbose_name_plural = 'Tag\'lar'

    def __str__(self):
        return self.nomi


class Kurs(models.Model):
    """Kurslar"""
    nomi = models.CharField(max_length=100)
    tavsif = models.TextField(blank=True)
    narx = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    davomiyligi = models.CharField(max_length=50, blank=True)  # masalan: "3 oy"
    faol = models.BooleanField(default=True)

    class Meta:
        db_table = 'kurs'
        verbose_name = 'Kurs'
        verbose_name_plural = 'Kurslar'

    def __str__(self):
        return self.nomi


class Card(models.Model):
    """Kartochkalar (har bir lid/task)"""
    ustun = models.ForeignKey(
        Column,
        on_delete=models.CASCADE,
        related_name='kartochkalar'
    )
    sarlavha = models.CharField(max_length=200)
    tavsif = models.TextField(blank=True)
    tartib = models.IntegerField(default=0)

    # Lid ma'lumotlari
    ism = models.CharField(max_length=100, blank=True)
    telefon = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)

    # Bog'lanish
    kurs = models.ForeignKey(
        Kurs,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='kartochkalar'
    )
    xodim = models.ForeignKey(
        'konversiya.Xodim',  # Avvalgi API'dagi Xodim modelidan
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='crm_kartochkalar'
    )
    manba = models.ForeignKey(
        'konversiya.MijozManbasi',  # Avvalgi API'dan
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='crm_kartochkalar'
    )

    # Progress
    jami_vazifalar = models.IntegerField(default=0)
    bajarilgan_vazifalar = models.IntegerField(default=0)

    # Teglar
    teglar = models.ManyToManyField(Tag, blank=True, related_name='kartochkalar')

    # Qulflangan
    qulflangan = models.BooleanField(default=False)

    # Sanalar
    muddati = models.DateTimeField(null=True, blank=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)
    yangilangan = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'card'
        verbose_name = 'Kartochka'
        verbose_name_plural = 'Kartochkalar'
        ordering = ['tartib', '-yaratilgan']

    def __str__(self):
        return self.sarlavha

    @property
    def progress_foiz(self):
        """Progress foizi"""
        if self.jami_vazifalar == 0:
            return 0
        return round((self.bajarilgan_vazifalar / self.jami_vazifalar) * 100, 2)


class Comment(models.Model):
    """Izohlar (Comments)"""
    kartochka = models.ForeignKey(
        Card,
        on_delete=models.CASCADE,
        related_name='izohlar'
    )
    xodim = models.ForeignKey(
        'konversiya.Xodim',
        on_delete=models.SET_NULL,
        null=True,
        related_name='crm_izohlar'
    )
    matn = models.TextField()
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'comment'
        verbose_name = 'Izoh'
        verbose_name_plural = 'Izohlar'
        ordering = ['-yaratilgan']

    def __str__(self):
        return f"{self.kartochka.sarlavha} - Izoh"


class Activity(models.Model):
    """Faoliyat tarixi (Activity Log)"""
    HARAKAT_TURLARI = (
        ('yaratildi', 'Yaratildi'),
        ('kochirdi', "Ko'chirdi"),
        ('tahrirladi', 'Tahrirladi'),
        ('izoh_qoshdi', "Izoh qo'shdi"),
        ('qongiroq', "Qo'ng'iroq qildi"),
        ('sms_yubordi', 'SMS yubordi'),
        ('ochirdi', "O'chirdi"),
    )

    kartochka = models.ForeignKey(
        Card,
        on_delete=models.CASCADE,
        related_name='faoliyatlar'
    )
    xodim = models.ForeignKey(
        'konversiya.Xodim',
        on_delete=models.SET_NULL,
        null=True
    )
    harakat = models.CharField(max_length=20, choices=HARAKAT_TURLARI)
    eski_qiymat = models.CharField(max_length=200, blank=True)
    yangi_qiymat = models.CharField(max_length=200, blank=True)
    tavsif = models.TextField(blank=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'activity'
        verbose_name = 'Faoliyat'
        verbose_name_plural = 'Faoliyatlar'
        ordering = ['-yaratilgan']

    def __str__(self):
        return f"{self.kartochka.sarlavha} - {self.harakat}"


class SMS(models.Model):
    """SMS xabarlari"""
    kartochka = models.ForeignKey(
        Card,
        on_delete=models.CASCADE,
        related_name='smslar'
    )
    xodim = models.ForeignKey(
        'konversiya.Xodim',
        on_delete=models.SET_NULL,
        null=True
    )
    telefon = models.CharField(max_length=20)
    matn = models.TextField()
    yuborildi = models.BooleanField(default=False)
    yuborilgan_vaqt = models.DateTimeField(null=True, blank=True)
    xato = models.TextField(blank=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sms'
        verbose_name = 'SMS'
        verbose_name_plural = 'SMS\'lar'
        ordering = ['-yaratilgan']

    def __str__(self):
        return f"SMS - {self.telefon}"


class Call(models.Model):
    """Qo'ng'iroqlar"""
    HOLAT_TURLARI = (
        ('javob_berdi', 'Javob berdi'),
        ('javob_bermadi', 'Javob bermadi'),
        ('band', 'Band'),
        ('ochirgan', "O'chirgan"),
    )

    kartochka = models.ForeignKey(
        Card,
        on_delete=models.CASCADE,
        related_name='qongiroqlar'
    )
    xodim = models.ForeignKey(
        'konversiya.Xodim',
        on_delete=models.SET_NULL,
        null=True
    )
    telefon = models.CharField(max_length=20)
    holat = models.CharField(max_length=20, choices=HOLAT_TURLARI)
    davomiyligi = models.IntegerField(default=0)  # sekundlarda
    izoh = models.TextField(blank=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'call'
        verbose_name = "Qo'ng'iroq"
        verbose_name_plural = "Qo'ng'iroqlar"
        ordering = ['-yaratilgan']

    def __str__(self):
        return f"Call - {self.telefon} - {self.holat}"