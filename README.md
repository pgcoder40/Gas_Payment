🔥 Gas Payment Tracker

A personal Python utility to track LPG gas cylinder usage and calculate payment based on weight consumed.

📋 About

This tool helps you track how much gas you've used from your LPG cylinder and calculates the cost automatically. It uses QR codes for quick access or sharing payment details.


Rate: ₹250 per kg of gas used
Tracks: Initial weight, final weight, and consumed gas
Output: Calculates total amount to pay based on gas consumed


🚀 Features


Enter initial and final gas cylinder weight
Automatically calculates gas consumed (in kg)
Calculates total payment at ₹250/kg
Generates a QR code for payment details


🛠️ Tech Stack


Python — core logic
qrcode — QR code generation


📦 Installation

bashgit clone https://github.com/pgcoder40/Gas_Payment.git
cd Gas_Payment
pip install qrcode[pil]

▶️ Usage

bashpython gas_payment.py

Enter the prompted values:


Initial weight — full/starting weight of the cylinder (kg)
Final weight — current/remaining weight of the cylinder (kg)


The program will output:


Gas consumed (kg)
Amount to pay (₹)
A QR code with payment details


💡 Example

Initial weight: 2000 gm
Final weight: 7000 gm

Gas filled    : 5 kg
Amount      : ₹1375.00
