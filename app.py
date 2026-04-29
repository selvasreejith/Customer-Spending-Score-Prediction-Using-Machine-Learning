from flask import Flask, render_template, request, redirect, url_for, session, flash
import csv
import os
import json

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a secure key

# Simple user storage (in production, use a database)
USERS_FILE = 'users.json'

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {'admin': '123'}  # Default admin user

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f)

# Load the trained model
model_path = 'model.pkl'
model = None
# if os.path.exists(model_path):
#     with open(model_path, 'rb') as f:
#         model = pickle.load(f)
# else:
#     model = None

# Load dataset for dashboard stats
# df = pd.read_csv('customer_spending_dataset.csv')
# For now, use dummy data
df_dummy = {
    'total_customers': 200,
    'avg_spending': 75.5,
    'accuracy': 85,
    'f1_score': 82,
    'low_spenders': 60,
    'medium_spenders': 80,
    'high_spenders': 60
}

def login_required(f):
    def wrapper(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        
        if username in users and users[username] == password:
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return redirect(url_for('register'))
        
        users = load_users()
        if username in users:
            flash('Username already exists', 'error')
            return redirect(url_for('register'))
        
        users[username] = password
        save_users(users)
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Read actual data from CSV for statistics
    csv_path = 'customer_spending_dataset.csv'
    total = 0
    avg_spending = 0
    low_count = 0
    medium_count = 0
    high_count = 0
    
    if os.path.exists(csv_path):
        with open(csv_path, 'r') as file:
            csv_reader = csv.DictReader(file)
            spending_scores = []
            for row in csv_reader:
                total += 1
                spending_score = int(row['Spending_Score'])
                spending_scores.append(spending_score)
                
                if spending_score <= 33:
                    low_count += 1
                elif spending_score <= 66:
                    medium_count += 1
                else:
                    high_count += 1
            
            avg_spending = sum(spending_scores) / len(spending_scores) if spending_scores else 0
    else:
        # Fallback to dummy data
        total = df_dummy['total_customers']
        avg_spending = df_dummy['avg_spending']
        low_count = df_dummy['low_spenders']
        medium_count = df_dummy['medium_spenders']
        high_count = df_dummy['high_spenders']

    # Assuming accuracy and f1 are from model evaluation, placeholder values
    acc = 85
    f1 = 82

    return render_template('dashboard.html', total=total, avg=round(avg_spending, 2), acc=acc, f1=f1, low=low_count, medium=medium_count, high=high_count)

@app.route('/analysis')
@login_required
def analysis():
    return render_template('analysis.html')

@app.route('/prediction', methods=['GET', 'POST'])
@login_required
def prediction():
    # Read all data from CSV file
    data = []
    csv_path = 'customer_spending_dataset.csv'
    
    if os.path.exists(csv_path):
        with open(csv_path, 'r') as file:
            csv_reader = csv.DictReader(file)
            for row in csv_reader:
                # Simple prediction logic based on Annual_Income
                income = int(row['Annual_Income'])
                if income < 40000:
                    predicted = 'Low'
                elif income < 70000:
                    predicted = 'Medium'
                else:
                    predicted = 'High'
                
                data.append({
                    'Age': int(row['Age']),
                    'Gender': row['Gender'],
                    'Annual_Income': income,
                    'Predicted': predicted
                })
    else:
        # Fallback to dummy data if CSV not found
        data = [
            {'Age': 25, 'Gender': 'Female', 'Annual_Income': 45000, 'Predicted': 'Medium'},
            {'Age': 35, 'Gender': 'Male', 'Annual_Income': 65000, 'Predicted': 'High'},
            {'Age': 28, 'Gender': 'Female', 'Annual_Income': 35000, 'Predicted': 'Low'},
            {'Age': 42, 'Gender': 'Male', 'Annual_Income': 80000, 'Predicted': 'High'},
            {'Age': 31, 'Gender': 'Female', 'Annual_Income': 52000, 'Predicted': 'Medium'},
        ]
    
    if request.method == 'POST':
        # Get form data
        gender = int(request.form['gender'])
        age = int(request.form['age'])
        income = int(request.form['income'])

        # Make prediction - dummy logic for now
        if income < 40000:
            result = 'Low'
        elif income < 70000:
            result = 'Medium'
        else:
            result = 'High'

        return render_template('prediction.html', result=result, data=data)
    return render_template('prediction.html', data=data)

@app.route('/strategy')
@login_required
def strategy():
    strategies = {
        "Low": [
            "Send personalized discount coupons",
            "Email campaigns with budget-friendly offers",
            "Target with social media ads for affordable products",
            "Create loyalty programs with small rewards"
        ],
        "Medium": [
            "Offer bundle deals and package promotions",
            "Send newsletters with trending products",
            "Provide free shipping thresholds",
            "Implement referral programs"
        ],
        "High": [
            "VIP membership programs",
            "Exclusive early access to new products",
            "Personal shopping assistants",
            "Premium customer support"
        ]
    }
    return render_template('strategy.html', strategies=strategies)

if __name__ == '__main__':
    app.run(debug=True)