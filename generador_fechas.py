from datetime import datetime, timedelta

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

fechas = generar_fechas_sorteos("15-03-2026", 172)

fechas_arch = set()

with open('D:/Proyectos/quini6-data-collector/data-Quini6-ARGENTINA.txt', mode='r', encoding='utf-8') as file:
    for line in file:
        fecha = line.split(',')[0].strip().replace('/', "-")
        fechas_arch.add(fecha)

fechas_arch = sorted(fechas_arch, key= lambda x: datetime.strptime(x, "%d-%m-%Y"), reverse=True)
fechas.pop()
fechas += fechas_arch

with open('fechas_sorteos.txt', mode='w', encoding='utf-8') as file:
    for fecha in fechas:
        if fecha in ["21-12-2022"]:
            continue
        elif fecha == "01-01-2023":
            fecha = "02-01-2023"
        elif fecha == "25-12-2022":
            fecha = "26-12-2022"
        file.write(fecha + '\n')