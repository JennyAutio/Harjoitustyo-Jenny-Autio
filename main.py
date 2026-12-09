import network
import time
import socket
import machine
from machine import Pin, PWM
from time import sleep
import dht

# Kutsutaan liikkumisen funktioita focar.py tiedostosta
from focar import eteen
from focar import vasen
from focar import oikea
from focar import peruuta
from focar import lopeta

# Luodaan led olio
led=Pin("LED", Pin.OUT)

from umqtt.simple import MQTTClient

# Yhdistetään Iphonen tukiasemaan
SSID = "iPhone (Jenny)"
PASSWORD = "11221122"

# SSID = "Slop"
# PASSWORD = "Gh76KJLx97"

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

while not wlan.isconnected():
    print("Yhdistetään verkkoon...")
    print()
    sleep(2)

ip = wlan.ifconfig()[0]
print("IP osoite:",ip)

# Tehdään picosta HTTP palvelin
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)

print("HTTP palvelin toimii")

    
# Tehdään silmukka, jossa nettisivulla olevia nappeja painamalla voi ohjata autoa

# send info -nappia painamalla FoCarin DHT22 sensori mittaa lämpötilan & kosteuden ja julkaisee niistä MQTT viestin

while True:
    conn, addr = server.accept()
    request = conn.recv(1024).decode()

# Luodaan nettisivun rakenne
    html = """
<html>
 <body>
  <h1>Pico W</h1>
   <p>IP address: """ + ip + """</p>
     <p><a href="/drive/forward"><button>drive forward</button></a></p>
     <p><a href="/turn/right"><button>turn right</button></a></p>
     <p><a href="/turn/left"><button>turn left</button></a></p>
     <p><a href="/back/up"><button>back up</button></a></p>
     <p><a href="/stop"><button>stop</button></a></p>
     <p><a href="/send/info"><button>send info</button></a></p>
  </body>
</html>
"""
    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)

    # Focarin liikkuminen

    # Nopeudet: 
    n100=65534
    n75=49150
    n50=32767
    n25=16384
    n=0

    if "GET /drive/forward" in request:
        eteen(n50,0.5)
    elif "GET /turn/right" in request:
        oikea(n25,n75,0.5)
    elif "GET /turn/left" in request:
        vasen(n75,n25,0.5)
    elif "GET /back/up" in request:
        peruuta(n50,0.5)
    elif "GET /send/info" in request:

        client=MQTTClient(b"picow","iot.research.hamk.fi",keepalive=60)
        client.connect()

        sensor = dht.DHT22(machine.Pin(16))
        sensor.measure()
        temperatureA = sensor.temperature()
        humidityB = sensor.humidity()

        client.publish(b"HAMK/Fo/DHT22/1022073/lampotila", str(temperatureA))
        client.publish(b"HAMK/Fo/DHT22/1022073/kosteus", str(humidityB))


        print("lämpötila:",temperatureA,"kosteus:",humidityB,"MQTT-viesti lähetetty.")

    elif "GET /stop" in request:
        lopeta()



    conn.close()
