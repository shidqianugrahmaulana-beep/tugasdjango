from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Siswa
from django.db import connection
from django.http import HttpResponse
from django.utils.html import escape

def dictfetchall(cursor):
    """Mengubah semua hasil query menjadi dictionary."""
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]

def dictfetchone(cursor):
    """Mengubah satu hasil query menjadi dictionary."""
    columns = [col[0] for col in cursor.description]
    row = cursor.fetchone()

    if row is None:
        return None

    return dict(zip(columns, row))

def siswa_list(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT * FROM siswa
            ORDER BY id DESC
        """)
        data_siswa = dictfetchall(cursor)

    # passing data dari view ke template
    search_text = "daftar orang ganteng" 

    return render(request, 'list.html', {
        'keyword': search_text,
        'data': data_siswa
    })

def siswa_detail(request, id):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT * FROM siswa
            WHERE id = %s
            """,
            [id]
        )
        siswa = dictfetchone(cursor)    

    return render(request, 'detail.html', {
        'siswa': siswa,
    })

def siswa_create(request):
    # cek request yg masuk, klo dia POST (submit)
    if request.method == 'POST':     
        # debug post data
        print("debug POST req:", request.POST.dict())

        # kumpulkan data dari request post
        nama = request.POST.get('nama', '').strip()
        umur = request.POST.get('umur', '').strip()

        # eksekusi query insert ke tabel siswa
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO siswa (nama, umur)
                VALUES (%s, %s)
                """,
                [nama, umur]
            )

        # klo berhasil maka redirect ke siswa list
        return redirect('siswa_list')

    # klo gk submit (GET)
    return render(request, 'form.html')

def siswa_update(request, id):
    # Ambil data lama dulu (untuk GET dan validasi)
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT * FROM siswa
            WHERE id = %s
        """, [id])
        siswa = dictfetchone(cursor)

    if not siswa:
        messages.error(request, 'Data siswa tidak ditemukan.')
        return redirect('siswa_list')

    if request.method == 'POST':
        nama = request.POST.get('nama', '').strip()
        umur = request.POST.get('umur', '').strip()
        tgl_lahir = request.POST.get('tgl_lahir', '').strip()  # samakan dengan kolom di DB
        status_hadir_raw = request.POST.get('status_hadir', '').strip()
        nilai_akhir = request.POST.get('nilai_akhir', '').strip()

        status_hadir = True if status_hadir_raw.lower() == 'hadir' else False

        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE siswa 
                SET nama = %s,
                    umur = %s,
                    tgl_lahir = %s,
                    status_hadir = %s,
                    nilai_akhir = %s
                WHERE id = %s
            """, [nama, umur, tgl_lahir, status_hadir, nilai_akhir, id])

        messages.success(request, 'Data siswa berhasil diubah.')
        return redirect('siswa_list')

    # GET: tampilkan form dengan data lama
    # Antum bisa pakai template form yang sama dengan create,
    # tapi isi value‑nya dari "siswa"
    return render(request, '.html', {
        'siswa': siswa,   # di template cek apakah ada 'siswa'
        'is_edit': True,  # optional: untuk bedakan judul tombol
    })

def buang_siswa(request, id):
    if request.method == 'POST':
        # Lakukan penghapusan
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM siswa WHERE id = %s", [id])
        messages.success(request, 'Data siswa berhasil dihapus.')
        return redirect('siswa_list')
    else:
        # Ambil data siswa dari database
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM siswa WHERE id = %s", [id])
            siswa = dictfetchone(cursor)
        if not siswa:
            messages.error(request, 'Data siswa tidak ditemukan.')
            return redirect('siswa_list')
        # Render halaman konfirmasi
        return render(request, 'buang.html', {'siswa': siswa})