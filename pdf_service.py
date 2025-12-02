from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def generate_ticket_pdf(filename, passenger_name, train, route, date, seat, price):
    c = canvas.Canvas(filename, pagesize=A4)

    # Рисуем рамку
    c.setLineWidth(2)
    c.rect(50, 600, 500, 200)

    # Заголовки
    c.setFont("Helvetica-Bold", 20)
    c.drawString(70, 750, "ELECTRONIC TICKET / BILET")

    c.setFont("Helvetica", 12)
    c.drawString(70, 720, f"Passenger: {passenger_name}")
    c.drawString(70, 700, f"Train: {train}")
    c.drawString(70, 680, f"Route: {route}")
    c.drawString(70, 660, f"Date: {date}")

    c.setFont("Helvetica-Bold", 14)
    c.drawString(300, 680, f"Seat: {seat}")
    c.drawString(300, 660, f"Price: {price} KZT")

    c.drawString(70, 620, "Have a nice trip!")

    c.save()