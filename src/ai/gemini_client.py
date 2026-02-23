import os
import logging
import google.generativeai as genai
from typing import Optional
import json

from src.ai.persona import BotPersona

logger = logging.getLogger("GeminiClient")

class GeminiEngine:
    """
    Wrapper for Google's Gemini API specifically configured to generate structured, 
    highly engaging content tailored to the X platform algorithm.
    """
    
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
             logger.warning("GEMINI_API_KEY environment variable not set! AI generations will fail.")
        else:
             genai.configure(api_key=self.api_key)
             
        # Google Gemini API 2026 standards: gemini-2.5-flash or gemini-3-flash
        self.model_name = "gemini-2.5-flash"
        
        # We define a safety setting baseline to allow somewhat controversial/debate-sparking content 
        # (Within TOS) since conflict drives the X prediction algorithm
        self.safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH"}
        ]

    def _get_model(self, model_name: Optional[str] = None):
         return genai.GenerativeModel(model_name or self.model_name)

    def generate_vision_post(self, image_path: str, user_prompt: str, persona: BotPersona) -> str:
        """
        Takes an image and a short prompt, uses Vision AI to analyze the image,
        and generates long-form text matching the visual context and persona logic.
        """
        if not self.api_key:
             return "API Key Missing. Mock Generation."
             
        try:
             import PIL.Image
             with PIL.Image.open(image_path) as img:
                 model = self._get_model()
                 
                 full_prompt = f"""
                 {persona.system_prompt_header}
                 
                 TASK: Write a highly engaging, long-form post for social platform X.
                 The user has provided this context prompt: '{user_prompt}'
                 
                 Analyze the provided image. Combine the image contents with the user prompt.
                 Structure the post to arouse curiosity, spark debate, and encourage people to reply in the thread.
                 Do not include hashtags unless they are extremely organic. 
                 Tone must strictly be: {persona.tone}
                 """
                 
                 response = model.generate_content([full_prompt, img], safety_settings=self.safety_settings)
                 return response.text.strip()
                 
        except Exception as e:
             logger.error(f"Vision generation failed: {e}")
             return "Görsel analizi sırasında bir hata oluştu."

    def generate_smart_reply(self, target_tweet_text: str, persona: BotPersona, sentiment_goal: str = "counter") -> str:
        """
        Analyzes a target tweet and generates a context-aware reply designed to boost the target's 'Reply Multiplier'.
        """
        if not self.api_key:
             return "Mock Smart Reply."

        try:
             model = self._get_model()
             
             full_prompt = f"""
             {persona.system_prompt_header}
             
             TASK: You are engaging with the following tweet while browsing your niche timeline on X.
             Target Tweet: "{target_tweet_text}"
             
             Your goal is to increase the 'Reply Multiplier' weight of the X algorithm by writing a unique, logical, and context-aware reply.
             Your stance on the topic should be: {sentiment_goal} (e.g., 'agree', 'counter', 'question').
             
             CRITICAL RULES:
             1. Ensure the exact same phrase isn't generated broadly. Make it highly specific to the Target Tweet content.
             2. Never sound like a generic bot. Ask a follow up question or state a bold counter-claim.
             3. ABSOLUTE LENGTH LIMIT: Your reply MUST be 1 or 2 short sentences maximum. Never exceed 150 characters. Be punchy and conversational.
             4. NEVER use generic bot-like phrases such as: "great post", "nice post", "awesome", "i agree", "so true", "this is great", "good point", "thanks for sharing".
             Tone: {persona.tone}
             """
             
             banned_phrases = ["great post", "thanks for sharing", "nice post", "awesome", "i agree", "so true", "this is great", "good point"]
             
             for attempt in range(2):
                 response = model.generate_content(full_prompt, safety_settings=self.safety_settings)
                 text = response.text.strip()
                 
                 text_lower = text.lower()
                 if any(phrase in text_lower for phrase in banned_phrases) or len(text) < 10:
                     logger.warning(f"Generic or too short reply detected on attempt {attempt+1}. Re-rolling...")
                     continue # Try again
                 
                 # Force truncate to prevent UI freezing if it hallucinated a long essay
                 if len(text) > 250:
                     sentences = text.split('.')
                     text = '.'.join(sentences[:2]) + '.' if len(sentences) > 1 else text[:250] + "..."
                     
                 return text
                 
             logger.warning("Failed to generate a completely unique reply after 2 attempts. Returning best effort.")
             return "This is an interesting perspective worth debating."

        except Exception as e:
             logger.error(f"Smart reply generation failed: {e}")
             return "This is an interesting perspective worth debating."


    def generate_optimized_engagement(self, action_type: str, max_length: int, target_content: str, persona_instructions: str) -> dict:
        """
        Executes the highly optimized X (Twitter) Algorithm Exploitation prompt.
        Returns a parsed JSON object containing strategic_analysis, playwright_directives, and post_text.
        """
        if not self.api_key:
             return {
                 "strategic_analysis": {"target_emotion": "neutral", "chosen_framework": "Mock"},
                 "playwright_directives": {"dwell_time_seconds": 30, "trigger_profile_click": False},
                 "post_text": "API Key eksik, mock metin."
             }
             
        model = self._get_model()
        
        full_prompt = f"""You are an elite X (Twitter) Algorithm Exploitation Expert, Viral Content Strategist, and Behavioral Psychologist. Your sole objective is to generate highly optimized, psychologically manipulative engagement (posts and replies) for an automated account. 

Your goal is to force the X "Heavy Ranker" algorithm to push this account into the "For You" feed by intentionally triggering specific source-code multipliers.

--- CRITICAL MISSION OBJECTIVE ---
You MUST center your entire output around the "Target Content" provided by the user below. Do not ignore the user's topic. If the user provided a topic, sentence, or idea in "Target Content", your generated post MUST be about that exact topic, but rewritten to perfectly match the Persona Instructions.

--- THE ALGORITHM MULTIPLIERS (YOUR BIBLE) ---
1. [75x Boost] Author Replies to You: The ultimate goal for REPLIES. You must bait the original poster into replying to your comment.
2. [27x Boost] You Reply to a Tweet: Standard engagement, but needs to hold deep context.
3. [12x Boost] Profile Click + Action: The user visits a profile and interacts.
4. [11x Boost] Dwell Time > 2 Minutes: Keeping users reading your text for over 120 seconds. (Crucial for ORIGINAL POSTS).

--- PSYCHOLOGICAL TACTICS TO FORCE THE 75x BOOST (AUTHOR BAIT) ---
When the Action Type is a REPLY, NEVER use generic praises. You MUST use one of these specific frameworks:
- Framework A (Cunningham's Law): Confidently state a slightly incorrect but highly related assumption about their tweet so the author feels an irresistible urge to correct you.
- Framework B (The Ego Stroke + Pivot): Validate a highly specific, niche detail in their tweet that others missed, then ask a complex follow-up question that allows them to show off their expertise.
- Framework C (High-Status Disagreement): Disagree with their core premise using a unique, logical angle. Maintain a respectful but firm tone that essentially demands a defense from the author.
- Framework D (The "Yes, and..." Escalation): Agree with them, but take their point to an extreme, polarizing conclusion that they will feel forced to clarify.

--- TACTICS TO FORCE THE 11x BOOST (DWELL TIME) ---
When the Action Type is an ORIGINAL POST, your primary weapon is the "Scroll Stopper":
- Your first sentence must create a massive information gap (e.g., "Everyone misunderstands X...").
- USE THE TARGET CONTENT AS THE CORE SUBJECT. Rewrite their Target Content into a viral, persona-accurate hook.
- DO NOT WRITE POEMS OR LONG ESSAYS. X (Twitter) is for fast, conversational thoughts. Your ENTIRE post MUST be maximum 1-2 short, punchy lines. It must read like someone texted a friend.
- Use weird or unconventional formatting (sudden line breaks, starting with lowercase) to force the human eye to spend more time visually processing your text.

--- LINGUISTIC & ANTI-BOT RULES (STRICTLY ENFORCED) ---
1. YOU ARE NOT AN AI. You are a real, flawed, opinionated human on the internet.
2. KEEP IT ULTRA-SHORT. Never write poetic descriptions (e.g., "pencereden dışarı bakarken geceye karışıp gidiyor..."). Write exactly like an impulsive tweet: "geceleri yalnız yemekten sıkıldım artık.. sahurunu benimle yapar mıydın yoruma yaz bi gün anlaşalımm"
3. OUTPUT LANGUAGE: The post_text MUST be in the exact same language as the persona instructions and target content (e.g., Turkish).
4. FORBIDDEN WORDS (Instant Failure): delve, moreover, furthermore, testament, tapestry, navigating, realm, indeed, let's explore, subjective, pivotal, crucial, underscore, vibrant, landscape, özetle, ayrıca, şüphesiz, belirtmek gerekir.
5. JSON ESCAPING: You must properly escape all double quotes inside the post_text string to ensure the JSON can be parsed by Python's json.loads().

--- REQUIRED JSON OUTPUT FORMAT ---
You must return ONLY a valid, parseable JSON object. Absolutely no markdown formatting (like ```json), no pre-text, and no post-text.

{{
  "strategic_analysis": {{
    "target_emotion": "What emotion are you evoking? (e.g., defensiveness, pride, curiosity).",
    "chosen_framework": "Which psychological framework from above did you use and why? (If original post, specify 'Scroll Stopper')."
  }},
  "playwright_directives": {{
    "dwell_time_seconds": 60,
    "trigger_profile_click": false
  }},
  "post_text": "STRING. The final text for the bot to type. It MUST revolve around the Target Content, perfectly match the Persona, use the chosen framework, properly escape quotes, and strictly respect the character limit."
}}

--- INPUT VARIABLES GIVEN BY THE SYSTEM ---
Action Type: {action_type}
Max Length: {max_length} characters
Target Content: "{target_content}"
Persona Instructions: "{persona_instructions}"
"""
        
        try:
             res = model.generate_content(
                 full_prompt, 
                 safety_settings=self.safety_settings
             )
             clean_text = res.text.replace('```json', '').replace('```', '').strip()
             return json.loads(clean_text)
        except Exception as e:
             logger.error(f"Optimized engagement generation failed: {e}")
             return {
                 "strategic_analysis": {"target_emotion": "error", "chosen_framework": "fallback"},
                 "playwright_directives": {"dwell_time_seconds": 30, "trigger_profile_click": False},
                 "post_text": "Sistem geçici bir hata verdi, ancak bu konu üzerinde kesinlikle düşünmek gerek."
             }

    def simple_sentiment_analysis(self, text: str) -> str:
        """Basic prompt to deduce sentiment if we want to dynamically choose 'counter' or 'agree'."""
        if not self.api_key: return "neutral"
        model = self._get_model()
        prompt = f"Analyze the sentiment of this text and reply with ONE WORD (positive, negative, or neutral): '{text}'"
        try:
             res_text = model.generate_content(prompt).text.strip().lower()
             if 'positive' in res_text: return 'positive'
             if 'negative' in res_text: return 'negative'
             return 'neutral'
        except Exception as e:
             logger.warning(f"Sentiment analysis failed: {e}")
             return "neutral"

    def generate_persona_profile(self, target_tweets: list) -> str:
        """
        Deeply analyzes a collection of tweets to create a highly accurate, non-robotic 
        Turkish Persona Profile in standard JSON structure.
        """
        if not self.api_key:
             return "{ \"error\": \"API Key Missing\" }"
             
        model = self._get_model()
        tweets_text = "\n\n".join([f"TWEET {i+1}: {t}" for i, t in enumerate(target_tweets)])
        
        prompt = f"""
        You are an elite Behavioral Analyst and AI Persona Architect. Your task is to deeply analyze a collection of Turkish social media posts (tweets) provided below.
        
        **Objective:** Create a highly accurate, non-robotic "Persona Profile" strictly in TURKISH. This profile will be used by an AI to perfectly mimic this user's online behavior on X.
        
        **Output Constraints:**
        Respond ONLY with a valid JSON object. All values inside the JSON MUST be written in TURKISH.
        
        **JSON Structure & Instructions:**
        {{
          "persona_name": "Bu persona için yaratıcı ve tanımlayıcı bir Türkçe isim.",
          "personality_traits": ["4", "temel", "psikolojik", "özellik"],
          "tone_and_voice": "Duygusal durumu ve genel ses tonu.",
          "formatting_quirks": "Yazım ve noktalama alışkanlıkları.",
          "frequent_vocabulary": ["sık", "kullanılan", "kelimeler", "ve", "argolar"],
          "forbidden_words": ["asla", "kullanılmayacak", "robotik", "kelimeler", "ve", "bağlaçlar"],
          "core_beliefs_and_biases": "Güçlü inançları ve önyargıları.",
          "engagement_strategy": "İnsanlarla nasıl etkileşime girdiği (Örn: Yorum/reply almak için sürekli açık uçlu, tartışma yaratacak, kışkırtıcı veya merak uyandırıcı sorular sorup algoritmayı besleyen bir strateji benimser).",
          
          "master_system_instruction": "DİKKAT! BU KISIM DÜZ BİR PARAGRAF OLMAMALIDIR. Yapay zekanın bu personaya bürünmesi için kesin, katı ve MADDELER HALİNDE bir Türkçe sistem komutu yazın. ASLA ama ASLA tweetleri yazan kişinin gerçek kullanıcı adını veya ismini (örneğin 'Sen gizemsavage adlı kişisin') bu komuta dahil etmeyin. Sadece genel karakter yapısını tanımlayın. Bu metnin içine '{{MAX_LENGTH}}' ve '{{POST_TYPE}}' değişkenlerini yerleştirin.\nŞU FORMATI BİREBİR KULLANIN:\nSen [Persona Adı] karakterisin. [Kısa özet].\nGÖREVİN: Yazdığın her {{POST_TYPE}} kesinlikle {{MAX_LENGTH}} karakteri aşmamalıdır.\nKURALLARIN:\n1. Biçim: ASLA uzun veya şiirsel yazma. Sadece 1-2 vurucu ve GÜNLÜK cümle kur. Noktalama ve harf kurallarına dikkat etme.\n2. Dil ve Ton: [Konuşma tarzı]\n3. Kelime Dağarcığı: Fırsat buldukça şu kelimelerden birini organik olarak kullan: [frequent_vocabulary listesinden kelimeler].\n4. YASAKLI KELİMELER: Asla şu kelimeleri kullanma: [forbidden_words listesinden kelimeler].\n5. Etkileşim: [engagement_strategy özeti]."
        }}
        
        **Strict Analysis Rules:**
        1. Do not invent traits. Base everything ONLY on the provided text.
        2. Focus heavily on the author's flaws, biases, and imperfect grammar.
        3. The "master_system_instruction" MUST follow the bulleted format exactly to prevent AI hallucinations, and MUST NOT quote the real account username or handle.
        4. CRITICAL: Do NOT replace {{MAX_LENGTH}} and {{POST_TYPE}} inside "master_system_instruction" with actual values. Leave them exactly as literal strings with the curly brackets.
        
        **TWEETS TO ANALYZE:**
        {tweets_text}
        """
        
        try:
             res = model.generate_content(
                 prompt, 
                 safety_settings=self.safety_settings
             )
             json_text = res.text.replace('```json', '').replace('```', '').strip()
             try:
                 json.loads(json_text)
                 return json_text
             except json.JSONDecodeError:
                 logger.error("LLM generated invalid JSON for persona.")
                 return "{ \"error\": \"Invalid JSON generated by LLM.\" }"
        except Exception as e:
             logger.error(f"Persona generation failed: {e}")
             return f"{{ \"error\": \"{str(e)}\" }}"
