from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
from datetime import datetime, timedelta
import os
import json
import sqlite3
import math
import random

app = Flask(__name__, static_folder='../static', static_url_path='')
app.config['SECRET_KEY'] = 'matika-ai-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///matika.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'jwt-secret-string'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

db = SQLAlchemy(app)
jwt = JWTManager(app)
CORS(app, origins=["*"])

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    company = db.Column(db.String(100))
    role = db.Column(db.String(50), default='user')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

class DataSource(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # 'database', 'api', 'file'
    connection_string = db.Column(db.Text)
    config = db.Column(db.Text)  # JSON config
    status = db.Column(db.String(20), default='active')
    last_sync = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Dashboard(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    config = db.Column(db.Text)  # JSON config for widgets
    is_public = db.Column(db.Boolean, default=False)
    public_token = db.Column(db.String(100), unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

class Widget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dashboard_id = db.Column(db.Integer, db.ForeignKey('dashboard.id'), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    config = db.Column(db.Text)  # JSON config
    position = db.Column(db.Text)  # JSON position data
    data_source_id = db.Column(db.Integer, db.ForeignKey('data_source.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Automation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    config = db.Column(db.Text)  # JSON config
    status = db.Column(db.String(20), default='active')
    last_run = db.Column(db.DateTime)
    success_count = db.Column(db.Integer, default=0)
    error_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class DataPoint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    data_source_id = db.Column(db.Integer, db.ForeignKey('data_source.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    data = db.Column(db.Text)  # JSON data
    processed = db.Column(db.Boolean, default=False)

# Routes
@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    if path and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')
@app.route('/api/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        # Check if user exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'User already exists'}), 400
        
        # Create user
        user = User(
            email=data['email'],
            password_hash=data['password'],  # In production, hash this!
            company=data.get('company', ''),
            role=data.get('role', 'user')
        )
        
        db.session.add(user)
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'access_token': access_token,
            'user': {
                'id': user.id,
                'email': user.email,
                'company': user.company,
                'role': user.role
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        user = User.query.filter_by(email=data['email']).first()
        
        if user and user.password_hash == data['password']:  # In production, verify hash!
            access_token = create_access_token(identity=user.id)
            return jsonify({
                'access_token': access_token,
                'user': {
                    'id': user.id,
                    'email': user.email,
                    'company': user.company,
                    'role': user.role
                }
            })
        
        return jsonify({'error': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/kpis')
@jwt_required()
def get_kpis():
    user_id = get_jwt_identity()
    
    # Generate realistic KPI data
    base_revenue = 2450000
    base_customers = 15420
    
    # Add some variance based on time
    import random
    variance = random.uniform(0.95, 1.05)
    
    return jsonify({
        'total_revenue': int(base_revenue * variance),
        'total_customers': int(base_customers * variance),
        'conversion_rate': round(3.2 * variance, 2),
        'avg_order_value': round(159.50 * variance, 2),
        'growth_rate': round((variance - 1) * 100, 1)
    })

@app.route('/api/dashboard/sales')
@jwt_required()
def get_sales_data():
    # Generate realistic sales data
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    data = []
    
    base_value = 80000
    for i, month in enumerate(months):
        # Add seasonal variation and growth trend
        seasonal = 1 + 0.1 * math.sin(i * math.pi / 6)
        growth = 1 + (i * 0.02)
        noise = random.uniform(0.9, 1.1)
        
        sales = int(base_value * seasonal * growth * noise)
        target = 100000
        
        data.append({
            'month': month,
            'sales': sales,
            'target': target,
            'growth': round(((sales - base_value) / base_value) * 100, 1)
        })
    
    return jsonify(data)

@app.route('/api/analytics/insights')
@jwt_required()
def get_ai_insights():
    user_id = get_jwt_identity()
    
    # Default insights
    insights = [
        {
            'type': 'trend',
            'title': 'Revenue Growth Acceleration',
            'description': 'Revenue has increased by 15% over the last quarter, showing strong upward momentum.',
            'confidence': 0.92,
            'impact': 'high',
            'action': 'Monitor closely and prepare for scaling'
        },
        {
            'type': 'anomaly',
            'title': 'Unusual Traffic Spike Detected',
            'description': 'Website traffic increased by 300% on Tuesday, likely due to marketing campaign.',
            'confidence': 0.87,
            'impact': 'medium',
            'action': 'Analyze campaign effectiveness'
        },
        {
            'type': 'prediction',
            'title': 'Sales Forecast Update',
            'description': 'Based on current trends, sales are projected to reach $2.5M next month.',
            'confidence': 0.78,
            'impact': 'high',
            'action': 'Prepare inventory and resources'
        }
    ]
    
    return jsonify(insights)

@app.route('/api/automation/workflows')
@jwt_required()
def get_workflows():
    user_id = get_jwt_identity()
    workflows = Automation.query.filter_by(user_id=user_id).all()
    
    result = []
    for workflow in workflows:
        success_rate = 0
        if workflow.success_count + workflow.error_count > 0:
            success_rate = (workflow.success_count / (workflow.success_count + workflow.error_count)) * 100
        
        result.append({
            'id': workflow.id,
            'name': workflow.name,
            'type': workflow.type,
            'status': workflow.status,
            'success_rate': round(success_rate, 1),
            'last_run': workflow.last_run.isoformat() if workflow.last_run else None,
            'triggers': workflow.success_count + workflow.error_count
        })
    
    return jsonify(result)

@app.route('/api/automation/workflows', methods=['POST'])
@jwt_required()
def create_workflow():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    workflow = Automation(
        user_id=user_id,
        name=data['name'],
        type=data['type'],
        config=json.dumps(data.get('config', {}))
    )
    
    db.session.add(workflow)
    db.session.commit()
    
    return jsonify({'id': workflow.id, 'message': 'Workflow created successfully'})

@app.route('/api/integrations')
@jwt_required()
def get_integrations():
    user_id = get_jwt_identity()
    data_sources = DataSource.query.filter_by(user_id=user_id).all()
    
    result = []
    for ds in data_sources:
        result.append({
            'id': ds.id,
            'name': ds.name,
            'type': ds.type,
            'status': ds.status,
            'last_sync': ds.last_sync.isoformat() if ds.last_sync else None,
            'records': DataPoint.query.filter_by(data_source_id=ds.id).count()
        })
    
    return jsonify(result)

@app.route('/api/integrations', methods=['POST'])
@jwt_required()
def create_integration():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    data_source = DataSource(
        user_id=user_id,
        name=data['name'],
        type=data['type'],
        connection_string=data.get('connection_string', ''),
        config=json.dumps(data.get('config', {}))
    )
    
    db.session.add(data_source)
    db.session.commit()
    
    return jsonify({'id': data_source.id, 'message': 'Integration created successfully'})

@app.route('/api/dashboards')
@jwt_required()
def get_dashboards():
    user_id = get_jwt_identity()
    dashboards = Dashboard.query.filter_by(user_id=user_id).all()
    
    result = []
    for dashboard in dashboards:
        widgets = Widget.query.filter_by(dashboard_id=dashboard.id).all()
        result.append({
            'id': dashboard.id,
            'name': dashboard.name,
            'widget_count': len(widgets),
            'is_public': dashboard.is_public,
            'public_token': dashboard.public_token,
            'created_at': dashboard.created_at.isoformat(),
            'updated_at': dashboard.updated_at.isoformat()
        })
    
    return jsonify(result)

@app.route('/api/dashboards', methods=['POST'])
@jwt_required()
def create_dashboard():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    # Generate public token if dashboard is public
    public_token = None
    if data.get('is_public', False):
        import secrets
        public_token = secrets.token_urlsafe(32)
    
    dashboard = Dashboard(
        user_id=user_id,
        name=data['name'],
        config=json.dumps(data.get('config', {})),
        is_public=data.get('is_public', False),
        public_token=public_token
    )
    
    db.session.add(dashboard)
    db.session.commit()
    
    return jsonify({
        'id': dashboard.id,
        'public_token': public_token,
        'message': 'Dashboard created successfully'
    })

@app.route('/api/widgets/<int:dashboard_id>')
@jwt_required()
def get_widgets(dashboard_id):
    widgets = Widget.query.filter_by(dashboard_id=dashboard_id).all()
    
    result = []
    for widget in widgets:
        result.append({
            'id': widget.id,
            'type': widget.type,
            'config': json.loads(widget.config) if widget.config else {},
            'position': json.loads(widget.position) if widget.position else {},
            'data_source_id': widget.data_source_id
        })
    
    return jsonify(result)

@app.route('/api/widgets', methods=['POST'])
@jwt_required()
def create_widget():
    data = request.get_json()
    
    widget = Widget(
        dashboard_id=data['dashboard_id'],
        type=data['type'],
        config=json.dumps(data.get('config', {})),
        position=json.dumps(data.get('position', {})),
        data_source_id=data.get('data_source_id')
    )
    
    db.session.add(widget)
    db.session.commit()
    
    return jsonify({'id': widget.id, 'message': 'Widget created successfully'})

# Public API for widgets (no auth required)
@app.route('/api/public/dashboard/<token>')
def get_public_dashboard(token):
    dashboard = Dashboard.query.filter_by(public_token=token, is_public=True).first()
    if not dashboard:
        return jsonify({'error': 'Dashboard not found'}), 404
    
    widgets = Widget.query.filter_by(dashboard_id=dashboard.id).all()
    
    result = {
        'name': dashboard.name,
        'widgets': []
    }
    
    for widget in widgets:
        result['widgets'].append({
            'id': widget.id,
            'type': widget.type,
            'config': json.loads(widget.config) if widget.config else {},
            'position': json.loads(widget.position) if widget.position else {}
        })
    
    return jsonify(result)

@app.route('/api/public/widget-data/<int:widget_id>')
def get_public_widget_data(widget_id):
    widget = Widget.query.get(widget_id)
    if not widget:
        return jsonify({'error': 'Widget not found'}), 404
    
    # Check if dashboard is public
    dashboard = Dashboard.query.get(widget.dashboard_id)
    if not dashboard or not dashboard.is_public:
        return jsonify({'error': 'Access denied'}), 403
    
    # Generate sample data based on widget type
    if widget.type == 'kpi':
        return jsonify({
            'value': 2450000,
            'change': '+12.5%',
            'trend': 'up'
        })
    elif widget.type == 'line_chart':
        return jsonify([
            {'x': '2024-01', 'y': 85000},
            {'x': '2024-02', 'y': 92000},
            {'x': '2024-03', 'y': 78000},
            {'x': '2024-04', 'y': 105000},
            {'x': '2024-05', 'y': 98000},
            {'x': '2024-06', 'y': 112000}
        ])
    elif widget.type == 'bar_chart':
        return jsonify([
            {'category': 'Product A', 'value': 400},
            {'category': 'Product B', 'value': 300},
            {'category': 'Product C', 'value': 600},
            {'category': 'Product D', 'value': 800}
        ])
    
    return jsonify({'data': 'No data available'})

# Data ingestion endpoint
@app.route('/api/data/ingest', methods=['POST'])
@jwt_required()
def ingest_data():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    data_source_id = data.get('data_source_id')
    if not data_source_id:
        return jsonify({'error': 'data_source_id required'}), 400
    
    # Verify data source belongs to user
    data_source = DataSource.query.filter_by(id=data_source_id, user_id=user_id).first()
    if not data_source:
        return jsonify({'error': 'Data source not found'}), 404
    
    # Store data points
    for item in data.get('data', []):
        data_point = DataPoint(
            data_source_id=data_source_id,
            data=json.dumps(item)
        )
        db.session.add(data_point)
    
    # Update last sync
    data_source.last_sync = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': f'Ingested {len(data.get("data", []))} data points'})

# Initialize database
with app.app_context():
    db.create_all()
    
    # Create sample data if none exists
    if User.query.count() == 0:
        # Create demo user
        demo_user = User(
            email='demo@matika.ai',
            password_hash='demo123',
            company='Matika AI Demo',
            role='admin'
        )
        db.session.add(demo_user)
        db.session.commit()
        
        # Create sample data source
        sample_ds = DataSource(
            user_id=demo_user.id,
            name='Sample Sales Data',
            type='database',
            connection_string='sqlite:///sample.db',
            status='active'
        )
        db.session.add(sample_ds)
        
        # Create sample automation
        sample_automation = Automation(
            user_id=demo_user.id,
            name='Anomaly Detection & Alert',
            type='anomaly_detection',
            config='{"threshold": 0.95, "email": "alerts@matika.ai"}',
            success_count=156,
            error_count=4
        )
        db.session.add(sample_automation)
        
        db.session.commit()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)

