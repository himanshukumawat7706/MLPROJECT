import numpy as np
import pandas as pd
import datetime as dt
from flask import Flask, request, jsonify, render_template, send_file, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import joblib
import warnings
import io
import os
from urllib.parse import urlparse
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.drawing.image import Image as ExcelImage
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import seaborn as sns
from io import BytesIO
import base64

app = Flask(__name__)

# Configuration with environment variable support for production deployment
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-this-in-production')

# Database configuration
database_url = os.environ.get('DATABASE_URL')
if database_url:
    # Handle PostgreSQL URL format
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
else:
    # Use SQLite for local development
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///walmart_users.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

# User Model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    store_id = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=dt.datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Suppress sklearn version warnings
warnings.filterwarnings('ignore', category=UserWarning)

try:
    model = joblib.load('model.pkl')
    print("Model loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    print("The model was created with an older version of scikit-learn.")
    print("You may need to retrain the model with the current version.")
    model = None

fet = pd.read_csv('all_features.csv')

# Load training data for trend analysis
train_data = pd.read_csv('data/train.csv')
train_data['Date'] = pd.to_datetime(train_data['Date'])

# Authentication Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('profile'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Please fill in all fields.', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('profile'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('profile'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        store_id = request.form.get('store_id')
        
        if not all([name, email, password, store_id]):
            flash('Please fill in all fields.', 'error')
            return render_template('register.html')
        
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('register.html')
        
        # Validate store_id exists in data
        try:
            store_id = int(store_id)
            available_stores = set(train_data['Store'].unique())
            if store_id not in available_stores:
                flash(f'Store {store_id} does not exist. Available stores: {sorted(list(available_stores))[:10]}...', 'error')
                return render_template('register.html')
        except ValueError:
            flash('Store ID must be a valid number.', 'error')
            return render_template('register.html')
        
        # Create new user
        user = User(name=name, email=email, store_id=store_id)
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('register.html')

@app.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('profile'))
    return render_template('index.html')

@app.route('/profile')
@login_required
def profile():
    # Get user's store data
    store_id = current_user.store_id
    user_store_data = train_data[train_data['Store'] == store_id]
    
    if user_store_data.empty:
        flash(f'No data found for Store {store_id}', 'warning')
        return render_template('profile.html', user=current_user, stats=None)
    
    # Calculate statistics
    total_annual_sales = float(user_store_data['Weekly_Sales'].sum())
    avg_weekly_sales = float(user_store_data['Weekly_Sales'].mean())
    
    # Get year range
    years = sorted(user_store_data['Date'].dt.year.unique().tolist())
    
    stats = {
        'total_annual_sales': total_annual_sales,
        'avg_weekly_sales': avg_weekly_sales,
        'years': years,
        'data_points': len(user_store_data)
    }
    
    return render_template('profile.html', user=current_user, stats=stats)

@app.route('/trend')
@login_required
def trend_dashboard():
    return render_template('trend.html')

@app.route('/api/trend/<int:store_id>/<int:year>')
@login_required
def get_trend_data(store_id, year):
    try:
        # Ensure user can only access their own store data
        if store_id != current_user.store_id:
            return jsonify({'error': 'Access denied. You can only view your assigned store data.'}), 403
        
        # Filter data for the specific store and year
        store_data = train_data[
            (train_data['Store'] == store_id) & 
            (train_data['Date'].dt.year == year)
        ].copy()
        
        if store_data.empty:
            return jsonify({'error': f'No data found for Store {store_id} in year {year}'}), 404
        
        # Group by month and calculate average weekly sales
        store_data['Month'] = store_data['Date'].dt.month
        monthly_sales = store_data.groupby('Month')['Weekly_Sales'].mean().reset_index()
        
        # Create month names mapping
        month_names = {
            1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun',
            7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dec'
        }
        
        # Prepare data for chart
        chart_data = {
            'labels': [month_names[month] for month in monthly_sales['Month']],
            'data': monthly_sales['Weekly_Sales'].round(2).tolist(),
            'total_sales': store_data['Weekly_Sales'].sum(),
            'avg_monthly_sales': store_data['Weekly_Sales'].mean()
        }
        
        return jsonify(chart_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stores')
@login_required
def get_available_stores():
    try:
        # Only return the user's assigned store
        stores = [current_user.store_id]
        years = sorted(train_data[train_data['Store'] == current_user.store_id]['Date'].dt.year.unique().tolist())
        return jsonify({'stores': stores, 'years': years})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stores/compare')
@login_required
def get_compare_stores():
    try:
        # Return all available stores for comparison, but pre-select user's store
        all_stores = sorted(train_data['Store'].unique().tolist())
        user_store = current_user.store_id
        years = sorted(train_data['Date'].dt.year.unique().tolist())
        
        return jsonify({
            'stores': all_stores, 
            'years': years,
            'user_store': user_store,
            'message': 'You can compare your store\'s performance with others.'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/compare')
@login_required
def compare_dashboard():
    return render_template('compare.html')

@app.route('/api/compare/<store_ids>/<int:year>')
@login_required
def get_comparison_data(store_ids, year):
    try:
        # Parse store IDs from comma-separated string
        store_list = [int(x) for x in store_ids.split(',')]
        
        # Ensure user can only compare their own store
        if current_user.store_id not in store_list:
            return jsonify({'error': 'Access denied. You can only compare your assigned store.'}), 403
        
        # Validate store IDs
        available_stores = set(train_data['Store'].unique())
        invalid_stores = [s for s in store_list if s not in available_stores]
        if invalid_stores:
            return jsonify({'error': f'Invalid store IDs: {invalid_stores}'}), 400
        
        # Filter data for selected stores and year
        comparison_data = train_data[
            (train_data['Store'].isin(store_list)) & 
            (train_data['Date'].dt.year == year)
        ].copy()
        
        if comparison_data.empty:
            return jsonify({'error': f'No data found for stores {store_list} in year {year}'}), 404
        
        # Group by store and week to get weekly sales
        comparison_data['Week'] = comparison_data['Date'].dt.isocalendar().week
        weekly_sales = comparison_data.groupby(['Store', 'Week'])['Weekly_Sales'].sum().reset_index()
        
        # Prepare data for each store
        stores_data = {}
        colors = [
            '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', 
            '#FF9F40', '#FF6384', '#C9CBCF', '#4BC0C0', '#FF6384'
        ]
        
        for i, store_id in enumerate(sorted(store_list)):
            store_weekly = weekly_sales[weekly_sales['Store'] == store_id]
            
            # Create full week range (1-52/53) and fill missing weeks with 0
            full_weeks = list(range(1, 54))
            week_sales = {week: 0 for week in full_weeks}
            
            for _, row in store_weekly.iterrows():
                week_sales[row['Week']] = float(row['Weekly_Sales'])
            
            stores_data[str(store_id)] = {
                'weeks': full_weeks,
                'sales': [float(week_sales[week]) for week in full_weeks],
                'color': colors[i % len(colors)]
            }
        
        # Calculate summary statistics
        summary_stats = {}
        for store_id in store_list:
            store_data = comparison_data[comparison_data['Store'] == store_id]
            total_sales = float(store_data['Weekly_Sales'].sum())
            avg_weekly_sales = float(store_data['Weekly_Sales'].mean())
            
            # Calculate growth percentage with multiple fallback options
            growth_percentage = None
            
            # Try previous year first
            prev_year_data = train_data[
                (train_data['Store'] == store_id) & 
                (train_data['Date'].dt.year == year - 1)
            ]
            
            if not prev_year_data.empty:
                prev_year_avg = float(prev_year_data['Weekly_Sales'].mean())
                if prev_year_avg > 0:
                    growth_percentage = float(((avg_weekly_sales - prev_year_avg) / prev_year_avg) * 100)
            
            # If no previous year data, try year-over-year comparison within the same year
            if growth_percentage is None:
                # Calculate growth within the year (first half vs second half)
                year_data = train_data[
                    (train_data['Store'] == store_id) & 
                    (train_data['Date'].dt.year == year)
                ]
                
                if not year_data.empty:
                    year_data['Month'] = year_data['Date'].dt.month
                    first_half = year_data[year_data['Month'] <= 6]['Weekly_Sales'].mean()
                    second_half = year_data[year_data['Month'] > 6]['Weekly_Sales'].mean()
                    
                    if first_half > 0 and not pd.isna(second_half):
                        growth_percentage = float(((second_half - first_half) / first_half) * 100)
            
            # If still no growth, calculate trend within the year (Q1 vs Q4)
            if growth_percentage is None:
                year_data = train_data[
                    (train_data['Store'] == store_id) & 
                    (train_data['Date'].dt.year == year)
                ]
                
                if not year_data.empty:
                    year_data['Quarter'] = year_data['Date'].dt.quarter
                    q1_data = year_data[year_data['Quarter'] == 1]['Weekly_Sales']
                    q4_data = year_data[year_data['Quarter'] == 4]['Weekly_Sales']
                    
                    if not q1_data.empty and not q4_data.empty:
                        q1_avg = float(q1_data.mean())
                        q4_avg = float(q4_data.mean())
                        if q1_avg > 0:
                            growth_percentage = float(((q4_avg - q1_avg) / q1_avg) * 100)
            
            # Final fallback: calculate month-over-month trend
            if growth_percentage is None:
                year_data = train_data[
                    (train_data['Store'] == store_id) & 
                    (train_data['Date'].dt.year == year)
                ]
                
                if not year_data.empty and len(year_data) > 1:
                    year_data['Month'] = year_data['Date'].dt.month
                    monthly_avg = year_data.groupby('Month')['Weekly_Sales'].mean()
                    
                    if len(monthly_avg) >= 2:
                        # Calculate trend from first to last month
                        first_month = monthly_avg.iloc[0]
                        last_month = monthly_avg.iloc[-1]
                        if first_month > 0:
                            growth_percentage = float(((last_month - first_month) / first_month) * 100)
            
            # If still no growth, set to 0 (neutral growth)
            if growth_percentage is None:
                growth_percentage = 0.0
            
            summary_stats[str(store_id)] = {
                'total_sales': total_sales,
                'avg_weekly_sales': avg_weekly_sales,
                'growth_percentage': growth_percentage,
                'total_weeks': len(store_data)
            }
        
        return jsonify({
            'stores_data': stores_data,
            'summary_stats': summary_stats,
            'year': year,
            'selected_stores': store_list
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def create_trend_chart(store_id, year, data):
    """Create a trend chart for the report"""
    plt.figure(figsize=(10, 6))
    plt.plot(data['labels'], data['data'], marker='o', linewidth=2, markersize=6)
    plt.title(f'Store {store_id} Sales Trend - {year}', fontsize=14, fontweight='bold')
    plt.xlabel('Month', fontsize=12)
    plt.ylabel('Weekly Sales ($)', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Save to BytesIO
    img_buffer = BytesIO()
    plt.savefig(img_buffer, format='png', dpi=300, bbox_inches='tight')
    img_buffer.seek(0)
    plt.close()
    
    return img_buffer

def create_comparison_chart(stores_data, year):
    """Create a comparison chart for the report"""
    plt.figure(figsize=(12, 8))
    
    colors_list = ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF']
    
    for i, (store_id, data) in enumerate(stores_data.items()):
        plt.plot(data['weeks'], data['sales'], 
                label=f'Store {store_id}', 
                color=colors_list[i % len(colors_list)],
                linewidth=2, marker='o', markersize=4)
    
    plt.title(f'Store Sales Comparison - {year}', fontsize=16, fontweight='bold')
    plt.xlabel('Week of Year', fontsize=12)
    plt.ylabel('Weekly Sales ($)', fontsize=12)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    # Save to BytesIO
    img_buffer = BytesIO()
    plt.savefig(img_buffer, format='png', dpi=300, bbox_inches='tight')
    img_buffer.seek(0)
    plt.close()
    
    return img_buffer

@app.route('/api/report/trend/<int:store_id>/<int:year>/<format_type>')
def generate_trend_report(store_id, year, format_type):
    """Generate trend report in PDF or Excel format"""
    try:
        # Get trend data
        store_data = train_data[
            (train_data['Store'] == store_id) & 
            (train_data['Date'].dt.year == year)
        ].copy()
        
        if store_data.empty:
            return jsonify({'error': f'No data found for Store {store_id} in year {year}'}), 404
        
        # Calculate statistics
        store_data['Month'] = store_data['Date'].dt.month
        monthly_sales = store_data.groupby('Month')['Weekly_Sales'].mean().reset_index()
        
        month_names = {
            1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun',
            7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dec'
        }
        
        chart_data = {
            'labels': [month_names[month] for month in monthly_sales['Month']],
            'data': monthly_sales['Weekly_Sales'].round(2).tolist(),
            'total_sales': store_data['Weekly_Sales'].sum(),
            'avg_monthly_sales': store_data['Weekly_Sales'].mean()
        }
        
        if format_type == 'pdf':
            return generate_trend_pdf(store_id, year, chart_data, store_data)
        elif format_type == 'excel':
            return generate_trend_excel(store_id, year, chart_data, store_data)
        else:
            return jsonify({'error': 'Invalid format. Use pdf or excel'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/report/comparison/<store_ids>/<int:year>/<format_type>')
def generate_comparison_report(store_ids, year, format_type):
    """Generate comparison report in PDF or Excel format"""
    try:
        # Parse store IDs
        store_list = [int(x) for x in store_ids.split(',')]
        
        # Get comparison data (reuse existing logic)
        comparison_data = train_data[
            (train_data['Store'].isin(store_list)) & 
            (train_data['Date'].dt.year == year)
        ].copy()
        
        if comparison_data.empty:
            return jsonify({'error': f'No data found for stores {store_list} in year {year}'}), 404
        
        # Process data for charts
        comparison_data['Week'] = comparison_data['Date'].dt.isocalendar().week
        weekly_sales = comparison_data.groupby(['Store', 'Week'])['Weekly_Sales'].sum().reset_index()
        
        stores_data = {}
        for i, store_id in enumerate(sorted(store_list)):
            store_weekly = weekly_sales[weekly_sales['Store'] == store_id]
            full_weeks = list(range(1, 54))
            week_sales = {week: 0 for week in full_weeks}
            
            for _, row in store_weekly.iterrows():
                week_sales[row['Week']] = float(row['Weekly_Sales'])
            
            stores_data[store_id] = {
                'weeks': full_weeks,
                'sales': [float(week_sales[week]) for week in full_weeks]
            }
        
        # Calculate summary statistics
        summary_stats = {}
        for store_id in store_list:
            store_data = comparison_data[comparison_data['Store'] == store_id]
            total_sales = float(store_data['Weekly_Sales'].sum())
            avg_weekly_sales = float(store_data['Weekly_Sales'].mean())
            
            summary_stats[store_id] = {
                'total_sales': total_sales,
                'avg_weekly_sales': avg_weekly_sales,
                'total_weeks': len(store_data)
            }
        
        if format_type == 'pdf':
            return generate_comparison_pdf(store_list, year, stores_data, summary_stats)
        elif format_type == 'excel':
            return generate_comparison_excel(store_list, year, stores_data, summary_stats)
        else:
            return jsonify({'error': 'Invalid format. Use pdf or excel'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_trend_pdf(store_id, year, chart_data, store_data):
    """Generate PDF report for trend analysis"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1  # Center alignment
    )
    story.append(Paragraph(f"Walmart Store {store_id} Sales Trend Report - {year}", title_style))
    story.append(Spacer(1, 20))
    
    # Summary statistics
    story.append(Paragraph("Summary Statistics", styles['Heading2']))
    story.append(Spacer(1, 12))
    
    summary_data = [
        ['Metric', 'Value'],
        ['Total Annual Sales', f"${chart_data['total_sales']:,.2f}"],
        ['Average Weekly Sales', f"${chart_data['avg_monthly_sales']:,.2f}"],
        ['Total Data Points', f"{len(store_data)} weeks"],
        ['Report Generated', dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
    ]
    
    summary_table = Table(summary_data, colWidths=[2*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Monthly data table
    story.append(Paragraph("Monthly Sales Data", styles['Heading2']))
    story.append(Spacer(1, 12))
    
    monthly_data = [['Month', 'Average Weekly Sales ($)']]
    for i, (month, sales) in enumerate(zip(chart_data['labels'], chart_data['data'])):
        monthly_data.append([month, f"{sales:,.2f}"])
    
    monthly_table = Table(monthly_data, colWidths=[1.5*inch, 2.5*inch])
    monthly_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(monthly_table)
    story.append(Spacer(1, 20))
    
    # Chart
    story.append(Paragraph("Sales Trend Chart", styles['Heading2']))
    story.append(Spacer(1, 12))
    
    chart_buffer = create_trend_chart(store_id, year, chart_data)
    chart_img = Image(chart_buffer, width=6*inch, height=3.6*inch)
    story.append(chart_img)
    
    doc.build(story)
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f'walmart_store_{store_id}_trend_report_{year}.pdf',
        mimetype='application/pdf'
    )

def generate_trend_excel(store_id, year, chart_data, store_data):
    """Generate Excel report for trend analysis"""
    wb = Workbook()
    ws = wb.active
    ws.title = f"Store {store_id} Trend Report"
    
    # Title
    ws['A1'] = f"Walmart Store {store_id} Sales Trend Report - {year}"
    ws['A1'].font = Font(size=16, bold=True)
    ws.merge_cells('A1:D1')
    
    # Summary statistics
    ws['A3'] = "Summary Statistics"
    ws['A3'].font = Font(size=14, bold=True)
    
    summary_data = [
        ['Metric', 'Value'],
        ['Total Annual Sales', f"${chart_data['total_sales']:,.2f}"],
        ['Average Weekly Sales', f"${chart_data['avg_monthly_sales']:,.2f}"],
        ['Total Data Points', f"{len(store_data)} weeks"],
        ['Report Generated', dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
    ]
    
    for row_num, row_data in enumerate(summary_data, 4):
        for col_num, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_num, column=col_num, value=value)
            if row_num == 4:  # Header row
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
    
    # Monthly data
    ws['A10'] = "Monthly Sales Data"
    ws['A10'].font = Font(size=14, bold=True)
    
    monthly_headers = ['Month', 'Average Weekly Sales ($)']
    for col_num, header in enumerate(monthly_headers, 1):
        cell = ws.cell(row=11, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
    
    for row_num, (month, sales) in enumerate(zip(chart_data['labels'], chart_data['data']), 12):
        ws.cell(row=row_num, column=1, value=month)
        ws.cell(row=row_num, column=2, value=sales)
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f'walmart_store_{store_id}_trend_report_{year}.xlsx',
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

def generate_comparison_pdf(store_list, year, stores_data, summary_stats):
    """Generate PDF report for store comparison"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1
    )
    story.append(Paragraph(f"Walmart Store Comparison Report - {year}", title_style))
    story.append(Spacer(1, 20))
    
    # Summary statistics
    story.append(Paragraph("Store Performance Summary", styles['Heading2']))
    story.append(Spacer(1, 12))
    
    summary_data = [['Store', 'Total Sales ($)', 'Avg Weekly Sales ($)', 'Data Points']]
    for store_id in store_list:
        stats = summary_stats[store_id]
        summary_data.append([
            f"Store {store_id}",
            f"{stats['total_sales']:,.2f}",
            f"{stats['avg_weekly_sales']:,.2f}",
            f"{stats['total_weeks']}"
        ])
    
    summary_table = Table(summary_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Chart
    story.append(Paragraph("Store Sales Comparison Chart", styles['Heading2']))
    story.append(Spacer(1, 12))
    
    chart_buffer = create_comparison_chart(stores_data, year)
    chart_img = Image(chart_buffer, width=6*inch, height=4*inch)
    story.append(chart_img)
    
    doc.build(story)
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f'walmart_store_comparison_report_{year}.pdf',
        mimetype='application/pdf'
    )

def generate_comparison_excel(store_list, year, stores_data, summary_stats):
    """Generate Excel report for store comparison"""
    wb = Workbook()
    ws = wb.active
    ws.title = "Store Comparison Report"
    
    # Title
    ws['A1'] = f"Walmart Store Comparison Report - {year}"
    ws['A1'].font = Font(size=16, bold=True)
    ws.merge_cells('A1:E1')
    
    # Summary statistics
    ws['A3'] = "Store Performance Summary"
    ws['A3'].font = Font(size=14, bold=True)
    
    summary_headers = ['Store', 'Total Sales ($)', 'Avg Weekly Sales ($)', 'Data Points']
    for col_num, header in enumerate(summary_headers, 1):
        cell = ws.cell(row=4, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
    
    for row_num, store_id in enumerate(store_list, 5):
        stats = summary_stats[store_id]
        ws.cell(row=row_num, column=1, value=f"Store {store_id}")
        ws.cell(row=row_num, column=2, value=stats['total_sales'])
        ws.cell(row=row_num, column=3, value=stats['avg_weekly_sales'])
        ws.cell(row=row_num, column=4, value=stats['total_weeks'])
    
    # Weekly data for each store
    start_row = len(store_list) + 8
    ws.cell(row=start_row, column=1, value="Weekly Sales Data")
    ws.cell(row=start_row, column=1).font = Font(size=14, bold=True)
    
    # Headers for weekly data
    weekly_headers = ['Week'] + [f'Store {store_id}' for store_id in store_list]
    for col_num, header in enumerate(weekly_headers, 1):
        cell = ws.cell(row=start_row + 1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
    
    # Weekly data
    for week in range(1, 54):
        row_num = start_row + 1 + week
        ws.cell(row=row_num, column=1, value=week)
        for col_num, store_id in enumerate(store_list, 2):
            if store_id in stores_data:
                ws.cell(row=row_num, column=col_num, value=stores_data[store_id]['sales'][week-1])
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f'walmart_store_comparison_report_{year}.xlsx',
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

@app.route('/predict',methods=['POST'])
@login_required
def predict():
    try:
        if model is None:
            return render_template('index.html', error="Model not loaded. Please check the console for details.")

        features = [x for x in request.form.values()]
        
        # Validate input
        if len(features) != 4:
            return render_template('index.html', error="Please fill in all required fields.")

        # Validate store number and ensure it matches user's store
        try:
            store_num = int(features[0])
            if store_num != current_user.store_id:
                return render_template('index.html', error=f"Access denied. You can only make predictions for Store {current_user.store_id}.")
        except ValueError:
            return render_template('index.html', error="Store must be a valid number.")

        # Validate department number
        try:
            dept_num = int(features[1])
        except ValueError:
            return render_template('index.html', error="Department must be a valid number.")

        # Validate date
        try:
            d = dt.datetime.strptime(features[2], '%Y-%m-%d')
        except ValueError:
            return render_template('index.html', error="Please enter a valid date.")

        # Process holiday flag
        is_holiday = features[3] == '1'

        # Find matching data
        df = fet[(fet['Store']==store_num) & (fet['IsHoliday']==is_holiday) & (fet['Date']==features[2])]
        
        if df.shape[0] == 0:
            return render_template('index.html', error=f"No data found for Store {store_num} on {features[2]} with holiday={is_holiday}")

        f_features = []
        
        # Determine store type
        c = 1 if df['Type'].iloc[0] == 'C' else 0

        # Build feature array
        f_features.append(df['CPI'].iloc[0])
        f_features.append(d.date().day)
        f_features.append(dept_num)
        f_features.append(df['Fuel_Price'].iloc[0])
        f_features.append(1 if is_holiday else 0)
        f_features.append(d.date().month)
        f_features.append(df['Size'].iloc[0])
        f_features.append(store_num)
        f_features.append(df['Temperature'].iloc[0])
        f_features.append(c)
        f_features.append(df['Unemployment'].iloc[0])
        f_features.append(d.date().year)

        final_features = [np.array(f_features)]
        output = model.predict(final_features)[0]
        
        # Format output to 2 decimal places
        formatted_output = f"{output:.2f}"
        
        return render_template('index.html', output=formatted_output)
        
    except Exception as e:
        return render_template('index.html', error=f"An error occurred: {str(e)}")

# Sales Predictor Routes
@app.route('/predict-sales')
@login_required
def predict_sales():
    """Sales Predictor page for future sales forecasting"""
    # Get user's store data for dropdowns
    store_id = current_user.store_id
    user_store_data = train_data[train_data['Store'] == store_id]
    
    if user_store_data.empty:
        flash(f'No data found for Store {store_id}', 'warning')
        return render_template('predict_sales.html', user=current_user, departments=[], years=[])
    
    # Get available departments for this store
    departments = sorted(user_store_data['Dept'].unique().tolist())
    
    # Get available years
    years = sorted(user_store_data['Date'].dt.year.unique().tolist())
    
    return render_template('predict_sales.html', 
                         user=current_user, 
                         departments=departments, 
                         years=years)

@app.route('/api/predict-future-sales', methods=['POST'])
@login_required
def predict_future_sales():
    """API endpoint for future sales prediction"""
    try:
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        data = request.get_json()
        store_id = int(data.get('store_id'))
        department = int(data.get('department'))
        year = int(data.get('year'))
        prediction_weeks = int(data.get('prediction_weeks', 8))
        
        # Validate user can only predict for their store
        if store_id != current_user.store_id:
            return jsonify({'error': 'Access denied. You can only predict for your assigned store.'}), 403
        
        # Get historical data for the store and department
        historical_data = train_data[
            (train_data['Store'] == store_id) & 
            (train_data['Dept'] == department) & 
            (train_data['Date'].dt.year == year)
        ].copy()
        
        if historical_data.empty:
            return jsonify({'error': f'No historical data found for Store {store_id}, Department {department} in {year}'}), 404
        
        # Get store features for prediction
        store_features = fet[fet['Store'] == store_id].iloc[0]
        
        # Generate future dates (next N weeks from the last date in historical data)
        last_date = historical_data['Date'].max()
        future_dates = []
        for i in range(1, prediction_weeks + 1):
            future_date = last_date + dt.timedelta(weeks=i)
            future_dates.append(future_date)
        
        # Prepare predictions
        predictions = []
        historical_sales = []
        historical_dates = []
        
        # Get historical sales data for chart
        historical_sales = historical_data['Weekly_Sales'].tolist()
        historical_dates = historical_data['Date'].dt.strftime('%Y-%m-%d').tolist()
        
        # Generate predictions for future weeks
        for future_date in future_dates:
            # Determine if it's a holiday (simplified logic)
            is_holiday = future_date.month == 12 and future_date.day in [25, 26] or \
                        future_date.month == 11 and future_date.day in [24, 25] or \
                        future_date.month == 7 and future_date.day == 4
            
            # Build feature array for prediction
            features = []
            features.append(store_features['CPI'])
            features.append(future_date.day)
            features.append(department)
            features.append(store_features['Fuel_Price'])
            features.append(1 if is_holiday else 0)
            features.append(future_date.month)
            features.append(store_features['Size'])
            features.append(store_id)
            features.append(store_features['Temperature'])
            features.append(1 if store_features['Type'] == 'C' else 0)
            features.append(store_features['Unemployment'])
            features.append(future_date.year)
            
            # Make prediction
            prediction = model.predict([np.array(features)])[0]
            predictions.append(float(prediction))
        
        # Calculate metrics
        total_predicted_sales = sum(predictions)
        avg_weekly_predicted = total_predicted_sales / prediction_weeks
        
        # Calculate growth percentage (compare with last 4 weeks of historical data)
        if len(historical_sales) >= 4:
            last_4_weeks_avg = sum(historical_sales[-4:]) / 4
            growth_percentage = ((avg_weekly_predicted - last_4_weeks_avg) / last_4_weeks_avg) * 100
        else:
            growth_percentage = 0
        
        # Generate insight
        insight = generate_sales_insight(avg_weekly_predicted, growth_percentage, future_dates[0].month)
        
        # Format future dates for chart
        future_dates_str = [date.strftime('%Y-%m-%d') for date in future_dates]
        
        return jsonify({
            'success': True,
            'predictions': {
                'historical': {
                    'dates': historical_dates,
                    'sales': historical_sales
                },
                'future': {
                    'dates': future_dates_str,
                    'sales': predictions
                }
            },
            'metrics': {
                'total_predicted_sales': round(total_predicted_sales, 2),
                'avg_weekly_predicted': round(avg_weekly_predicted, 2),
                'growth_percentage': round(growth_percentage, 2),
                'prediction_weeks': prediction_weeks
            },
            'insight': insight
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_sales_insight(avg_weekly, growth_percentage, month):
    """Generate insight based on prediction metrics"""
    insights = []
    
    if growth_percentage > 10:
        insights.append("Strong growth expected with significant sales increase.")
    elif growth_percentage > 0:
        insights.append("Moderate growth expected with steady sales improvement.")
    elif growth_percentage > -10:
        insights.append("Stable sales expected with minimal change.")
    else:
        insights.append("Sales decline expected, consider strategic adjustments.")
    
    # Seasonal insights
    if month in [11, 12]:
        insights.append("Holiday season typically drives higher sales volumes.")
    elif month in [1, 2]:
        insights.append("Post-holiday period may see reduced consumer spending.")
    elif month in [6, 7, 8]:
        insights.append("Summer season may show seasonal sales patterns.")
    
    return " ".join(insights)


# Initialize database and create tables
with app.app_context():
    db.create_all()
    
    # Create a sample admin user if no users exist
    if User.query.count() == 0:
        admin_user = User(
            name='Admin User',
            email='admin@walmart.com',
            store_id=1  # Assuming store 1 exists
        )
        admin_user.set_password('admin123')
        db.session.add(admin_user)
        db.session.commit()
        print("Created admin user: admin@walmart.com / admin123")

if __name__ == "__main__":
    app.run(debug=True)
