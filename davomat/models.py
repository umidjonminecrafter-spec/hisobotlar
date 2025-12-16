from django.db import models
from django.utils import timezone




class Guruh(models.Model):

    nomi = models.CharField(max_length=100)
    kurs = models.CharField(max_length=100, blank=True)
    boshlanish_sana = models.DateField()
    tugash_sana = models.DateField(null=True, blank=True)
    faol = models.BooleanField(default=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'guruh'
        verbose_name = 'Guruh'
        verbose_name_plural = 'Guruhlar'

    def __str__(self):
        return self.nomi


class Talaba(models.Model):
    """Talabalar"""
    HOLAT_TURLARI = (
        ('aktiv', 'Aktiv'),
        ('demo', 'Demo'),
        ('muzlatilgan', 'Muzlatilgan'),
        ('barchasi', 'Barchasi'),
    )

    ism = models.CharField(max_length=100)
    familiya = models.CharField(max_length=100)
    telefon = models.CharField(max_length=20)
    holat = models.CharField(max_length=20, choices=HOLAT_TURLARI, default='aktiv')
    guruh = models.ForeignKey(
        Guruh,
        on_delete=models.SET_NULL,
        null=True,
        related_name='talabalar'
    )
    qoshilgan_sana = models.DateField(auto_now_add=True)
    tark_etgan_sana = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'talaba'
        verbose_name = 'Talaba'
        verbose_name_plural = 'Talabalar'

    def __str__(self):
        return f"{self.ism} {self.familiya}"


class Dars(models.Model):
    """Darslar"""
    guruh = models.ForeignKey(
        Guruh,
        on_delete=models.CASCADE,
        related_name='darslar'
    )
    mavzu = models.CharField(max_length=200)
    sana = models.DateField()
    boshlanish_vaqti = models.TimeField()
    tugash_vaqti = models.TimeField()
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dars'
        verbose_name = 'Dars'
        verbose_name_plural = 'Darslar'
        ordering = ['-sana', '-boshlanish_vaqti']

    def __str__(self):
        return f"{self.guruh.nomi} - {self.mavzu} ({self.sana})"


class Davomat(models.Model):
    """Davomat (kelgan/kelmagan)"""
    DAVOMAT_TURLARI = (
        ('kelgan', 'Kelgan'),
        ('kelmagan', 'Kelmagan'),
        ('kechikkan', 'Kechikkan'),
        ('sababli', 'Sababli'),
    )

    talaba = models.ForeignKey(
        Talaba,
        on_delete=models.CASCADE,
        related_name='davomatlar'
    )
    dars = models.ForeignKey(
        Dars,
        on_delete=models.CASCADE,
        related_name='davomatlar'
    )
    holat = models.CharField(max_length=20, choices=DAVOMAT_TURLARI)
    izoh = models.TextField(blank=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'davomat'
        verbose_name = 'Davomat'
        verbose_name_plural = 'Davomatlar'
        unique_together = ['talaba', 'dars']  # Bitta darsda talaba faqat 1 marta

    def __str__(self):
        return f"{self.talaba} - {self.dars.sana} - {self.holat}"


class TarkEtganTalaba(models.Model):
    """Guruhni tark etgan talabalar"""
    TARK_SABABLARI = (
        ('moliyaviy', 'Moliyaviy'),
        ('kochib_ketdi', "Ko'chib ketdi"),
        ('sifat_qoniqqirmadi', 'Sifat qoniqtirmadi'),
        ('vaqt_yoq', 'Vaqt yo\'q'),
        ('boshqa', 'Boshqa'),
    )

    talaba = models.ForeignKey(
        Talaba,
        on_delete=models.CASCADE,
        related_name='tark_tarixi'
    )
    guruh = models.ForeignKey(
        Guruh,
        on_delete=models.SET_NULL,
        null=True,
        related_name='tark_etganlar'
    )
    sabab = models.CharField(max_length=50, choices=TARK_SABABLARI)
    tark_sana = models.DateField()
    izoh = models.TextField(blank=True)
    yaratilgan = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tark_etgan_talaba'
        verbose_name = 'Tark etgan talaba'
        verbose_name_plural = 'Tark etgan talabalar'

    def __str__(self):
        return f"{self.talaba} - {self.tark_sana}"





# models.py
from django.db import models

# Tark etgan talabalar
class LeftStudent(models.Model):
    ism = models.CharField("Ism", max_length=255, db_index=True)
    telefon = models.CharField("Telefon", max_length=20, db_index=True)
    kurs = models.CharField("Kurs", max_length=100, db_index=True)
    oqituvchi = models.CharField("O‘qituvchi", max_length=255, db_index=True)
    tark_etgan_sana = models.DateField("Tark etgan sana", db_index=True)
    sabab = models.CharField("Sabab", max_length=100, db_index=True)

    def __str__(self):
        return f"{self.ism} - {self.kurs}"

    class Meta:
        ordering = ['-tark_etgan_sana']

# Qo‘ng‘iroqlar jurnali
class CallLog(models.Model):
    turi = models.CharField("Turi", max_length=50)  # Chiquvchi / Kiruvchi
    audio = models.FileField("Audio", upload_to='calls/', blank=True, null=True)
    vaqt = models.DateTimeField("Vaqt",auto_now_add=True,blank=True, null=True)
    kim = models.CharField("Kim", max_length=255)
    kimga = models.CharField("Kimga", max_length=255)
    shlyuz = models.CharField("Shlyuz", max_length=50, blank=True)
    qongiroq = models.CharField("Qo‘ng‘iroq", max_length=50, blank=True)
    davomiyligi = models.CharField("Davomiyligi", max_length=50, blank=True)
    natija = models.CharField("Natija", max_length=100)

    def __str__(self):
        return f"{self.turi} - {self.kimga}"



# SMS jurnali
class SMSLog(models.Model):
    sana = models.DateField("Sana", db_index=True)
    matn = models.TextField("Matn")
    holati = models.CharField("Holati", max_length=50)

    class Meta:
        ordering = ['-sana']

# Workly sozlamalari
class WorklySettings(models.Model):
    client_id = models.CharField("Workly client id", max_length=255, blank=True)
    secret = models.CharField("Workly secret", max_length=255, blank=True)
    username = models.CharField("Workly username", max_length=255, blank=True)
    password = models.CharField("Workly password", max_length=255, blank=True)

    def __str__(self):
        return "Workly sozlamalari"