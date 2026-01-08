"""
SimuQueue - Aplikasi Flask untuk Simulasi Antrean M/M/2
Pemodelan dan Simulasi - Tugas 2

Aplikasi web interaktif untuk menghitung dan memvisualisasikan
metrik sistem antrean dengan 2 server (M/M/2).
"""

from flask import Flask, render_template, request

from model import hitung_mm2

app = Flask(__name__)


@app.route("/")
def landing():
    """Halaman Landing dengan Hero Section dan Features Grid."""
    return render_template("landing.html")


@app.route("/simulate")
def simulate():
    """Halaman Kalkulator - Form input parameter M/M/2."""
    return render_template("index.html", error=None, arrival_time="", service_time="")


@app.route("/result", methods=["POST"])
def result():
    """
    Proses perhitungan dan tampilkan Dashboard Hasil.
    Menerima input, validasi, hitung metrik, generate data grafik.
    """
    arrival_time_raw = request.form.get("arrival_time", "").strip()
    service_time_raw = request.form.get("service_time", "").strip()

    try:
        # Konversi dan validasi input
        arrival_time = float(arrival_time_raw)
        service_time = float(service_time_raw)

        # Hitung semua metrik M/M/2
        hasil = hitung_mm2(arrival_time, service_time)

        return render_template(
            "result.html",
            hasil=hasil,
            input_arrival=arrival_time,
            input_service=service_time,
        )

    except (ValueError, TypeError) as exc:
        error_msg = str(exc) if str(exc) else "Input tidak valid. Pastikan nilai berupa angka positif."
        return render_template(
            "index.html",
            error=error_msg,
            arrival_time=arrival_time_raw,
            service_time=service_time_raw,
        )


@app.route("/theory")
def theory():
    """Halaman Teori - Penjelasan lengkap model M/M/2."""
    return render_template("theory.html")


@app.route("/about")
def about():
    """Halaman About - Profil tim pembuat."""
    return render_template("about.html")


# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 error."""
    return render_template("landing.html"), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 error."""
    return render_template("landing.html"), 500


if __name__ == "__main__":
    # Debug True untuk pengembangan lokal
    # Untuk produksi, gunakan gunicorn (lihat Procfile)
    app.run(host="0.0.0.0", port=5000, debug=True)

