"""
Database Models
"""

from app import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy import Text
import uuid


class Job(db.Model):
    """Analysis job"""
    __tablename__ = 'jobs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(512), nullable=False)
    filetype = db.Column(db.String(20), nullable=False)
    filesize = db.Column(db.Integer)
    
    status = db.Column(db.String(20), default='QUEUED', nullable=False)
    progress = db.Column(db.Float, default=0.0)
    stage = db.Column(db.String(100))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    
    error = db.Column(Text)
    
    result = db.relationship('Result', backref='job', uselist=False, cascade='all,delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'filetype': self.filetype,
            'filesize': self.filesize,
            'status': self.status,
            'progress': self.progress,
            'stage': self.stage,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'error': self.error
        }


class Result(db.Model):
    """Analysis result"""
    __tablename__ = 'results'
    
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.String(36), db.ForeignKey('jobs.id'), nullable=False, unique=True)
    
    verdict = db.Column(db.String(20), nullable=False)
    overall_score = db.Column(db.Float, nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    
    visual_score = db.Column(db.Float)
    audio_score = db.Column(db.Float)
    sync_score = db.Column(db.Float)
    
    forensic_data = db.Column(JSON)
    
    summary = db.Column(Text)
    explanation = db.Column(Text)
    disclaimer = db.Column(Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    segments = db.relationship('Segment', backref='result', cascade='all,delete-orphan')
    
    def to_dict(self):
        return {
            'job_id': self.job_id,
            'verdict': self.verdict,
            'overall_score': self.overall_score,
            'confidence': self.confidence,
            'visual_score': self.visual_score,
            'audio_score': self.audio_score,
            'sync_score': self.sync_score,
            'forensic_data': self.forensic_data,
            'summary': self.summary,
            'explanation': self.explanation,
            'disclaimer': self.disclaimer,
            'segments': [s.to_dict() for s in self.segments]
        }


class Segment(db.Model):
    """Suspicious segment"""
    __tablename__ = 'segments'
    
    id = db.Column(db.Integer, primary_key=True)
    result_id = db.Column(db.Integer, db.ForeignKey('results.id'), nullable=False)
    
    idx = db.Column(db.Integer)
    start_time = db.Column(db.Float)
    end_time = db.Column(db.Float)
    
    visual_score = db.Column(db.Float)
    audio_score = db.Column(db.Float)
    sync_score = db.Column(db.Float)
    combined_score = db.Column(db.Float)
    
    reason = db.Column(Text)
    
    def to_dict(self):
        return {
            'idx': self.idx,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'visual_score': self.visual_score,
            'audio_score': self.audio_score,
            'sync_score': self.sync_score,
            'combined_score': self.combined_score,
            'reason': self.reason
        }
