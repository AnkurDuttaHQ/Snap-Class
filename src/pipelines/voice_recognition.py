from resemblyzer import VoiceEncoder, preprocess_wav
import numpy as np
import io
import librosa
import streamlit as st


@st.cache_resource
def load_voice_encoder():
    """Load and cache the voice recognition model."""
    return VoiceEncoder()


def load_voice_embeddings(audio_byte):
    """Generate a voice embedding from recorded audio."""

    try:
        if not audio_byte:
            raise ValueError("No audio data received.")

        encoder = load_voice_encoder()

        audio, sr = librosa.load(
            io.BytesIO(audio_byte),
            sr=16000,
            mono=True
        )

        if len(audio) == 0:
            raise ValueError("Audio recording is empty.")

        wav = preprocess_wav(audio, source_sr=sr)

        embeddings = encoder.embed_utterance(wav)

        return embeddings.tolist()

    except Exception as e:
        st.error(f"Voice Enrollment Error: {str(e)}")
        return None


def identify_speaker(new_embedding, candidate_dist, threshold=0.65):

    if new_embedding is None or not candidate_dist:
        return None, 0.0

    new_embedding = np.asarray(new_embedding, dtype=np.float32)

    new_norm = np.linalg.norm(new_embedding)

    if new_norm == 0:
        return None, 0.0

    new_embedding = new_embedding / new_norm

    best_sid = None
    best_score = -1.0

    for sid, stored_embeddings in candidate_dist.items():

        if stored_embeddings is None:
            continue

        stored = np.asarray(stored_embeddings, dtype=np.float32)

        if stored.size == 0:
            continue

        stored_norm = np.linalg.norm(stored)

        if stored_norm == 0:
            continue

        stored = stored / stored_norm

        similarity = float(np.dot(new_embedding, stored))

        if similarity > best_score:
            best_score = similarity
            best_sid = sid

    if best_sid is not None and best_score >= threshold:
        return best_sid, best_score

    return None, best_score


def process_bulk_audio(audio_bytes, candidates_dict, threshold=0.65):

    try:
        if not audio_bytes:
            raise ValueError("No audio data received.")

        if not candidates_dict:
            raise ValueError("No registered voice profiles found.")

        encoder = load_voice_encoder()

        audio, sr = librosa.load(
            io.BytesIO(audio_bytes),
            sr=16000,
            mono=True
        )

        if len(audio) == 0:
            raise ValueError("Audio recording is empty.")

        segments = librosa.effects.split(audio, top_db=30)

        identified_results = {}

        for start, end in segments:

            if (end - start) < sr * 0.5:
                continue

            segment_audio = audio[start:end]

            wav = preprocess_wav(
                segment_audio,
                source_sr=sr
            )

            embeddings = encoder.embed_utterance(wav)

            sid, score = identify_speaker(
                embeddings,
                candidates_dict,
                threshold
            )

            if sid is not None:

                if (
                    sid not in identified_results
                    or score > identified_results[sid]
                ):
                    identified_results[sid] = score

        return identified_results

    except Exception as e:
        st.error(f"Bulk Voice Processing Error: {str(e)}")
        return {}
