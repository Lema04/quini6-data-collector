# import bs4 as bs
import csv
import time
import random
from datetime import datetime, timedelta
import requests

def generar_fechas_sorteos(fecha_inicio, cantidad_semanas):
    fechas = []
    actual = datetime.strptime(fecha_inicio, "%d-%m-%Y")
    for _ in range(cantidad_semanas * 2):
        if actual.weekday() == 6: # Domingo
            actual -= timedelta(days=4) # a Miércoles
        else:
            actual -= timedelta(days=3) # a Domingo
        fechas.append(actual.strftime("%d-%m-%Y"))
    return fechas

def get_data():
    ult_sorteo = 3356
    fechas = generar_fechas_sorteos("15-03-2026", 1040)
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    # Creamos el archivo CSV y escribimos la cabecera
    with open('historico_quini6.csv', mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)

        for fecha in fechas:
            ult_sorteo -= 1
            url = f"https://www.quini-6-resultados.com.ar/quini6/sorteo-{ult_sorteo}-del-dia-{fecha}.htm"
            
            try:
                response = requests.get(url, headers=headers, timeout=10)
                if response.status_code == 200:
                    print(f"exito en sorteo {ult_sorteo} día {fecha}")
                    writer.writerow([fecha, url])
                
                # Pausa aleatoria para evitar bloqueos
                time.sleep(random.uniform(2, 4))

            except Exception as e:
                print(f"Error en sorteo {ult_sorteo}: {e}")
                time.sleep(5)

if __name__ == "__main__":
    get_data()