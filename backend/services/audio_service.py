"""SignalForge - Audio/Voice Service (Architecture Ready)"""
import os
from datetime import datetime
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

from database import generated_audio_collection
from models import (
    GeneratedAudio, StoryCluster, VoiceStyle, ContentCategory, generate_uuid
)

load_dotenv()


class AudioService:
    """Ses/Seslendirme servisi - Mimari hazır"""
    
    # Voice style mappings for Turkish content
    VOICE_CONFIGS = {
        VoiceStyle.NEUTRAL: {
            "pace": "normal",
            "tone": "informative",
            "emphasis": "balanced"
        },
        VoiceStyle.ENERGETIC: {
            "pace": "fast",
            "tone": "excited",
            "emphasis": "high"
        },
        VoiceStyle.CALM: {
            "pace": "slow",
            "tone": "soothing",
            "emphasis": "low"
        },
        VoiceStyle.URGENT: {
            "pace": "fast",
            "tone": "serious",
            "emphasis": "high"
        },
        VoiceStyle.AUTHORITATIVE: {
            "pace": "measured",
            "tone": "confident",
            "emphasis": "strong"
        },
        VoiceStyle.WITTY: {
            "pace": "varied",
            "tone": "playful",
            "emphasis": "dynamic"
        },
        VoiceStyle.DOCUMENTARY: {
            "pace": "measured",
            "tone": "narrative",
            "emphasis": "storytelling"
        }
    }
    
    # Duration templates for different formats
    DURATION_TEMPLATES = {
        "short": 15,   # 15 seconds
        "medium": 30,  # 30 seconds
        "standard": 45,  # 45 seconds
        "long": 60     # 60 seconds
    }
    
    # Music mood recommendations by category
    MUSIC_MOODS = {
        ContentCategory.POLITICS: "professional, news, serious",
        ContentCategory.WORLD: "international, global, news",
        ContentCategory.TECH: "futuristic, electronic, modern",
        ContentCategory.FINANCE: "corporate, confident, dynamic",
        ContentCategory.SPORTS: "energetic, exciting, upbeat",
        ContentCategory.ENTERTAINMENT: "trendy, pop, vibrant",
        ContentCategory.HEALTH: "calming, wellness, hopeful",
        ContentCategory.SCIENCE: "wonder, discovery, ambient",
        ContentCategory.LOCAL: "community, warm, friendly",
        ContentCategory.OTHER: "neutral, news, professional"
    }
    
    @staticmethod
    def recommend_audio_strategy(
        cluster: StoryCluster,
        platform: str = "x"
    ) -> Dict[str, Any]:
        """Ses stratejisi öner"""
        category = cluster.main_category
        
        # Determine if voice is recommended
        voice_recommended = platform in ["instagram", "tiktok"]
        
        # Determine voice style based on category
        if category in [ContentCategory.POLITICS, ContentCategory.WORLD]:
            recommended_voice = VoiceStyle.AUTHORITATIVE
        elif category in [ContentCategory.SPORTS, ContentCategory.ENTERTAINMENT]:
            recommended_voice = VoiceStyle.ENERGETIC
        elif category == ContentCategory.HEALTH:
            recommended_voice = VoiceStyle.CALM
        elif category == ContentCategory.TECH:
            recommended_voice = VoiceStyle.NEUTRAL
        else:
            recommended_voice = VoiceStyle.NEUTRAL
        
        return {
            "voice_recommended": voice_recommended,
            "voice_style": recommended_voice.value,
            "voice_config": AudioService.VOICE_CONFIGS[recommended_voice],
            "music_mood": AudioService.MUSIC_MOODS.get(category, "neutral"),
            "suggested_duration": AudioService.DURATION_TEMPLATES["medium"],
            "subtitle_recommended": True,
            "platform_notes": AudioService._get_platform_notes(platform)
        }
    
    @staticmethod
    def _get_platform_notes(platform: str) -> str:
        """Platform özel notlar"""
        notes = {
            "x": "X'te ses genellikle kapalı. Altyazı öncelikli.",
            "instagram": "Reels için ses kritik. Trend müzik veya orijinal narration.",
            "tiktok": "Ses deneyimin temel parçası. Hızlı tempo, güçlü açılış."
        }
        return notes.get(platform, "Platforma özel strateji belirlenmedi.")
    
    @staticmethod
    async def generate_voiceover_script(
        cluster: StoryCluster,
        duration_seconds: int = 30,
        voice_style: VoiceStyle = VoiceStyle.NEUTRAL
    ) -> GeneratedAudio:
        """Seslendirme scripti üret"""
        # Calculate approximate word count (Turkish: ~2.5 words/second)
        _ = int(duration_seconds * 2.5)  # Reserved for future use
        
        # Generate script structure
        script_parts = []
        
        # Opening hook (first 3-5 seconds)
        script_parts.append({
            "type": "hook",
            "duration": 4,
            "text": f"[Açılış - dikkat çekici] {cluster.title[:100]}",
            "emphasis": "high"
        })
        
        # Main content (middle section)
        main_duration = duration_seconds - 10
        script_parts.append({
            "type": "main",
            "duration": main_duration,
            "text": f"[Ana içerik] {cluster.summary or 'Detaylar...'}",
            "emphasis": "normal"
        })
        
        # Closing (last 5-6 seconds)
        script_parts.append({
            "type": "closing",
            "duration": 6,
            "text": "[Kapanış - CTA] Takipte kalın, haberleri kaçırmayın.",
            "emphasis": "medium"
        })
        
        # Generate subtitle timing
        subtitle_timing = []
        current_time = 0
        for part in script_parts:
            subtitle_timing.append({
                "start": current_time,
                "end": current_time + part["duration"],
                "text": part["text"],
                "type": part["type"]
            })
            current_time += part["duration"]
        
        # Create retention cues
        retention_cues = [
            {"time": 0, "type": "hook", "action": "attention_grab"},
            {"time": duration_seconds * 0.3, "type": "revelation", "action": "key_fact"},
            {"time": duration_seconds * 0.7, "type": "payoff", "action": "main_insight"},
            {"time": duration_seconds - 3, "type": "cta", "action": "call_to_action"}
        ]
        
        full_script = " ".join([p["text"] for p in script_parts])
        
        audio_record = GeneratedAudio(
            id=generate_uuid(),
            cluster_id=cluster.id,
            workspace_id=cluster.workspace_id,
            audio_type="voiceover_script",
            voice_style=voice_style,
            script=full_script,
            duration_seconds=duration_seconds,
            pace_recommendation=AudioService.VOICE_CONFIGS[voice_style]["pace"],
            music_mood=AudioService.MUSIC_MOODS.get(cluster.main_category, "neutral"),
            retention_cues=retention_cues,
            subtitle_timing=subtitle_timing
        )
        
        await generated_audio_collection.insert_one(audio_record.model_dump())
        return audio_record
    
    @staticmethod
    async def generate_subtitle_script(
        cluster: StoryCluster,
        duration_seconds: int = 30
    ) -> GeneratedAudio:
        """Altyazı scripti üret"""
        # For text-led content (especially X)
        # Create timed subtitle segments
        
        segment_duration = 3  # 3 seconds per segment
        segment_count = duration_seconds // segment_duration
        
        subtitle_timing = []
        
        # Split title and summary into segments
        title_words = cluster.title.split()
        summary_words = (cluster.summary or "").split()
        all_words = title_words + summary_words
        
        words_per_segment = max(5, len(all_words) // segment_count)
        
        for i in range(segment_count):
            start_idx = i * words_per_segment
            end_idx = min(start_idx + words_per_segment, len(all_words))
            segment_text = " ".join(all_words[start_idx:end_idx])
            
            if segment_text:
                subtitle_timing.append({
                    "start": i * segment_duration,
                    "end": (i + 1) * segment_duration,
                    "text": segment_text,
                    "style": "bold" if i == 0 else "normal"
                })
        
        audio_record = GeneratedAudio(
            id=generate_uuid(),
            cluster_id=cluster.id,
            workspace_id=cluster.workspace_id,
            audio_type="subtitle_script",
            voice_style=VoiceStyle.NEUTRAL,
            script=cluster.title,
            duration_seconds=duration_seconds,
            pace_recommendation="normal",
            subtitle_timing=subtitle_timing
        )
        
        await generated_audio_collection.insert_one(audio_record.model_dump())
        return audio_record
    
    @staticmethod
    async def get_audio_records(
        workspace_id: str,
        cluster_id: Optional[str] = None,
        limit: int = 50
    ) -> List[GeneratedAudio]:
        """Ses kayıtlarını getir"""
        query = {"workspace_id": workspace_id}
        if cluster_id:
            query["cluster_id"] = cluster_id
        
        docs = await generated_audio_collection.find(query).sort(
            "created_at", -1
        ).limit(limit).to_list(limit)
        
        return [GeneratedAudio(**d) for d in docs]
