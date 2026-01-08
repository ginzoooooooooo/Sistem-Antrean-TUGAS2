"""
M/M/2 Queue Simulation Model
Pemodelan dan Simulasi - Tugas 2

Model antrean dengan 2 server (M/M/2):
- M: Kedatangan Markovian (Poisson)
- M: Pelayanan Markovian (Eksponensial)
- 2: Jumlah server
"""

import math
from typing import Dict, Any, List


def _validate_positive(value: float, field_name: str) -> None:
    """Pastikan nilai lebih dari 0, jika tidak lempar ValueError yang ramah."""
    if value <= 0:
        raise ValueError(f"{field_name} harus lebih dari 0")


def hitung_mm2(waktu_antar_kedatangan: float, waktu_pelayanan: float) -> Dict[str, Any]:
    """
    Hitung metrik lengkap antrean M/M/2.

    Args:
        waktu_antar_kedatangan: Rata-rata waktu antar kedatangan (menit).
        waktu_pelayanan: Rata-rata waktu pelayanan per server (menit).

    Returns:
        Dictionary lengkap dengan semua metrik, data grafik, dan status sistem.

    Raises:
        ValueError: Jika input tidak valid atau sistem tidak stabil (rho >= 1).
    """
    _validate_positive(waktu_antar_kedatangan, "Waktu antar kedatangan")
    _validate_positive(waktu_pelayanan, "Waktu pelayanan")

    # Jumlah server
    c = 2

    # Langkah 1: Hitung laju kedatangan (λ) dan laju pelayanan (μ)
    lambda_rate = 1 / waktu_antar_kedatangan
    mu_rate = 1 / waktu_pelayanan

    # Langkah 2: Hitung r = λ/μ
    r = lambda_rate / mu_rate

    # Langkah 3: Pemanfaatan (ρ) untuk 2 server
    rho = lambda_rate / (c * mu_rate)
    
    if rho >= 1:
        raise ValueError(f"Sistem Tidak Stabil! ρ = {rho:.4f} ≥ 1. Tingkat kedatangan terlalu tinggi.")

    # Langkah 4: Hitung P0 (Probabilitas sistem kosong)
    # P0 = 1 / [Σ(r^n/n!) untuk n=0..c-1 + (r^c/c!) * (1/(1-ρ))]
    sum_part = sum((r ** n) / math.factorial(n) for n in range(c))
    second_part = ((r ** c) / math.factorial(c)) * (1 / (1 - rho))
    P0 = 1 / (sum_part + second_part)

    # Langkah 5: Hitung Lq (Rata-rata pelanggan dalam antrean)
    # Lq = (P0 * r^c * ρ) / (c! * (1-ρ)^2)
    Lq = (P0 * (r ** c) * rho) / (math.factorial(c) * ((1 - rho) ** 2))

    # Langkah 6: Hitung L (Rata-rata pelanggan dalam sistem)
    # L = Lq + r
    L = Lq + r

    # Langkah 7: Hitung Wq (Rata-rata waktu tunggu dalam antrean)
    # Wq = Lq / λ
    Wq = Lq / lambda_rate

    # Langkah 8: Hitung W (Rata-rata waktu dalam sistem)
    # W = Wq + 1/μ  atau  W = L / λ
    W = Wq + (1 / mu_rate)

    # Langkah 9: Hitung Pw (Probabilitas harus menunggu)
    # Pw = (r^c / c!) * (1/(1-ρ)) * P0
    Pw = ((r ** c) / math.factorial(c)) * (1 / (1 - rho)) * P0

    # Hitung data probabilitas untuk grafik (P_n untuk n=0..10)
    chart_data = probabilitas_pn(lambda_rate, mu_rate, c=2, n_max=10)

    # Tentukan status dan interpretasi sistem
    status_info = _get_status_interpretation(rho, Lq, Wq)

    return {
        # Input asli
        "input_arrival": waktu_antar_kedatangan,
        "input_service": waktu_pelayanan,
        
        # Parameter dasar
        "lambda": round(lambda_rate, 6),
        "mu": round(mu_rate, 6),
        "c": c,
        "r": round(r, 6),
        "rho": round(rho, 6),
        "rho_percent": round(rho * 100, 2),
        
        # Probabilitas
        "P0": round(P0, 6),
        "P0_percent": round(P0 * 100, 2),
        "Pw": round(Pw, 6),
        "Pw_percent": round(Pw * 100, 2),
        
        # Metrik kinerja
        "Lq": round(Lq, 6),
        "L": round(L, 6),
        "Wq": round(Wq, 6),
        "W": round(W, 6),
        
        # Data untuk Chart.js
        "chart_labels": chart_data["labels"],
        "chart_values": [round(v * 100, 4) for v in chart_data["values"]],  # Dalam persen
        
        # Status sistem
        "status": "Stabil" if rho < 1 else "Tidak Stabil",
        "status_class": _get_status_class(rho),
        "interpretation": status_info,
    }


def _p0_mmc(lambda_rate: float, mu_rate: float, c: int) -> float:
    """Hitung P0 untuk M/M/c; asumsi rho < 1."""
    rho = lambda_rate / (c * mu_rate)
    if rho >= 1:
        raise ValueError("Sistem Overload/Tidak Stabil (ρ ≥ 1)")

    r = lambda_rate / mu_rate
    sum_terms = sum((r ** k) / math.factorial(k) for k in range(c))
    last_term = (r ** c) / (math.factorial(c) * (1 - rho))
    return 1 / (sum_terms + last_term)


def probabilitas_pn(lambda_rate: float, mu_rate: float, c: int = 2, n_max: int = 10) -> Dict[str, List]:
    """
    Hitung distribusi probabilitas jumlah pelanggan (P_n) untuk n=0..n_max pada sistem M/M/c.
    """
    _validate_positive(lambda_rate, "Lambda")
    _validate_positive(mu_rate, "Mu")
    if n_max < 0:
        raise ValueError("n_max harus >= 0")

    p0 = _p0_mmc(lambda_rate, mu_rate, c)
    probs = []
    r = lambda_rate / mu_rate

    for n in range(n_max + 1):
        if n < c:
            pn = ((r ** n) / math.factorial(n)) * p0
        else:
            pn = ((r ** n) / (math.factorial(c) * (c ** (n - c)))) * p0
        probs.append(round(pn, 6))

    return {
        "labels": list(range(n_max + 1)),
        "values": probs,
    }


def _get_status_class(rho: float) -> str:
    """Mengembalikan CSS class berdasarkan tingkat utilisasi."""
    if rho < 0.5:
        return "excellent"
    elif rho < 0.7:
        return "good"
    elif rho < 0.85:
        return "warning"
    else:
        return "critical"


def _get_status_interpretation(rho: float, Lq: float, Wq: float) -> Dict[str, str]:
    """Memberikan interpretasi hasil berdasarkan nilai metrik."""
    
    # Interpretasi utilisasi
    if rho < 0.5:
        utilization = "Sistem sangat efisien dengan utilisasi rendah. Server memiliki kapasitas idle yang besar."
        util_icon = "✅"
    elif rho < 0.7:
        utilization = "Sistem beroperasi optimal. Keseimbangan baik antara utilisasi dan waktu tunggu."
        util_icon = "✅"
    elif rho < 0.85:
        utilization = "Sistem cukup sibuk. Perlu pemantauan pada jam-jam sibuk."
        util_icon = "⚠️"
    else:
        utilization = "Sistem mendekati kapasitas maksimal! Waktu tunggu akan meningkat signifikan."
        util_icon = "🔴"
    
    # Interpretasi antrean
    if Lq < 0.5:
        queue = "Antrean sangat pendek. Pelanggan hampir tidak perlu menunggu."
        queue_icon = "✅"
    elif Lq < 2:
        queue = "Antrean moderat. Waktu tunggu masih dalam batas wajar."
        queue_icon = "✅"
    elif Lq < 5:
        queue = "Antrean mulai panjang. Pertimbangkan optimasi sistem."
        queue_icon = "⚠️"
    else:
        queue = "Antrean panjang! Sangat disarankan menambah kapasitas server."
        queue_icon = "🔴"
    
    # Rekomendasi
    if rho < 0.7 and Lq < 2:
        recommendation = "Sistem berjalan baik. Tidak diperlukan tindakan segera."
    elif rho < 0.85:
        recommendation = "Pertimbangkan untuk memantau tren dan siapkan rencana ekspansi."
    else:
        recommendation = "Segera evaluasi penambahan server atau optimasi proses pelayanan."
    
    return {
        "utilization": utilization,
        "util_icon": util_icon,
        "queue": queue,
        "queue_icon": queue_icon,
        "recommendation": recommendation,
    }


# --- TEST AREA ---
if __name__ == "__main__":
    try:
        # Contoh: Kedatangan setiap 4 menit, Pelayanan 3 menit per server
        data = hitung_mm2(4, 3)
        print("=" * 60)
        print("HASIL SIMULASI M/M/2")
        print("=" * 60)
        print(f"λ (Lambda)     = {data['lambda']} pelanggan/menit")
        print(f"μ (Mu)         = {data['mu']} pelanggan/menit/server")
        print(f"r = λ/μ        = {data['r']}")
        print(f"ρ = λ/(c·μ)    = {data['rho']} ({data['rho_percent']}%)")
        print("-" * 60)
        print(f"P0             = {data['P0']} ({data['P0_percent']}%)")
        print(f"Pw             = {data['Pw']} ({data['Pw_percent']}%)")
        print(f"Lq             = {data['Lq']} pelanggan")
        print(f"L              = {data['L']} pelanggan")
        print(f"Wq             = {data['Wq']} menit")
        print(f"W              = {data['W']} menit")
        print("-" * 60)
        print(f"Status: {data['status']}")
        print(f"Chart Data: {data['chart_values'][:5]}...")
    except ValueError as e:
        print("Error:", e)