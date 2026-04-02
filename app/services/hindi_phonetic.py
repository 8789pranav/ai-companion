"""
Hindi Phonetic Correction Layer for OpenAI TTS

OpenAI TTS reads Hindi words like a foreigner because it uses English phonetics.
This layer converts Hindi/Hinglish to phonetic spellings that OpenAI will 
pronounce correctly like a native Hindi speaker.

Example:
- "kaisi" → OpenAI says "kay-see" (wrong!)
- "kaisi" → "kai-see" → OpenAI says it correctly

- "kya" → OpenAI says "k-ya" (wrong!)  
- "kya" → "kyaa" → sounds correct

- "pyaar" → OpenAI says "p-yar" (wrong!)
- "pyaar" → "pyaar" with context → sounds better
"""

import re
from typing import Dict, List, Tuple


class HindiPhoneticCorrector:
    """
    Converts Hindi/Hinglish text to phonetic English for better TTS pronunciation
    """
    
    # Common Hindi words with correct phonetic spelling for OpenAI TTS
    # Format: "hindi_word": "phonetic_spelling"  # IPA: /pronunciation/, rhymes with "word"
    # Based on proper Hindi IPA pronunciation
    PHONETIC_MAP: Dict[str, str] = {
        # ═══════════════════════════════════════════════════════════════
        # GREETINGS & COMMON WORDS
        # ═══════════════════════════════════════════════════════════════
        
        # क्या (kya) = /kjɑː/, half क + full या, like "kya" in one breath
        "kya": "kyaa",
        
        # कैसे (kaise) = /kɛː.seː/, "kai" like in "kaiser" + "seh"
        "kaise": "kai-seh",
        "kaisi": "kai-see",       # कैसी = /kɛː.siː/
        "kaisa": "kai-saa",       # कैसा = /kɛː.sɑː/
        "kese": "kai-seh",
        "kesi": "kai-see",
        "kesa": "kai-saa",
        
        # है (hai) = /hɛː/, like "hay" but shorter, NOT "high"
        "hai": "hai",
        "hain": "hain",           # हैं = /hɛ̃ː/, nasal
        "ho": "ho",               # हो = /hoː/
        
        # हाँ (haan) = /hɑ̃ː/, yes - no hard 'n' at end
        "haan": "haa",
        "haanji": "haanji",     # हांजी = respectful yes
        "hanji": "haanji",
        
        # नहीं (nahi) = /nəhĩː/ - short, not stretched
        "nahi": "nuh-hee",
        "nahin": "nuh-heen",
        
        # अच्छा (achha) = /ət͡ʃːʰɑː/, aspirated "chh"
        "achha": "ach-chaa",
        "accha": "ach-chaa",
        "acha": "ach-chaa",
        
        # ठीक (theek) = /ʈʰiːk/, retroflex th
        "theek": "theek",
        "thik": "theek",
        
        # तो/तोह (toh) = /toː/, so/then
        "toh": "toh",
        "to": "toh",
        
        # भी (bhi) = /bʰiː/, also
        "bhi": "bhee",
        "hi": "hee",              # ही = /hiː/, only/just
        
        # और (aur) = /ɔːɾ/, and, rhymes with "or"
        "aur": "aur",
        "ya": "yaa",              # या = /jɑː/, or
        
        # बस (bas) = /bəs/, just/enough, rhymes with "bus"
        "bas": "bus",
        "ek": "ek",               # एक = /eːk/, one
        
        # ═══════════════════════════════════════════════════════════════
        # PRONOUNS
        # ═══════════════════════════════════════════════════════════════
        
        # मैं (main) = /mɛ̃ː/ - wide 'ae' like "man" + nasalized, NOT "may"
        "main": "ma-in",
        "mai": "ma-i",
        # में (mein) = /mẽː/ - narrow 'ay' like "may" + nasalized (means "in/inside")
        "mein": "mayn",
        
        # तुम (tum) = /tʊm/, you (informal), "uh" sound NOT "oo"
        "tum": "tuhm",
        "tumhe": "tuhm-hay",      # तुम्हें = /tʊmheː/
        "tumko": "tuhm-ko",       # तुमको = /tʊmkoː/
        "tumhara": "tuhm-haaraa", # तुम्हारा = /tʊmhɑːɾɑː/
        "tumhari": "tuhm-haaree", # तुम्हारी = /tʊmhɑːɾiː/
        "tumhare": "tuhm-haaray", # तुम्हारे = /tʊmhɑːɾeː/
        
        # आप (aap) = /ɑːp/, you (formal)
        "aap": "aap",
        "aapka": "aap-kaa",       # आपका = /ɑːpkɑː/
        "aapki": "aap-kee",       # आपकी = /ɑːpkiː/
        
        # मुझे (mujhe) = /mʊd͡ʒʰeː/, to me, मु (moo) + झे (jhay)
        "mujhe": "moo-jhay",
        "mujhko": "moo-jhko",
        
        # मेरा (mera) = /meːɾɑː/, my (masculine)
        "mera": "moraa",
        "meri": "meree",          # मेरी = /meːɾiː/, my (feminine)
        "mere": "muh-ray",        # मेरे = /meːɾeː/, my (plural)
        
        # हम (hum) = /hʊm/, we, "uh" sound
        "hum": "huhm",
        "humara": "huh-maaraa",   # हमारा = /hʊmɑːɾɑː/
        "humari": "huh-maaree",   # हमारी = /hʊmɑːɾiː/
        
        # उसका (uska) = /ʊskɑː/, his/her
        "uska": "us-kaa",
        "uski": "us-kee",
        "unka": "un-kaa",         # उनका = /ʊnkɑː/
        "unki": "un-kee",
        
        # ═══════════════════════════════════════════════════════════════
        # COMMON PHRASES & VERBS
        # ═══════════════════════════════════════════════════════════════
        
        # अरे (arre) = /əɾeː/ - short 'u' + tapped 'r' + 'ay' like "ray"
        "arre": "uh-ray",
        "are": "uh-ray",
        "arey": "uh-ray",
        "arre wah": "uh-ray vaah",
        "arre yaar": "uh-ray yaar",
        "arre nahi": "uh-ray nuh-hee",
        
        # लिए (liye) = /lɪjeː/, for
        "liye": "li-yay",
        
        # बहुत (bahut) = /bəhʊt/, very/much, schwa sounds
        "bohot": "boh-hut",
        "boht": "boh-hut",
        "bahut": "boh-hut",
        
        # पसंद (pasand) = /pəsənd/, like/favorite
        "pasand": "puh-sund",
        
        "saath": "saath",
        
        "baat": "baath",
        "baatein": "baath-ain",
        "baaten": "baath-ain",
        
        "karke": "kur-kay",
        
        "hamesha": "huh-may-shaa",
        
        # मज़ा (maza) = /məzɑː/, fun
        "maza": "mu-zaa",
        
        # आता (aata) = /ɑːtɑː/, comes
        "aata": "aa-taa",
        "aati": "aa-tee",
        
        # वैसे (waise) = /ʋɛːseː/, by the way
        "waise": "way-say",
        
        # अब (ab) = /əb/ - now, short 'u' like "cup"
        "ab": "ub",
        # अभी (abhi) = /əbʰiː/, now/right now
        "abhi": "ub-hee",
        
        # हुआ (hua) = /hʊɑː/, happened
        "hua": "hoo-aa",
        "hui": "hoo-ee",
        
        # मिलके (milke) = /mɪlkeː/, having met
        "milke": "mil-kay",
        "milkar": "mil-kur",
        
        # करना/करनी = kur (short 'u' like cup) + naa/nee
        "karna": "kur-naa",
        "karni": "kur-nee",
        "karte": "kur-thay",
        "karti": "kur-thee",
        "karunga": "kur-oon-gaa",
        "karungi": "kur-oon-gee",
        
        # बाकी (baaki) = /bɑːkiː/, remaining
        "baki": "baa-kee",
        "baaki": "baa-kee",
        
        # Romantic & Feelings
        "pyaar": "p-yaar",
        "pyar": "p-yaar",
        "mohabbat": "mo-hub-but",
        "ishq": "ishq",
        "dil": "dhil",
        "dilbar": "dhil-bur",
        "jaan": "jaan",
        "jaanu": "jaa-noo",
        "jaaneman": "jaa-nay-mun",
        "janeman": "jaa-nay-mun",
        "sweetheart": "sweetheart",
        "baby": "baby",
        "babu": "baa-boo",
        "shona": "sho-naa",
        "sona": "so-naa",
        "jaanam": "jaa-num",
        "sanam": "su-num",
        "humsafar": "hum-su-fur",
        "mehboob": "meh-boob",
        "dilruba": "dhil-roo-baa",
        "mashooq": "ma-shook",
        "khush": "khush",
        "khushi": "khush-ee",
        "udaas": "oo-dhaas",
        "dukhi": "dhuk-hee",
        "gussa": "gus-saa",
        "naraz": "naa-raaz",
        "pareshan": "puh-ray-shaan",
        "fikar": "fi-kur",
        "chinta": "chin-thaa",
        "tension": "tension",
        
        # Time & Questions
        "aaj": "aaj",
        "kal": "kul",
        "parso": "pur-so",
        "baad": "baadh",
        "pehle": "peh-lay",
        "subah": "su-buh",
        "shaam": "shaam",
        # रात (raat) = /raːt̪/ - tapped 'r' + long 'aa' + soft dental 't'
        "raat": "raath",
        "raaton": "raa-thon",
        "raat ko": "raath ko",
        "good night": "good night",
        "din": "dhin",
        "kyun": "kyoon",
        "kyu": "kyoo",
        "kab": "kub",
        "kahan": "ku-haan",
        "kidhar": "kid-hur",
        # यहीं/वहीं (yahin/wahin) = here/there emphatic - nasalized ending
        "yahin": "yuh-heen",
        "yahan": "yuh-haan",
        "wahin": "wuh-heen",
        "wahan": "wuh-haan",
        "idhar": "id-hur",
        "udhar": "ud-hur",
        "kaun": "kaun",
        "kon": "kaun",
        "kitna": "kith-naa",
        "kitni": "kit-nee",
        "kitne": "kit-nay",
        "kaunsa": "kaun-saa",
        "kaunsi": "kaun-see",
        
        # Movement & Actions - IPA based
        "karo": "ku-ro",
        "kiya": "ki-yaa",
        "kar": "kur",
        "bolo": "bo-lo",
        "bolna": "bol-naa",
        "bola": "bo-laa",
        "suno": "su-no",
        "sunna": "sun-naa",
        "suna": "su-naa",
        "dekho": "dek-ho",
        "dekhna": "dekh-naa",
        "dekha": "dek-haa",
        "jao": "jaao",
        "jaana": "jaa-naa",
        "gaya": "gu-yaa",
        "gayi": "gu-yee",
        "aao": "aao",
        "aana": "aa-naa",
        "aaya": "aa-yaa",
        "aayi": "aa-yee",
        # सोना (sona) = sleeping/to sleep - soft dental त
        "sota": "so-thaa",
        "soti": "so-thee",
        "sona": "so-naa",
        "soye": "so-yay",
        "soyi": "so-yee",
        # लग (lag) = /ləg/ - feel/seem, short 'u' + hard 'g'
        "lag": "lug",
        "lagta": "lug-thaa",
        "lagti": "lug-thee",
        "lagte": "lug-thay",
        "laga": "luh-gaa",
        "lagi": "luh-gee",
        "lagne": "lug-nay",
        "lagana": "luh-gaa-naa",
        # "batao" (बताओ) = ब-ता-ओ (ba-taa-o), verb meaning "tell"
        "batao": "ba-taa-o",
        "batana": "ba-taa-naa",
        "bataya": "ba-taa-yaa",
        "samjho": "sum-jho",
        "samajh": "sum-ujh",
        "socho": "so-cho",
        "sochna": "soch-naa",
        "ruko": "ru-ko",
        "rukna": "ruk-naa",
        "chalo": "chuh-lo",
        "chalna": "chul-naa",
        "milna": "mil-naa",
        "milte": "mil-tay",
        "mila": "mi-laa",
        "mili": "mi-lee",
        "rona": "ro-naa",
        "roya": "ro-yaa",
        "royi": "ro-yee",
        "hasna": "hus-naa",
        "hasa": "hu-saa",
        "hasi": "hu-see",
        # डर (dar) = /ɖər/ - hard retroflex ड + short 'u' + tapped r
        "dar": "dur",
        "darr": "dur",
        "darna": "dur-naa",
        "darta": "dur-thaa",
        "darti": "dur-thee",
        "darte": "dur-thay",
        "dara": "duh-raa",
        "dari": "duh-ree",
        # डराना (darana) = /ɖəraːnaː/ - hard retroflex ड + tapped r + long aa
        "darana": "duh-raa-naa",
        "darao": "duh-raa-o",
        "daraya": "duh-raa-yaa",
        "darayi": "duh-raa-yee",
        
        # Connectors & Common
        "zyada": "zyaa-daa",
        "kam": "kum",
        "thoda": "tho-daa",
        "thodi": "tho-dee",
        # बढ़ (badh) = /bəɽʱ/ - retroflex flap with aspiration
        "badh": "budh",
        "badhna": "budh-naa",
        "badhao": "bu-dhaa-o",
        "badhiya": "bu-dhee-yaa",
        "bilkul": "bil-kul",
        "sach": "such",
        "sachchi": "such-chee",
        "jhooth": "jhooth",
        "pata": "pu-taa",
        "matlab": "mut-lub",
        "lekin": "lay-kin",
        "par": "pur",
        "phir": "phir",
        "fir": "phir",
        "sirf": "sirf",
        "kuch": "kuchh",
        "sab": "sub",
        "sabko": "sub-ko",
        "sabse": "sub-say",
        "woh": "woh",
        "wo": "woh",
        "yeh": "yeh",
        "ye": "yeh",
        "iska": "is-kaa",
        "iski": "is-kee",
        "aise": "ay-say",
        "jaise": "jay-say",
        
        # Affection terms
        "yaad": "yaad",
        "miss": "miss",
        "chahiye": "chaa-hi-yay",
        # चाहना (chahna) = /tʃaːhnaː/ - want/desire, soft dental त
        "chahti": "chaah-thee",
        "chahta": "chaah-thaa",
        "chahte": "chaah-thay",
        "chahna": "chaah-naa",
        "chaha": "chaa-haa",
        "chahi": "chaa-hee",
        "chahat": "chaa-hut",
        "miltee": "mil-tee",
        "miltaa": "mil-taa",
        
        # Body/Physical
        "aankhein": "aankh-ayn",
        "aankhen": "aankh-en",
        "hath": "haath",
        "haath": "haath",
        "gaal": "gaal",
        "hont": "hont",
        "honth": "honth",
        
        # Misc romantic
        "sapna": "sup-naa",
        "sapne": "sup-nay",
        "chaand": "chaand",
        "sitare": "si-taa-ray",
        "taare": "taa-ray",
        "khwab": "khwaab",
        "zindagi": "zin-dha-gee",
        "pal": "pul",
        "lamha": "lum-haa",
        "waqt": "wuqth",
        "dard": "dhardh",
        "takleef": "thuk-leef",
        "mushkil": "mush-kil",
        "aasaan": "aa-saan",
        
        # Expressions
        "oye": "o-yay",
        "haye": "haa-yay",
        "uff": "uff",
        "aww": "aww",
        "hmm": "hmm",
        "umm": "umm",
        "achanak": "uh-chaa-nuk",
        
        # Negatives
        "mat": "mut",
        "naa": "naa",
        # कभी (kabhi) = /kəbʰiː/ - short 'u' + aspirated 'bh' + long 'ee'
        "kabhi": "kuh-bhee",
        "kabhie": "kuh-bhee",
        "kabhi kabhi": "kuh-bhee kuh-bhee",
        "kabhi nahi": "kuh-bhee nuh-hee",
        "kabhi bhi": "kuh-bhee bhee",
        
        # Others
        "wala": "waa-laa",
        "wali": "waa-lee",
        "wale": "waa-lay",
        "jaisa": "jay-saa",
        "jaisi": "jay-see",
        "jab": "jub",
        "tab": "tub",
        "agar": "uh-gur",
        "isliye": "is-li-yay",
        "kyunki": "kyoon-ki",
        "shayad": "shaa-yud",
        "zaroor": "zuh-roor",
        "please": "please",
        "sorry": "sorry",
        "thank": "thank",
        "thanks": "thanks",
        
        # More words
        "sense": "sense",
        "humor": "humor",
        "explore": "explore",
        "best": "best",
    }
    
    # Word endings - natural flow
    ENDINGS_MAP: Dict[str, str] = {
        "iye": "iye",
        "iyee": "iyee", 
        "enge": "engey",
        "ogi": "ogee",
        "ega": "ega",
        "egi": "egee",
        "unga": "unga",
        "ungi": "ungee",
    }
    
    def __init__(self):
        # Create reverse lookup for efficiency
        self._compiled_patterns = []
        for hindi, phonetic in sorted(self.PHONETIC_MAP.items(), key=lambda x: -len(x[0])):
            # Case insensitive pattern with word boundaries
            pattern = re.compile(r'\b' + re.escape(hindi) + r'\b', re.IGNORECASE)
            self._compiled_patterns.append((pattern, phonetic))
    
    def convert_to_phonetic(self, text: str) -> str:
        """
        Convert Hindi/Hinglish text to phonetic spelling for better OpenAI TTS pronunciation
        
        Args:
            text: Hindi/Hinglish text
            
        Returns:
            Phonetically corrected text for OpenAI TTS
        """
        if not text:
            return text
        
        result = text
        
        # Apply phonetic mappings (longer words first to avoid partial replacements)
        for pattern, replacement in self._compiled_patterns:
            result = pattern.sub(replacement, result)
        
        # Fix common ending patterns
        for ending, replacement in self.ENDINGS_MAP.items():
            if result.endswith(ending):
                result = result[:-len(ending)] + replacement
        
        # Add natural pauses after punctuation
        result = result.replace(',', ', ')
        result = result.replace('...', '... ')
        
        # Clean up multiple spaces
        result = re.sub(r'\s+', ' ', result).strip()
        
        return result
    
    def add_emotion_markers(self, text: str, emotion: str) -> str:
        """
        Add prosody hints for emotional delivery
        """
        if emotion in ["romantic", "loving"]:
            # Softer, slower delivery hints
            text = text.replace('...', '...... ')
            # Add slight pauses around romantic words
            for word in ["pyaar", "dil", "jaan", "tum"]:
                if word in text.lower():
                    text = text.replace(word, f"... {word} ...")
                    
        elif emotion == "excited":
            # More energy
            text = text.replace('!', '!! ')
            
        elif emotion == "sad":
            # Slower, more pauses
            text = text + "..."
            
        return text


# Singleton instance
hindi_corrector = HindiPhoneticCorrector()
