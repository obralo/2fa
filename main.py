from flask import Flask, request, render_template_string
import pyotp
import qrcode
import io
import base64

app = Flask(__name__)
secret = pyotp.random_base32()

@app.route('/')
def index():
    otp_uri = pyotp.totp.TOTP(secret).provisioning_uri(name="user@example.com", issuer_name="My2FA")
    img = qrcode.make(otp_uri)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    img_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return render_template_string("""
        <h2>Scan QR Code di Google Authenticator:</h2>
        <img src="data:image/png;base64,{{img_b64}}">
        <form method="POST" action="/verify">
            <input type="text" name="otp" placeholder="Masukkan kode 2FA">
            <button type="submit">Verifikasi</button>
        </form>
    """, img_b64=img_b64)

@app.route('/verify', methods=['POST'])
def verify():
    otp = request.form['otp']
    totp = pyotp.TOTP(secret)
    if totp.verify(otp):
        return "✅ Kode 2FA valid!"
    else:
        return "❌ Kode salah atau expired!"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
