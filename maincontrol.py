import network
import time
from machine import Pin
from machine import SoftI2C
from lcd1602 import LCD1602
from umqtt.simple import MQTTClient

# =========================
# WIFI CONFIG
# =========================
SSID = "Hoang Anh"
PASSWORD = "88888888"

# =========================
# MQTT CONFIG
# =========================
BROKER = "192.168.1.41"
TOPIC = b"esp32/control"

# =========================
# LCD SETUP
# =========================
i2c = SoftI2C(
    scl=Pin(22),
    sda=Pin(21),
    freq=10000
)

lcd = LCD1602(i2c, 0x27)

lcd.clear()

lcd.putstr("SMART SYSTEM", 1)
lcd.putstr("WAITING...", 2)

# =========================
# GPIO SETUP
# =========================

# LEDs
led1 = Pin(25, Pin.OUT)
led2 = Pin(18, Pin.OUT)
led3 = Pin(19, Pin.OUT)

# Error LED
error_led = Pin(26, Pin.OUT)

# Buttons
btn1 = Pin(32, Pin.IN, Pin.PULL_UP)
btn2 = Pin(33, Pin.IN, Pin.PULL_UP)
btn3 = Pin(27, Pin.IN, Pin.PULL_UP)

# Fan
fan = Pin(23, Pin.OUT)

# Buzzer
buzzer = Pin(14, Pin.OUT)

# =========================
# BUZZER FUNCTION
# =========================
def beep(duration=0.15):

    buzzer.on()

    time.sleep(duration)

    buzzer.off()

# =========================
# RESET OUTPUTS
# =========================
def reset_outputs():

    led1.off()
    led2.off()
    led3.off()

    fan.off()

# =========================
# ERROR HANDLER
# =========================
def system_error(message):

    print("ERROR:", message)

    # Turn on error LED
    error_led.on()

    # Turn off all outputs
    reset_outputs()

    # Buzzer alert
    for i in range(3):

        buzzer.on()
        time.sleep(0.15)

        buzzer.off()
        time.sleep(0.15)

    # LCD display
    lcd.clear()

    lcd.putstr("SYSTEM ERROR", 1)
    lcd.putstr(message, 2)

# =========================
# WIFI CONNECT
# =========================
wifi = network.WLAN(network.STA_IF)

wifi.active(True)

wifi.connect(SSID, PASSWORD)

print("Connecting to WiFi...")

timeout = 0

while not wifi.isconnected():

    time.sleep(1)

    timeout += 1

    print("Connecting...")

    if timeout > 10:

        system_error("WIFI FAIL")

        break

if wifi.isconnected():
    error_led.off()
    print("WiFi Connected")
    print(wifi.ifconfig())

    lcd.clear()

    lcd.putstr("WIFI CONNECTED", 1)
    lcd.putstr("SYSTEM READY", 2)

# =========================
# MQTT CALLBACK
# =========================
def callback(topic, msg):

    # Clear error LED
    error_led.off()

    command = msg.decode()

    print("Received:", command)

    # =====================
    # LED 1
    # =====================
    if command == "LED1_ON":

        reset_outputs()

        led1.on()

        lcd.clear()

        lcd.putstr("LED1 STATUS", 1)
        lcd.putstr("LED1 ON", 2)

        beep()

    # =====================
    # LED 2
    # =====================
    elif command == "LED2_ON":

        reset_outputs()

        led2.on()

        lcd.clear()

        lcd.putstr("LED2 STATUS", 1)
        lcd.putstr("LED2 ON", 2)

        beep()

    # =====================
    # LED 3
    # =====================
    elif command == "LED3_ON":

        reset_outputs()

        led3.on()

        lcd.clear()

        lcd.putstr("LED3 STATUS", 1)
        lcd.putstr("LED3 ON", 2)

        beep()

    # =====================
    # FAN
    # =====================
    elif command == "FAN_ON":

        reset_outputs()

        fan.on()

        lcd.clear()

        lcd.putstr("FAN STATUS", 1)
        lcd.putstr("FAN ON", 2)

        beep()

    # =====================
    # ALL OFF
    # =====================
    elif command == "ALL_OFF":

        reset_outputs()

        lcd.clear()

        lcd.putstr("SYSTEM STATUS", 1)
        lcd.putstr("ALL OFF", 2)

    # =====================
    # INVALID COMMAND
    # =====================
    else:

        system_error("BAD COMMAND")

# =========================
# MQTT CONNECT
# =========================
client = MQTTClient("ESP32_CLIENT", BROKER)

client.set_callback(callback)

try:

    client.connect()

    client.subscribe(TOPIC)
    error_led.off()

    print("MQTT Connected")

    lcd.clear()

    lcd.putstr("MQTT CONNECTED", 1)
    lcd.putstr("WAITING COMMAND", 2)

except:

    system_error("MQTT FAIL")
    
    
led1_state = False
led2_state = False
led3_state = False

# =========================
# MAIN LOOP
# =========================
while True:

    # =========================
    # BUTTON 1
    # =========================
    if btn1.value() == 0:

        led1_state = not led1_state

        led1.value(led1_state)

        lcd.clear()
        lcd.putstr("BUTTON 1", 1)

        if led1_state:
            lcd.putstr("LED1 ON", 2)
            beep()
        else:
            lcd.putstr("LED1 OFF", 2)


        time.sleep(0.3)

    # =========================
    # BUTTON 2
    # =========================
    if btn2.value() == 0:

        led2_state = not led2_state

        led2.value(led2_state)

        lcd.clear()

        lcd.putstr("BUTTON 2", 1)

        if led2_state:
            lcd.putstr("LED2 ON", 2)
            beep()
        else:
            lcd.putstr("LED2 OFF", 2)

        
        time.sleep(0.3)

    # =========================
    # BUTTON 3
    # =========================
    if btn3.value() == 0:

        led3_state = not led3_state

        led3.value(led3_state)

        lcd.clear()

        lcd.putstr("BUTTON 3", 1)

        if led3_state:
            lcd.putstr("LED3 ON", 2)
            beep()
        else:
            lcd.putstr("LED3 OFF", 2)


        time.sleep(0.3)

    client.check_msg()

    time.sleep(0.1)


