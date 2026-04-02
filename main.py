import random
import time
import os
import mysql.connector
from mysql.connector import Error
import urllib.request
import json
import datetime

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "root")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "qwer1234")
DB_NAME = os.environ.get("DB_NAME", "jihodb")
N8N_WEBHOOK = os.environ.get("N8N_WEBHOOK", "http://n8n:5678/webhook/temp-alert")
TEMP_THRESHOLD_HIGH = 50.0
TEMP_THRESHOLD_LOW = -5.0


def connect_db():
    while True:
        try:
            conn = mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME
            )
            if conn.is_connected():
                print("MySQL 연결 성공")
                return conn
        except Error as e:
            print(f"연결 실패, 재시도 중... ({e})")
            time.sleep(3)


def insert_temp(conn, cursor, temp_value):
    cursor.execute("INSERT INTO sensor (temp) VALUES (%s)", (temp_value,))
    conn.commit()
    print(f"저장된 temp 값: {temp_value:.2f}")


def send_alert(temp_value):
    try:
        payload = json.dumps({
            "temp": temp_value,
            "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }).encode("utf-8")
        req = urllib.request.Request(
            N8N_WEBHOOK,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        urllib.request.urlopen(req, timeout=5)
        print(f"경고 전송 완료: {temp_value:.2f}°C")
    except Exception as e:
        print(f"경고 전송 실패: {e}")


def main():
    conn = connect_db()
    cursor = conn.cursor()

    while True:
        try:
            temp = round(random.uniform(-10.0, 100.0), 2)
            insert_temp(conn, cursor, temp)
            if temp > TEMP_THRESHOLD_HIGH or temp < TEMP_THRESHOLD_LOW:
                send_alert(temp)
            time.sleep(5)
        except Error as e:
            print(f"DB 오류 발생, 재연결 시도... ({e})")
            conn = connect_db()
            cursor = conn.cursor()


if __name__ == "__main__":
    main()
