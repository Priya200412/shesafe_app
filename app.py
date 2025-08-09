from flask import Flask, render_template, request, redirect, url_for, session, flash
from database import init_db, add_user, validate_login, get_contacts, find_user_by_phone, update_password
from adb_commands import send_sms, make_call
import re  # for name validation

app = Flask(__name__)
app.secret_key = 'shesafe_secret'

# Initialize database
init_db()

@app.route('/')
def welcome():
    return render_template('welcome.html')
@app.route('/tips')
def tips():
    return render_template('tips.html')
@app.route('/rights')
def rights():
    return render_template('rights.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        input_name = request.form['name'].strip()
        password = request.form['password'].strip()

        if validate_login(input_name, password):
            session['user'] = input_name
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid name or password.', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name'].strip()
        phone = request.form['phone'].strip()
        password = request.form['password'].strip()
        confirm = request.form['confirm'].strip()
        contacts = [c.strip() for c in request.form.getlist('contacts') if c.strip()]

        if not re.match("^[A-Za-z ]+$", name):
            flash('Name should contain only alphabets.')
            return render_template('register.html')

        if password != confirm:
            flash('Passwords do not match.')
            return render_template('register.html')

        if not contacts:
            flash('At least one emergency contact is required.')
            return render_template('register.html')

        success = add_user(name, phone, password, contacts)
        if not success:
            flash('Name already registered. Please login.')
            return redirect(url_for('login'))

        flash('Registration successful! Please login.')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'user' not in session:
        flash('Please login first.', 'warning')
        return redirect(url_for('login'))

    contacts = get_contacts(session['user'])

    if request.method == 'POST':
        selected = request.form['selected_contact']
        action = request.form['action']

        if action == 'sms':
            send_sms(selected)
            flash(f'SMS sent to {selected}')
        elif action == 'call':
            make_call(selected)
            flash(f'Calling {selected}')
        else:
            flash('Invalid action selected.')

    return render_template('dashboard.html', contacts=contacts)

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        phone = request.form['phone'].strip()
        new_password = request.form['new_password'].strip()
        confirm_password = request.form['confirm_password'].strip()

        username = find_user_by_phone(phone)

        if not username:
            flash("You are not registered.")
            return redirect(url_for('forgot_password'))

        if new_password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for('forgot_password'))

        update_password(username, new_password)

        flash("Password reset successfully. Please login.")
        return redirect(url_for('login'))

    return render_template('forgot_password.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('welcome'))

if __name__ == '__main__':
    app.run(debug=True)
