from flask import Flask, render_template, redirect, request, url_for, session
import random
from database.tables import create_tables
from database.utility import (
    addUser,
    checkUserStatus,
    getPasswordFromDB,
    updatePassword,
    deleteNoteFromDB,
    addNotesInDB,
    getNotesFromDB,
    getNoteById,
    updateNoteInDB
)
from emailsend import emailSend
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

app = Flask(__name__)
app.secret_key = "Kavya@123"

serializer = URLSafeTimedSerializer(app.secret_key)


@app.route('/')
def home():
    return render_template('home.html')


# ---------------- LOGIN ----------------
@app.route("/login", methods=['GET', 'POST'])
def login():
    msg = request.args.get('msg')

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if checkUserStatus(username=email):
            if getPasswordFromDB(username=email) == password:
                token = serializer.dumps(email, salt='login-auth')
                return redirect(url_for('dashboard', token=token))
            else:
                return redirect(url_for('login', msg="Invalid credentials"))
        else:
            return redirect(url_for('login', msg="Invalid credentials"))

    return render_template('login.html', msg=msg)


# ---------------- OTP ----------------
def generate_otp_token(email):
    otp = random.randint(1000, 9999)
    token = serializer.dumps({"email": email, "otp": otp}, salt="register_otp")
    return otp, token


# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        session['reg_username'] = request.form['username']
        session['reg_password'] = request.form['password']
        session['reg_email'] = request.form['email']

        otp, token = generate_otp_token(session['reg_email'])
        session['register_otp_token'] = token

        emailSend(
            to_email=session['reg_email'],
            header="Notes Management OTP",
            body=f"Your OTP is {otp}"
        )

        return redirect(url_for('verifyOtp'))   # 🔥 IMPORTANT

    return render_template('register.html')



# ---------------- VERIFY OTP ----------------
@app.route("/register/verifyOtp", methods=['GET', 'POST'])
def verifyOtp():
    if 'register_otp_token' not in session:
        return redirect(url_for('register'))

    if request.method == 'POST':
        entered_otp = request.form['otp']

        try:
            data = serializer.loads(
                session['register_otp_token'],
                salt="register_otp",
                max_age=120
            )

            if str(data['otp']) == entered_otp:

                # 🔥 IMPORTANT CHECK
                if not checkUserStatus(username=session['reg_email']):
                    addUser(
                        username=session['reg_username'],
                        email=session['reg_email'],
                        password=session['reg_password']
                    )

                session.clear()
                return redirect(url_for('login', msg="Registration successful"))

            return render_template('verifyOtp.html', msg="Invalid OTP")

        except SignatureExpired:
            return render_template('verifyOtp.html', msg="OTP expired")
        except BadSignature:
            return render_template('verifyOtp.html', msg="Invalid OTP")

    return render_template('verifyOtp.html')

# ---------------- FORGOT PASSWORD ----------------
@app.route('/forgotPassword', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']

        if checkUserStatus(username=email):
            token = serializer.dumps(email, salt="forgot-password")
            reset_link = url_for('reset_password', token=token, _external=True)

            emailSend(
                to_email=email,
                header="Password Reset",
                body=f"Reset link: {reset_link}"
            )

            return redirect(url_for('login', msg="Reset link sent"))

    return render_template('forgot_password.html')


# ---------------- RESET PASSWORD ----------------
@app.route('/forgotPassword/resetPassword/<token>', methods=['GET', 'POST'])
def reset_password(token):
    try:
        email = serializer.loads(token, salt="forgot-password", max_age=600)
    except:
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        new_password = request.form['password']
        updatePassword(email=email, password=new_password)
        return redirect(url_for('login', msg="Password updated"))

    return render_template('reset_password.html', token=token)


# ---------------- TOKEN VERIFY ----------------
def verify_login_token(token):
    try:
        return serializer.loads(token, salt='login-auth', max_age=7200)
    except:
        return None


# ---------------- DASHBOARD ----------------
@app.route('/dashboard/<token>')
def dashboard(token):
    email = verify_login_token(token)
    if not email:
        return redirect(url_for('login'))

    notes = getNotesFromDB(email)
    return render_template('dashboard.html', notes=notes, token=token)


# ---------------- ADD NOTE ----------------
@app.route('/dashboard/addnote/<token>', methods=['GET', 'POST'])
def add_notes(token):
    email = verify_login_token(token)
    if not email:
        return redirect(url_for('login'))

    if request.method == 'POST':
        addNotesInDB(
            email=email,
            title=request.form['title'],
            content=request.form['content']
        )
        return redirect(url_for('dashboard', token=token))

    return render_template('add_notes.html', token=token)


# ---------------- UPDATE NOTE ----------------
@app.route('/dashboard/update/<int:note_id>/<token>', methods=['GET', 'POST'])
def edit_note(note_id, token):
    email = verify_login_token(token)
    if not email:
        return redirect(url_for('login'))

    if request.method == 'POST':
        updateNoteInDB(
            note_id,
            request.form['title'],
            request.form['content']
        )
        return redirect(url_for('dashboard', token=token))

    note = getNoteById(note_id)
    return render_template('edit_note.html', note=note, token=token)


# ---------------- DELETE NOTE ----------------
@app.route('/dashboard/delete/<int:note_id>/<token>')
def delete_note(note_id, token):
    deleteNoteFromDB(note_id)
    return redirect(url_for('dashboard', token=token))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


if __name__ == '__main__':
    create_tables()
    app.run(debug=True)
