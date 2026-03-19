import time
import random
import requests
import os
import bs4 as bs
import re
from dotenv import load_dotenv
from supabase import create_client
from datetime import datetime

load_dotenv()

supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")
supabase = create_client(supabase_url, supabase_key)

def scrape_web(nro_sorteo, response):
    resultados = []
    pozo_extra = []
    categorias = {
        "Tradicional": 1,
        "La segunda": 2,
        "Revancha": 3,
        "Siempre sale": 4,
        "Pozo extra": 5
    }

    soup = bs.BeautifulSoup(response.text, 'html.parser')

    titulos = soup.find_all("h3", class_="verdeyblanco")
    numeros = soup.find_all("p", class_="numeros")

    for i in range(len(titulos)-1):
        titulo = titulos[i].getText().strip().capitalize()
        if titulo == "Sorteo tradicional":
            titulo = "Tradicional"
        elif titulo == "La segunda del quini":
            titulo = "La segunda"
        elif titulo == "Sorteo revancha":
            titulo = "Revancha"
        elif titulo == "Quini que siempre sale":
            titulo = "Siempre sale"
        numeros_sorteados = numeros[i].getText().strip().split(" - ")
        if titulo != "Siempre sale":
            pozo_extra += numeros_sorteados
        if i == (len(titulos) - 2):
            pozo_extra = [x for x in pozo_extra]
        resultados.append({
            "modalidad":categorias[titulo],
            "numeros": numeros_sorteados
        })

    pozo_extra = list(set(pozo_extra))
    pozo_extra.sort(key=int)

    resultados.append({
        "modalidad": 5,
        "numeros": pozo_extra
    })
    
    return resultados

def scrape_arch():
    flag = 0
    resultados = []
    pozo_extra = []
    with open('data-Quini6-ARGENTINA.txt', mode='r', encoding='utf-8') as data_file:
        for linea in data_file:
            if linea.strip().split(",")[0] == "26/12/2019":
                numeros_sorteados = linea.strip().split(",")[1:]
                if flag == 0:
                    resultados.append({
                        "modalidad": 1,
                        "numeros": numeros_sorteados
                    })
                    pozo_extra += numeros_sorteados
                    flag += 1
                elif flag == 1:
                    resultados.append({
                        "modalidad": 2,
                        "numeros": numeros_sorteados
                    })
                    pozo_extra += numeros_sorteados
                    flag += 1
                elif flag == 2:
                    resultados.append({
                        "modalidad": 3,
                        "numeros": numeros_sorteados
                    })
                    pozo_extra += numeros_sorteados
                    flag += 1
                elif flag == 3:
                    resultados.append({
                        "modalidad": 4,
                        "numeros": numeros_sorteados
                    })
        
        pozo_extra = list(set(pozo_extra))
        pozo_extra.sort(key=int)
        resultados.append({
            "modalidad": 5, 
            "numeros": pozo_extra
        })
        return resultados

def get_data():
    resultados = []
    ult_sorteo = 3356
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    fechas = open("fechas_sorteos.txt", "r", encoding="utf-8")

    for fecha in fechas:
        fecha = fecha.strip()
        ult_sorteo -= 1
        url = f"https://www.quini-6-resultados.com.ar/quini6/sorteo-{ult_sorteo}-del-dia-{fecha}.htm"
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                resultados = scrape_web(ult_sorteo, response)

                for resultado in resultados:
                     supabase.table("resultados_modalidad").upsert({
                          "nro_sorteo": ult_sorteo,
                          "id_modalidad": resultado["modalidad"],
                          "numeros": resultado["numeros"]
                     }).execute()

            elif response.status_code == 404:
                print(f"No encontrado sorteo {ult_sorteo} día {fecha}")
            
            # Pausa aleatoria para evitar bloqueos
            time.sleep(random.uniform(2, 4))

        except Exception as e:
            print(f"Error en sorteo {ult_sorteo}: {e}")
            time.sleep(5)
        
        if fecha == "26-12-2019":
                resultados = scrape_arch()
                for resultado in resultados:
                     supabase.table("resultados_modalidad").upsert({
                          "nro_sorteo": ult_sorteo,
                          "id_modalidad": resultado["modalidad"],
                          "numeros": resultado["numeros"]
                     }).execute()
    
    fechas.close()

def get_data_manual(nro_sorteo, fecha):
    url = f"https://www.quini-6-resultados.com.ar/quini6/sorteo-{nro_sorteo}-del-dia-{fecha}.htm"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
                resultados = scrape_web(nro_sorteo, response)

                for resultado in resultados:
                     supabase.table("resultados_modalidad").upsert({
                          "nro_sorteo": nro_sorteo,
                          "id_modalidad": resultado["modalidad"],
                          "numeros": resultado["numeros"]
                     }).execute()

        elif response.status_code == 404:
            print(f"No encontrado sorteo {nro_sorteo} día {fecha}")
        
        # Pausa aleatoria para evitar bloqueos
        time.sleep(random.uniform(2, 4))

    except Exception as e:
        print(f"Error en sorteo {nro_sorteo}: {e}")
        time.sleep(5)

def poblar_tabla_sorteos():
    ult_sorteo = 3356
    fechas = open("fechas_sorteos.txt", "r", encoding="utf-8")
    for fecha in fechas:
        fecha = fecha.strip()
        fecha_iso = datetime.strptime(fecha, "%d-%m-%Y").strftime("%Y-%m-%d")
        ult_sorteo -= 1

        try:
            response = supabase.table("sorteos").upsert({
                    "nro_sorteo": ult_sorteo,
                    "fecha": fecha_iso
                }).execute()
            
            print(response.data)
        
        except Exception as e:
            print(f"Error al insertar sorteo {ult_sorteo} día {fecha}: {e}")

    fechas.close()
    print("Tabla sorteos poblada")

def ultimo_sorteo():
    resultados = []
    pozo_extra = []
    categorias = {
        "Tradicional": 1,
        "La segunda": 2,
        "Revancha": 3,
        "Siempre sale": 4,
        "Pozo extra": 5
    }
    url = "https://www.quini-6-resultados.com.ar/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0",
        "Referer": "https://www.google.com.ar/"
    }
    session = requests.Session()
    try:
        response = session.get(url, headers=headers, timeout=20)
        response.raise_for_status()

    except requests.RequestException as e:
        print(f"Error fetching the webpage: {e}")
        return {}
    
    soup = bs.BeautifulSoup(response.text, 'html.parser')

    parrafo_fecha = soup.find("p", class_="lead").getText()
    regex_fecha = r"\d{2}/\d{2}/\d{4}"
    fecha = re.search(regex_fecha, parrafo_fecha).group()
    fecha_iso = datetime.strptime(fecha, "%d/%m/%Y").strftime("%Y-%m-%d")

    regex_nro_sorteo = r"Nro\. Sorteo:\s*(\d+)"
    nro_sorteo = re.search(regex_nro_sorteo, parrafo_fecha).group(1)

    tabla = soup.find("table", class_="table text-center")
    titulos = tabla.find_all("span", class_="sorteo")
    numeros = tabla.find_all("td", class_="nro")

    for i in range(len(titulos)):
        titulo = titulos[i].getText().capitalize()
        numeros_sorteados = numeros[i].getText().split(" - ")
        if titulo != "Siempre sale":
            pozo_extra += numeros_sorteados
        if i == (len(titulos) - 1):
            pozo_extra = [x for x in pozo_extra]
        resultados.append({
            "titulo":titulo,
            "numeros": numeros_sorteados
        })

    pozo_extra = list(set(pozo_extra))
    pozo_extra.sort(key=int)

    resultados.append({
        "titulo": "Pozo extra",
        "numeros": pozo_extra
    })

    try:
        supabase.table("sorteos").upsert({
            "nro_sorteo": nro_sorteo,
            "fecha": fecha_iso
        }).execute()

    except Exception as e:
        print(f"Error al insertar sorteo {nro_sorteo} día {fecha}: {e}")
    
    for resultado in resultados:
        try:
            supabase.table("resultados_modalidad").upsert({
                "nro_sorteo": nro_sorteo,
                "id_modalidad": categorias[resultado["titulo"]],
                "numeros": resultado["numeros"]
            }).execute()
        except Exception as e:
            print(f"Error al insertar resultado sorteo {nro_sorteo} modalidad {resultado['titulo']}: {e}")


if __name__ == "__main__":
    ultimo_sorteo()