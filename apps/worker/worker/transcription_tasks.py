from celery import Task
from worker.celery_app import celery_app
import os
import boto3
import tempfile
import numpy as np
from app.database import SessionLocal
from app.models import Job, MediaAsset, Track, Transcription
from uuid import UUID
from basicpitch import ICASSP_2022_MODEL_PATH
from basicpitch.inference import predict
from basicpitch.note_creation import model_output_to_notes
import pretty_midi
from music21 import stream, note, tempo, meter, key

def get_s3_client():
    """Get S3 client"""
    endpoint = os.getenv("S3_ENDPOINT")
    access_key = os.getenv("S3_ACCESS_KEY", "")
    secret_key = os.getenv("S3_SECRET_KEY", "")
    
    if endpoint:
        return boto3.client(
            's3',
            endpoint_url=endpoint,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
    else:
        return boto3.client('s3')

@celery_app.task(name="transcribe_stem", bind=True)
def transcribe_stem_task(self: Task, job_id: str, track_id: str, stem_asset_id: str):
    """
    Transcribe a stem to MIDI and MusicXML.
    """
    db = SessionLocal()
    s3_client = get_s3_client()
    bucket = os.getenv("S3_BUCKET", "songscribe-dev")
    
    try:
        # Get track and asset
        track = db.query(Track).filter(Track.id == UUID(track_id)).first()
        if not track:
            return {"error": "Track not found"}
        
        stem_asset = db.query(MediaAsset).filter(MediaAsset.id == UUID(stem_asset_id)).first()
        if not stem_asset:
            return {"error": "Stem asset not found"}
        
        # Get job
        job = db.query(Job).filter(Job.id == UUID(job_id)).first()
        if not job:
            return {"error": "Job not found"}
        
        # Download stem
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_stem:
            stem_path = tmp_stem.name
            s3_client.download_fileobj(bucket, stem_asset.url, tmp_stem)
        
        # Transcribe with BasicPitch
        model_output, midi_data, note_events = predict(stem_path)
        
        # Convert to MIDI using pretty_midi
        midi_file = pretty_midi.PrettyMIDI()
        instrument = pretty_midi.Instrument(program=0)  # Acoustic Grand Piano
        
        for note_event in note_events.itertuples():
            midi_note = pretty_midi.Note(
                velocity=int(note_event.amplitude * 127) if hasattr(note_event, 'amplitude') else 80,
                pitch=int(note_event.pitch_midi),
                start=note_event.start_time,
                end=note_event.end_time
            )
            instrument.notes.append(midi_note)
        
        midi_file.instruments.append(instrument)
        
        # Save MIDI
        midi_path = stem_path.replace('.wav', '.mid')
        midi_file.write(midi_path)
        
        # Upload MIDI
        midi_key = f"{stem_asset.url.rsplit('/', 1)[0]}/transcription.mid"
        with open(midi_path, 'rb') as f:
            s3_client.upload_fileobj(f, bucket, midi_key)
        
        # Create MIDI asset
        midi_asset = MediaAsset(
            project_id=stem_asset.project_id,
            type="output",
            kind="midi",
            url=midi_key,
            meta={"track": track.name}
        )
        db.add(midi_asset)
        db.commit()
        db.refresh(midi_asset)
        
        # Convert to MusicXML using music21
        score = stream.Score()
        part = stream.Part()
        
        # Add tempo (estimate from MIDI or default)
        tempo_mark = tempo.MetronomeMark(number=120)
        score.append(tempo_mark)
        
        # Add time signature
        time_sig = meter.TimeSignature('4/4')
        score.append(time_sig)
        
        # Add key signature
        key_sig = key.KeySignature(0)  # C major
        score.append(key_sig)
        
        # Convert MIDI notes to music21 notes
        for midi_note in instrument.notes:
            n = note.Note(midi_note.pitch)
            n.offset = midi_note.start
            n.duration.quarterLength = midi_note.end - midi_note.start
            n.volume.velocity = midi_note.velocity
            part.append(n)
        
        score.append(part)
        
        # Save MusicXML
        xml_path = stem_path.replace('.wav', '.musicxml')
        score.write('musicxml', xml_path)
        
        # Upload MusicXML
        xml_key = f"{stem_asset.url.rsplit('/', 1)[0]}/transcription.musicxml"
        with open(xml_path, 'rb') as f:
            s3_client.upload_fileobj(f, bucket, xml_key)
        
        # Create MusicXML asset
        xml_asset = MediaAsset(
            project_id=stem_asset.project_id,
            type="output",
            kind="musicxml",
            url=xml_key,
            meta={"track": track.name}
        )
        db.add(xml_asset)
        db.commit()
        db.refresh(xml_asset)
        
        # Create transcription record
        transcription = Transcription(
            track_id=track.id,
            midi_asset_id=midi_asset.id,
            musicxml_asset_id=xml_asset.id,
            meta={
                "tempo": 120,
                "key": "C major",
                "note_count": len(instrument.notes)
            }
        )
        db.add(transcription)
        db.commit()
        
        # Cleanup
        os.unlink(stem_path)
        os.unlink(midi_path)
        os.unlink(xml_path)
        
        return {
            "status": "done",
            "midi_asset_id": str(midi_asset.id),
            "xml_asset_id": str(xml_asset.id)
        }
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()
