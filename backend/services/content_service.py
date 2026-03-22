"""SignalForge - Content Generation Service (Turkish-focused)"""
import os
import asyncio
from datetime import datetime
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

from database import (
    generated_posts_collection, story_clusters_collection,
    connected_accounts_collection, brands_collection
)
from models import (
    GeneratedPost, ContentVariant, StoryCluster, ConnectedAccount,
    Brand, Platform, ItemStatus, generate_uuid
)

load_dotenv()

# LLM Integration
try:
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False
    print("Warning: emergentintegrations not available")


class ContentGenerationService:
    """Türkçe içerik üretim servisi"""
    
    # Turkish content templates and guidelines
    TURKISH_GUIDELINES = """
    Türkçe içerik kuralları:
    - Doğal ve akıcı Türkçe kullan
    - Robotik dil kullanma
    - Gerçekçi ve bilgilendirici ol
    - Abartma ve clickbait'ten kaçın
    - Kaynak bilgisini koru
    - Türk okuyucuya hitap et
    """
    
    X_POST_SYSTEM_PROMPT = """Sen profesyonel bir Türk haber editörüsün. X (Twitter) platformu için kısa, etkili ve bilgilendirici postlar yazıyorsun.

Kurallar:
- Maksimum 280 karakter
- Güçlü açılış cümlesi
- Gerçeklere sadık kal
- Clickbait kullanma
- 1-3 alakalı hashtag (isteğe bağlı)
- Emoji kullanımı minimal ve yerinde olmalı
- Link için yer bırak
"""
    
    X_THREAD_SYSTEM_PROMPT = """Sen profesyonel bir Türk haber editörüsün. X (Twitter) platformu için bilgilendirici thread'ler (konu dizisi) yazıyorsun.

Kurallar:
- Her tweet maksimum 280 karakter
- İlk tweet dikkat çekici olmalı
- Mantıksal akış: ne oldu → neden önemli → detaylar → sonuç
- Her tweet kendi başına anlamlı olmalı
- 3-7 tweet arası ideal
- Son tweet'te özet veya çağrı olmalı
"""
    
    EDITORIAL_SUMMARY_PROMPT = """Sen deneyimli bir Türk haber editörüsün. Verilen haber içeriğinden özet ve analiz çıkar.

Görevlerin:
1. Nötr haber özeti (2-3 cümle)
2. Sosyal medya için cesur özet (1-2 cümle, dikkat çekici)
3. Kısa uyarı özeti (1 cümle, acil ton)
4. Bağlam özeti (neden önemli, 1-2 cümle)

Gerçeklere sadık kal, abartma.
"""
    
    @staticmethod
    async def get_llm_chat(session_id: str, system_message: str) -> Optional[Any]:
        """LLM chat instance oluştur"""
        if not LLM_AVAILABLE:
            return None
        
        api_key = os.getenv("EMERGENT_LLM_KEY")
        if not api_key:
            return None
        
        chat = LlmChat(
            api_key=api_key,
            session_id=session_id,
            system_message=system_message
        )
        chat.with_model("openai", "gpt-5.2")
        return chat
    
    @staticmethod
    async def generate_editorial_summaries(cluster: StoryCluster) -> Dict[str, str]:
        """Editoryal özetler üret"""
        chat = await ContentGenerationService.get_llm_chat(
            f"editorial-{cluster.id}",
            ContentGenerationService.EDITORIAL_SUMMARY_PROMPT
        )
        
        if not chat:
            # Fallback: use cluster's existing summary
            return {
                "neutral": cluster.summary or cluster.title,
                "bold": cluster.title,
                "alert": cluster.title,
                "context": f"Bu haber {cluster.main_category.value} kategorisinde."
            }
        
        prompt = f"""Haber Başlığı: {cluster.title}

Haber Özeti: {cluster.summary or 'Detay yok'}

Kategori: {cluster.main_category.value}
Anahtar Kelimeler: {', '.join(cluster.keywords[:5])}

Lütfen 4 farklı özet üret:
1. Nötr haber özeti
2. Sosyal medya cesur özet
3. Kısa uyarı özeti
4. Bağlam özeti

JSON formatında yanıtla: {{"neutral": "...", "bold": "...", "alert": "...", "context": "..."}}"""
        
        try:
            response = await chat.send_message(UserMessage(text=prompt))
            # Parse JSON response
            import json
            # Try to extract JSON from response
            if '{' in response and '}' in response:
                json_str = response[response.find('{'):response.rfind('}')+1]
                return json.loads(json_str)
        except Exception as e:
            print(f"LLM editorial summary error: {e}")
        
        return {
            "neutral": cluster.summary or cluster.title,
            "bold": cluster.title,
            "alert": cluster.title,
            "context": f"Bu haber {cluster.main_category.value} kategorisinde."
        }
    
    @staticmethod
    async def generate_x_post(
        cluster: StoryCluster,
        account: ConnectedAccount,
        brand: Brand,
        post_type: str = "single"
    ) -> GeneratedPost:
        """X (Twitter) postu üret"""
        
        # Get editorial summaries first
        summaries = await ContentGenerationService.generate_editorial_summaries(cluster)
        
        if post_type == "thread":
            return await ContentGenerationService._generate_x_thread(
                cluster, account, brand, summaries
            )
        
        # Single post generation
        chat = await ContentGenerationService.get_llm_chat(
            f"x-post-{cluster.id}-{account.id}",
            ContentGenerationService.X_POST_SYSTEM_PROMPT
        )
        
        main_text = ""
        hook_line = ""
        hashtags = []
        variants = []
        
        if chat:
            prompt = f"""Haber: {cluster.title}

Özet: {summaries.get('bold', cluster.summary)}

Kategori: {cluster.main_category.value}
Marka Sesi: {brand.voice.tone}, {brand.voice.style}
Hedef Kitle: {account.target_audience}

Bu haber için bir X (Twitter) postu yaz. 
Hashtag sayısı: {account.default_hashtag_count}

JSON formatında yanıtla:
{{
    "main_text": "Ana post metni (maks 250 karakter, link için yer bırak)",
    "hook_line": "Açılış cümlesi",
    "hashtags": ["hashtag1", "hashtag2"],
    "cta": "Call to action (opsiyonel)"
}}"""
            
            try:
                response = await chat.send_message(UserMessage(text=prompt))
                import json
                if '{' in response and '}' in response:
                    json_str = response[response.find('{'):response.rfind('}')+1]
                    data = json.loads(json_str)
                    main_text = data.get("main_text", cluster.title)
                    hook_line = data.get("hook_line", main_text[:50])
                    hashtags = data.get("hashtags", [])
                    
                    # Generate variants
                    variants.append(ContentVariant(
                        variant_id=generate_uuid(),
                        variant_type="hook",
                        content=hook_line
                    ))
            except Exception as e:
                print(f"X post generation error: {e}")
        
        if not main_text:
            # Fallback
            main_text = f"{summaries.get('bold', cluster.title)}"
            hook_line = cluster.title[:100]
            hashtags = [f"#{kw.replace(' ', '')}" for kw in cluster.keywords[:3]]
        
        # Create generated post
        post = GeneratedPost(
            id=generate_uuid(),
            cluster_id=cluster.id,
            account_id=account.id,
            workspace_id=cluster.workspace_id,
            brand_id=account.brand_id,
            platform=Platform.X,
            post_type="single",
            main_text=main_text[:280],
            hook_line=hook_line,
            hashtags=hashtags[:5],
            variants=variants,
            status=ItemStatus.GENERATED,
            generation_metadata={
                "model": "gpt-5.2" if chat else "fallback",
                "summaries": summaries
            }
        )
        
        await generated_posts_collection.insert_one(post.model_dump())
        return post
    
    @staticmethod
    async def _generate_x_thread(
        cluster: StoryCluster,
        account: ConnectedAccount,
        brand: Brand,
        summaries: Dict[str, str]
    ) -> GeneratedPost:
        """X thread üret"""
        chat = await ContentGenerationService.get_llm_chat(
            f"x-thread-{cluster.id}-{account.id}",
            ContentGenerationService.X_THREAD_SYSTEM_PROMPT
        )
        
        thread_posts = []
        hook_line = ""
        hashtags = []
        
        if chat:
            prompt = f"""Haber: {cluster.title}

Detaylı Özet: {summaries.get('neutral', cluster.summary)}
Bağlam: {summaries.get('context', '')}

Kategori: {cluster.main_category.value}
Marka Sesi: {brand.voice.tone}

Bu haber için 4-6 tweet'lik bir thread yaz.
Her tweet maksimum 270 karakter olmalı.

JSON formatında yanıtla:
{{
    "tweets": ["Tweet 1", "Tweet 2", "Tweet 3", ...],
    "hook_line": "İlk tweet'in açılışı",
    "hashtags": ["hashtag1", "hashtag2"]
}}"""
            
            try:
                response = await chat.send_message(UserMessage(text=prompt))
                import json
                if '{' in response and '}' in response:
                    json_str = response[response.find('{'):response.rfind('}')+1]
                    data = json.loads(json_str)
                    thread_posts = data.get("tweets", [])
                    hook_line = data.get("hook_line", "")
                    hashtags = data.get("hashtags", [])
            except Exception as e:
                print(f"X thread generation error: {e}")
        
        if not thread_posts:
            # Fallback thread
            thread_posts = [
                f"🚨 {cluster.title[:250]}",
                f"Detaylar: {summaries.get('neutral', '')[:250]}",
                f"Bağlam: {summaries.get('context', 'Güncel gelişme')[:250]}",
                f"Takipte kalın! #Haber #{cluster.main_category.value}"
            ]
            hook_line = cluster.title[:100]
            hashtags = ["Haber", cluster.main_category.value]
        
        post = GeneratedPost(
            id=generate_uuid(),
            cluster_id=cluster.id,
            account_id=account.id,
            workspace_id=cluster.workspace_id,
            brand_id=account.brand_id,
            platform=Platform.X,
            post_type="thread",
            main_text=thread_posts[0] if thread_posts else cluster.title,
            hook_line=hook_line,
            hashtags=hashtags[:5],
            thread_posts=thread_posts,
            status=ItemStatus.GENERATED,
            generation_metadata={
                "model": "gpt-5.2" if chat else "fallback",
                "thread_count": len(thread_posts),
                "summaries": summaries
            }
        )
        
        await generated_posts_collection.insert_one(post.model_dump())
        return post
    
    @staticmethod
    async def generate_hook_variants(
        cluster: StoryCluster,
        count: int = 3
    ) -> List[ContentVariant]:
        """Hook varyantları üret"""
        chat = await ContentGenerationService.get_llm_chat(
            f"hooks-{cluster.id}",
            "Sen bir sosyal medya uzmanısın. Dikkat çekici açılış cümleleri yazıyorsun."
        )
        
        variants = []
        
        if chat:
            prompt = f"""Haber: {cluster.title}

Bu haber için {count} farklı dikkat çekici açılış cümlesi (hook) yaz.
Her biri farklı bir yaklaşım kullanmalı:
1. Soru ile başlayan
2. Şaşırtıcı gerçek ile başlayan  
3. Duygusal bağlantı kuran

JSON formatında: {{"hooks": ["hook1", "hook2", "hook3"]}}"""
            
            try:
                response = await chat.send_message(UserMessage(text=prompt))
                import json
                if '{' in response and '}' in response:
                    json_str = response[response.find('{'):response.rfind('}')+1]
                    data = json.loads(json_str)
                    for i, hook in enumerate(data.get("hooks", [])):
                        variants.append(ContentVariant(
                            variant_id=generate_uuid(),
                            variant_type="hook",
                            content=hook,
                            metadata={"style": ["question", "fact", "emotional"][i] if i < 3 else "other"}
                        ))
            except Exception as e:
                print(f"Hook variants error: {e}")
        
        if not variants:
            # Fallback variants
            variants = [
                ContentVariant(
                    variant_id=generate_uuid(),
                    variant_type="hook",
                    content=cluster.title,
                    metadata={"style": "original"}
                )
            ]
        
        return variants
    
    @staticmethod
    async def get_generated_posts(
        workspace_id: str,
        status: Optional[ItemStatus] = None,
        platform: Optional[Platform] = None,
        limit: int = 50
    ) -> List[GeneratedPost]:
        """Üretilen postları getir"""
        query = {"workspace_id": workspace_id}
        if status:
            query["status"] = status.value
        if platform:
            query["platform"] = platform.value
        
        docs = await generated_posts_collection.find(query).sort(
            "created_at", -1
        ).limit(limit).to_list(limit)
        
        return [GeneratedPost(**d) for d in docs]
    
    @staticmethod
    async def get_post(post_id: str) -> Optional[GeneratedPost]:
        """Post getir"""
        doc = await generated_posts_collection.find_one({"id": post_id})
        return GeneratedPost(**doc) if doc else None
    
    @staticmethod
    async def update_post_status(
        post_id: str,
        status: ItemStatus,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[GeneratedPost]:
        """Post durumu güncelle"""
        update = {"status": status.value, "updated_at": datetime.utcnow()}
        if metadata:
            update["generation_metadata"] = metadata
        
        await generated_posts_collection.update_one(
            {"id": post_id},
            {"$set": update}
        )
        return await ContentGenerationService.get_post(post_id)
