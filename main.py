from fastapi import FastAPI, HTTPException
import sqlite3
from pydantic import BaseModel

app = FastAPI()

class Appointment(BaseModel):
    patient_name: str
    doctor_name: str
    appointment_date: str
    status: str

# Initialize SQLite database
conn = sqlite3.connect("appointments.db")
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS appointments (id INTEGER PRIMARY KEY, patient_name TEXT, doctor_name TEXT, appointment_date TEXT, status TEXT)")
conn.commit()

@app.get("/api/health")
async def health():
    return {"status": "OK"}

@app.get("/appointments")
async def get_appointments():
    cursor.execute("SELECT * FROM appointments")
    rows = cursor.fetchall()
    return [{"id": row[0], "patient_name": row[1], "doctor_name": row[2], "appointment_date": row[3], "status": row[4]} for row in rows]

@app.post("/appointments")
async def create_appointment(appointment: Appointment):
    cursor.execute("INSERT INTO appointments (patient_name, doctor_name, appointment_date, status) VALUES (?, ?, ?, ?)",
                  (appointment.patient_name, appointment.doctor_name, appointment.appointment_date, appointment.status))
    conn.commit()
    return {"message": "Appointment created"}

@app.put("/appointments/{id}")
async def update_appointment(id: int, appointment: Appointment):
    cursor.execute("UPDATE appointments SET patient_name = ?, doctor_name = ?, appointment_date = ?, status = ? WHERE id = ?",
                  (appointment.patient_name, appointment.doctor_name, appointment.appointment_date, appointment.status, id))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Appointment not found")
    conn.commit()
    return {"message": "Appointment updated"}

@app.delete("/appointments/{id}")
async def delete_appointment(id: int):
    cursor.execute("DELETE FROM appointments WHERE id = ?", (id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Appointment not found")
    conn.commit()
    return {"message": "Appointment deleted"}
