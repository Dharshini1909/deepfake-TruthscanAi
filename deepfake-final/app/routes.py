"""
Application Routes
"""

from flask import Blueprint, render_template, request, jsonify, current_app
from werkzeug.utils import secure_filename
from app.models import Job, Result
from app import db
from workers.tasks import analyze_task
import os
import uuid
from pathlib import Path
from datetime import datetime

# Blueprints
main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__)


# ============================================================================
# WEB ROUTES
# ============================================================================

@main_bp.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@main_bp.route('/jobs')
def jobs():
    """Jobs list"""
    jobs = Job.query.order_by(Job.created_at.desc()).limit(50).all()
    return render_template('jobs.html', jobs=jobs)


@main_bp.route('/job/<job_id>')
def job_detail(job_id):
    """Job detail"""
    job = Job.query.get_or_404(job_id)
    return render_template('job_detail.html', job=job)


@main_bp.route('/job/<job_id>/results')
def job_results(job_id):
    """Results page"""
    job = Job.query.get_or_404(job_id)
    if job.status != 'COMPLETED':
        return render_template('job_detail.html', job=job)
    result = Result.query.filter_by(job_id=job_id).first_or_404()
    return render_template('results.html', job=job, result=result)


# ============================================================================
# API ROUTES
# ============================================================================

def allowed_file(filename):
    """Check if file is allowed"""
    if not filename or '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    for exts in current_app.config['ALLOWED_EXTENSIONS'].values():
        if ext in exts:
            return True
    return False


def get_filetype(filename):
    """Get file type"""
    ext = filename.rsplit('.', 1)[1].lower()
    for ftype, exts in current_app.config['ALLOWED_EXTENSIONS'].items():
        if ext in exts:
            return ftype
    return 'unknown'


def save_file(file):
    """Save uploaded file"""
    original = secure_filename(file.filename)
    ext = original.rsplit('.', 1)[1].lower()
    unique = f"{uuid.uuid4().hex}.{ext}"
    
    # Create dated path
    date_path = datetime.now().strftime('%Y/%m/%d')
    upload_dir = Path(current_app.config['UPLOAD_FOLDER']) / date_path
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    filepath = upload_dir / unique
    file.save(str(filepath))
    
    return unique, str(filepath), get_filetype(original), filepath.stat().st_size


@api_bp.route('/analyze', methods=['POST'])
def analyze():
    """Submit analysis"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        # Save file
        filename, filepath, filetype, filesize = save_file(file)
        
        # Create job
        job = Job(
            filename=filename,
            filepath=filepath,
            filetype=filetype,
            filesize=filesize,
            status='QUEUED'
        )
        db.session.add(job)
        db.session.commit()
        
        # Queue task
        analyze_task.delay(job.id)
        
        return jsonify({
            'success': True,
            'job_id': job.id,
            'job': job.to_dict()
        }), 202
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/job/<job_id>/status')
def job_status(job_id):
    """Get job status"""
    job = Job.query.get_or_404(job_id)
    response = job.to_dict()
    if job.status == 'COMPLETED' and job.result:
        response['result'] = job.result.to_dict()
    return jsonify(response)


@api_bp.route('/job/<job_id>/results')
def get_results(job_id):
    """Get results"""
    job = Job.query.get_or_404(job_id)
    if job.status != 'COMPLETED':
        return jsonify({'error': 'Not completed', 'status': job.status}), 400
    result = Result.query.filter_by(job_id=job_id).first_or_404()
    return jsonify({'job': job.to_dict(), 'result': result.to_dict()})


@api_bp.route('/jobs')
def list_jobs():
    """List jobs"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status')
    
    query = Job.query
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(Job.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'jobs': [j.to_dict() for j in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'page': page
    })


@api_bp.route('/stats')
def stats():
    """Get stats"""
    return jsonify({
        'total': Job.query.count(),
        'completed': Job.query.filter_by(status='COMPLETED').count(),
        'processing': Job.query.filter_by(status='PROCESSING').count(),
        'queued': Job.query.filter_by(status='QUEUED').count(),
        'failed': Job.query.filter_by(status='FAILED').count()
    })
