# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'rahasia123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mahasiswa.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Mahasiswa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    npm = db.Column(db.String(20), unique=True, nullable=False)
    nama = db.Column(db.String(100), nullable=False)
    jenis_kelamin = db.Column(db.String(10), nullable=False)
    jurusan = db.Column(db.String(100), nullable=False)
    alamat = db.Column(db.Text, nullable=True)
    no_telepon = db.Column(db.String(15), nullable=True)
    email = db.Column(db.String(100), nullable=True)
    tanggal_daftar = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Mahasiswa {self.nama}>'

# Buat database dan tabel
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    mahasiswas = Mahasiswa.query.all()
    return render_template('index.html', mahasiswas=mahasiswas)

@app.route('/tambah', methods=['GET', 'POST'])
def tambah():
    if request.method == 'POST':
        npm = request.form['npm']
        nama = request.form['nama']
        jenis_kelamin = request.form['jenis_kelamin']
        jurusan = request.form['jurusan']
        alamat = request.form['alamat']
        no_telepon = request.form['no_telepon']
        email = request.form['email']

        # Cek apakah NPM sudah ada
        mahasiswa_exists = Mahasiswa.query.filter_by(npm=npm).first()
        if mahasiswa_exists:
            flash('NPM sudah terdaftar dalam sistem!', 'danger')
            return redirect(url_for('tambah'))

        mahasiswa_baru = Mahasiswa(
            npm=npm, 
            nama=nama, 
            jenis_kelamin=jenis_kelamin,
            jurusan=jurusan,
            alamat=alamat,
            no_telepon=no_telepon,
            email=email
        )
        db.session.add(mahasiswa_baru)
        db.session.commit()
        flash('Data mahasiswa berhasil ditambahkan!', 'success')
        return redirect(url_for('index'))
    return render_template('tambah.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    mahasiswa = Mahasiswa.query.get_or_404(id)
    if request.method == 'POST':
        mahasiswa.npm = request.form['npm']
        mahasiswa.nama = request.form['nama']
        mahasiswa.jenis_kelamin = request.form['jenis_kelamin']
        mahasiswa.jurusan = request.form['jurusan']
        mahasiswa.alamat = request.form['alamat']
        mahasiswa.no_telepon = request.form['no_telepon']
        mahasiswa.email = request.form['email']
        
        db.session.commit()
        flash('Data mahasiswa berhasil diperbarui!', 'success')
        return redirect(url_for('index'))
    return render_template('edit.html', mahasiswa=mahasiswa)

@app.route('/hapus/<int:id>')
def hapus(id):
    mahasiswa = Mahasiswa.query.get_or_404(id)
    db.session.delete(mahasiswa)
    db.session.commit()
    flash('Data mahasiswa berhasil dihapus!', 'success')
    return redirect(url_for('index'))

@app.route('/detail/<int:id>')
def detail(id):
    mahasiswa = Mahasiswa.query.get_or_404(id)
    return render_template('detail.html', mahasiswa=mahasiswa)

@app.route('/cari', methods=['GET'])
def cari():
    query = request.args.get('query', '')
    if query:
        mahasiswas = Mahasiswa.query.filter(
            (Mahasiswa.nama.contains(query)) | 
            (Mahasiswa.npm.contains(query)) |
            (Mahasiswa.jurusan.contains(query))
        ).all()
    else:
        mahasiswas = Mahasiswa.query.all()
    
    return render_template('index.html', mahasiswas=mahasiswas, query=query)
@app.context_processor
def inject_now():
    return {'now': datetime.now()}
if __name__ == '__main__':
    app.run(debug=True)