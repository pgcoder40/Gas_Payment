import streamlit as st
import qrcode
import io
from datetime import datetime
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle
from zoneinfo import ZoneInfo

st.set_page_config(page_title="Gas Refill Payment", page_icon="⛽", layout="centered")

def check_password():
    if "password_correct" not in st.session_state:
        st.session_state.password_correct = False
    if st.session_state.password_correct:
        return True
    
    st.title("🔐 Login Required")
    st.markdown("### Enter Password to Access Gas Refill Payment")
    password = st.text_input("Password", type="password")
    if st.button("Login", type="primary"):
        if password == "gokul123":
            st.session_state.password_correct = True
            st.rerun()
        else:
            st.error("❌ Incorrect Password")
    return False

if check_password():
    st.title("⛽ Gas Refill Payment")
    st.markdown("### Quick UPI Payment System")

    # === Input Fields ===
    col1, col2 = st.columns(2)
    with col1:
        ini_weight = st.number_input("Initial gas weight (grams)", min_value=0, value=5000, step=100)
    with col2:
        fill_kg = st.number_input("Filling gas (kg)", min_value=0.1, value=2.0, step=0.1)

    tot_kg = ini_weight + (fill_kg * 1000)
    st.info(f"**Total weight after refill:** {tot_kg:,} g ({round(tot_kg/1000, 2)} kg)")

    amt_kg = st.number_input("Rate per kg (₹)", min_value=1, value=250, step=1)
    amt_tot = round(fill_kg * amt_kg, 2)
    st.success(f"**Total Amount: ₹{amt_tot}**")

    # UPI
    st.subheader("UPI Payment")
    upi_id = st.text_input("UPI ID", value=st.secrets.get("UPI_ID", ""))
    payee_name = st.text_input("Payee Name", value=st.secrets.get("PAYEE_NAME", ""))

    # ===  REPLACED QR SECTION ===
    if st.button("Generate QR Code", type="primary", use_container_width=True):
        if upi_id and payee_name:
            upi_link = f"upi://pay?pa={upi_id}&pn={payee_name}&am={amt_tot}&cu=INR"
            qr = qrcode.make(upi_link)
            buf = io.BytesIO()
            qr.convert('RGB').save(buf, format="PNG")
            buf.seek(0)
            st.session_state['qr_buf'] = buf.getvalue()
            st.session_state['qr_generated'] = True
            st.session_state['payment_confirmed'] = False
        else:
            st.error("Enter UPI details")

    if st.session_state.get('qr_generated'):
        buf_display = io.BytesIO(st.session_state['qr_buf'])
        st.image(buf_display, caption="📲 Scan to Pay", width=300)

        dl_buf = io.BytesIO(st.session_state['qr_buf'])
        st.download_button("Download QR", dl_buf, f"gas_{fill_kg}kg_Rs{amt_tot}.png", "image/png")

        st.warning(f"⏳ Waiting for payment of **₹{amt_tot}**... Ask customer to scan and pay.")

        if not st.session_state.get('payment_confirmed'):
            if st.button("✅ Payment Received — Confirm", type="primary", use_container_width=True):
                st.session_state['payment_confirmed'] = True
                tx = {
                    "Date": datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d-%m-%Y %H:%M"),
                    "Initial (g)": ini_weight,
                    "Filled (kg)": fill_kg,
                    "Total (g)": tot_kg,
                    "Rate/kg": amt_kg,
                    "Amount": amt_tot,
                    "UPI": upi_id,
                    "Payee": payee_name
                }
                if 'transactions' not in st.session_state:
                    st.session_state.transactions = []
                st.session_state.transactions.append(tx)
                pd.DataFrame(st.session_state.transactions).to_csv("transactions.csv", index=False)
                st.session_state['qr_generated'] = False
                st.rerun()

    if st.session_state.get('payment_confirmed'):
        st.success("🎉 Payment Confirmed & Transaction Saved!")
        st.balloons()
        st.markdown(f"""
        ---
        ### 🧾 Payment Summary
        | Field | Value |
        |-------|-------|
        | 💰 Amount Paid | ₹{amt_tot} |
        | ⛽ Gas Filled | {fill_kg} kg |
        | 📅 Date & Time | {datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d-%m-%Y %H:%M")} |
        | 👤 Payee | {payee_name} |
        ---
        """)
    # === END OF REPLACED SECTION ===

    # === Transactions ===
    st.subheader("💰 Transactions")

    if 'transactions' not in st.session_state:
        try:
            st.session_state.transactions = pd.read_csv("transactions.csv").to_dict('records')
        except:
            st.session_state.transactions = []

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("💾 Save Transaction", use_container_width=True):
            if fill_kg > 0:
                tx = {
                    "Date": datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d-%m-%Y %H:%M"),
                    "Initial (g)": ini_weight,
                    "Filled (kg)": fill_kg,
                    "Total (g)": tot_kg,
                    "Rate/kg": amt_kg,
                    "Amount": amt_tot,
                    "UPI": upi_id,
                    "Payee": payee_name
                }
                st.session_state.transactions.append(tx)
                pd.DataFrame(st.session_state.transactions).to_csv("transactions.csv", index=False)
                st.success("Saved!")
                st.rerun()

    with col_b:
        if st.button("Clear Form", use_container_width=True):
            st.session_state.transactions = []
            pd.DataFrame([]).to_csv("transactions.csv", index=False)
            st.rerun()

    if st.session_state.transactions:
        st.dataframe(pd.DataFrame(st.session_state.transactions), use_container_width=True)

        # === Professional PDF ===
        if st.button("📄 Download Professional Receipt", type="primary", use_container_width=True):
            buffer = io.BytesIO()
            c = canvas.Canvas(buffer, pagesize=A4)
            w, h = A4
            y = h - 80

            c.setFont("Helvetica-Bold", 20)
            c.drawString(140, y, "GAS REFILL RECEIPT")

            y -= 50

            table_data = [["Date", "Time", "Initial_KG", "Fill_Input", "Final_KG", "Amount"]]

            for tx in st.session_state.transactions:
                date_time = tx["Date"].split(" ")
                date_part = date_time[0] if len(date_time) > 0 else ""
                time_part = date_time[1] if len(date_time) > 1 else ""
                table_data.append([
                    date_part,
                    time_part,
                    f"{round(tx['Initial (g)'] / 1000, 2)} kg",
                    f"{tx['Filled (kg)']} kg",
                    f"{round(tx['Total (g)'] / 1000, 2)} kg",
                    f"Rs.{tx['Amount']}"
                ])

            total_amount = sum(tx["Amount"] for tx in st.session_state.transactions)
            table_data.append(["", "", "", "", "TOTAL", f"Rs.{round(total_amount, 2)}"])

            col_widths = [70, 50, 75, 75, 75, 70]
            table = Table(table_data, colWidths=col_widths)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.whitesmoke, colors.lightgrey]),
                ('BACKGROUND', (0, -1), (-1, -1), colors.darkblue),
                ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('ROWHEIGHT', (0, 0), (-1, -1), 20),
            ]))

            table_x = 45
            table.wrapOn(c, w, h)
            tw, th = table.wrap(w, h)

            if th <= y - 100:
                table.drawOn(c, table_x, y - th)
            else:
                table.drawOn(c, table_x, 100)

            c.setFont("Helvetica", 10)
            c.drawString(80, 70, "Thank you for your payment!")
            c.drawString(80, 55, "Computer Generated Receipt")

            c.rect(30, 30, w - 60, h - 60, stroke=1, fill=0)
            c.save()

            buffer.seek(0)
            st.download_button(
                "⬇️ Download PDF",
                buffer,
                f"Gas_Receipt_{datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y%m%d_%H%M')}.pdf",
                "application/pdf",
                use_container_width=True
            )
