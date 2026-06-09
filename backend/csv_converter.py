import csv
import io
from models import ScrapeRequest

def convert_to_csv(data: list[dict], params: ScrapeRequest) -> str:
    """
    Mengkonversi list of dict menjadi string CSV.
    Menambahkan metadata header di baris pertama.
    """
    if not data:
        return ""

    output = io.StringIO()

    # Baris metadata (opsional, namun sangat berguna)
    output.write(f"# Sumber: bi.go.id/hargapangan\n")
    output.write(f"# Komoditas: {params.komoditas} | Pasar: {params.jenis_pasar} | ")
    output.write(f"Provinsi: {params.provinsi} | Tanggal: {params.tanggal}\n")

    # Tulis data menggunakan csv.DictWriter
    fieldnames = list(data[0].keys())
    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames,
        lineterminator='\n',
        quoting=csv.QUOTE_MINIMAL
    )

    writer.writeheader()
    writer.writerows(data)

    csv_content = output.getvalue()
    output.close()

    return csv_content
