"""
Celery Background Tasks
"""

from app import celery, db
from app.models import Job, Result, Segment
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@celery.task(bind=True, name='workers.tasks.analyze_task')
def analyze_task(self, job_id):
    """Main analysis task"""
    from run import app
    
    with app.app_context():
        try:
            job = Job.query.get(job_id)
            if not job:
                logger.error(f"Job {job_id} not found")
                return
            
            logger.info(f"📊 Starting analysis: {job_id}")
            
            # Update status
            job.status = 'PROCESSING'
            job.started_at = datetime.utcnow()
            job.stage = 'Initializing'
            job.progress = 0.0
            db.session.commit()
            
            # Progress callback
            def update_progress(stage, progress):
                job.stage = stage
                job.progress = progress
                db.session.commit()
                self.update_state(state='PROGRESS', meta={'stage': stage, 'progress': progress})
            
            # Run analysis
            from workers.analyzer import DeepfakeAnalyzer
            analyzer = DeepfakeAnalyzer()
            
            if job.filetype == 'video':
                result_data = analyzer.analyze_video(job.filepath, job_id, update_progress)
            elif job.filetype == 'image':
                result_data = analyzer.analyze_image(job.filepath, job_id, update_progress)
            elif job.filetype == 'audio':
                result_data = analyzer.analyze_audio(job.filepath, job_id, update_progress)
            else:
                raise ValueError(f"Unsupported type: {job.filetype}")
            
            # Save results
            result = Result(
                job_id=job_id,
                verdict=result_data['verdict'],
                overall_score=result_data['overall_score'],
                confidence=result_data['confidence'],
                visual_score=result_data.get('visual_score'),
                audio_score=result_data.get('audio_score'),
                sync_score=result_data.get('sync_score'),
                forensic_data=result_data.get('forensic_data'),
                summary=result_data.get('summary'),
                explanation=result_data.get('explanation'),
                disclaimer=result_data.get('disclaimer')
            )
            db.session.add(result)
            db.session.flush()
            
            # Save segments
            for idx, seg in enumerate(result_data.get('segments', [])):
                segment = Segment(
                    result_id=result.id,
                    idx=idx,
                    start_time=seg.get('start_time'),
                    end_time=seg.get('end_time'),
                    visual_score=seg.get('visual_score'),
                    audio_score=seg.get('audio_score'),
                    sync_score=seg.get('sync_score'),
                    combined_score=seg.get('combined_score'),
                    reason=seg.get('reason')
                )
                db.session.add(segment)
            
            # Update job
            job.status = 'COMPLETED'
            job.completed_at = datetime.utcnow()
            job.progress = 100.0
            job.stage = 'Completed'
            db.session.commit()
            
            logger.info(f"✅ Analysis completed: {job_id} -> {result_data['verdict']}")
            
            return {'status': 'completed', 'job_id': job_id, 'verdict': result_data['verdict']}
            
        except Exception as e:
            logger.error(f"❌ Analysis failed {job_id}: {e}", exc_info=True)
            job.status = 'FAILED'
            job.error = str(e)
            job.completed_at = datetime.utcnow()
            db.session.commit()
            return {'status': 'failed', 'job_id': job_id, 'error': str(e)}
