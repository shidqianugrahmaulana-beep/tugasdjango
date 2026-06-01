# ==========================================
# ISI FILE BARU: siswa/models.py
# ==========================================
from django.db import models

class Siswa(models.Model):
    nama = models.CharField(max_length=100)
    umur = models.IntegerField()

    def __str__(self):
        return self.nama