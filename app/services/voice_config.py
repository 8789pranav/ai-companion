"""
Voice Configuration System
==========================
Comprehensive mapping of words, phrases, emotions to voice settings
for ultra-realistic Indian girlfriend voice synthesis.

Research-based configuration for OpenAI TTS.
"""

# =============================================================================
# HINDI/HINGLISH PRONUNCIATION FIX
# OpenAI TTS pronounces Hindi words with English rules - we fix that here
# Map Hindi words to phonetic English that sounds correct
# =============================================================================

HINDI_PRONUNCIATION = {
    # Common Hindi words - phonetic English spelling
    # Format: 'original': 'phonetic version that TTS says correctly'
    
    # Greetings & Exclamations
    r'\b[Oo]ye\b': 'oh-yay',
    r'\b[Aa]rre\b': 'uh-ray',
    r'\b[Aa]ccha\b': 'uch-chaa',
    r'\b[Hh]aan\b': 'haan',
    r'\b[Nn]ahi\b': 'nuh-hee',
    r'\b[Nn]aa\b': 'naah',
    r'\b[Hh]ai\b': 'hay',
    r'\b[Kk]ya\b': 'kyaa',
    r'\b[Kk]yu\b': 'kyoo',
    r'\b[Kk]yun\b': 'kyoon',
    r'\b[Ss]uno\b': 'soo-no',
    r'\b[Dd]ekho\b': 'day-kho',
    r'\b[Bb]olo\b': 'bo-lo',
    r'\b[Cc]halo\b': 'chuh-lo',
    r'\b[Aa]ao\b': 'aa-oh',
    r'\b[Jj]ao\b': 'jaa-oh',
    
    # Common verbs
    r'\b[Kk]ar\b': 'kar',
    r'\b[Kk]aro\b': 'kuh-ro',
    r'\b[Kk]arna\b': 'kar-naa',
    r'\b[Kk]arti\b': 'kar-tee',
    r'\b[Kk]arta\b': 'kar-taa',
    r'\b[Hh]ota\b': 'ho-taa',
    r'\b[Hh]oti\b': 'ho-tee',
    r'\b[Rr]aha\b': 'ruh-haa',
    r'\b[Rr]ahi\b': 'ruh-hee',
    r'\b[Ss]ochti\b': 'soch-tee',
    r'\b[Ss]ochta\b': 'soch-taa',
    r'\b[Bb]ata\b': 'buh-taa',
    r'\b[Bb]atao\b': 'buh-taao',
    r'\b[Pp]ata\b': 'puh-taa',
    r'\b[Mm]ilna\b': 'mil-naa',
    r'\b[Mm]ila\b': 'mi-laa',
    r'\b[Mm]ili\b': 'mi-lee',
    
    # Pronouns & Common words
    r'\b[Mm]ujhe\b': 'moo-jhay',
    r'\b[Tt]ujhe\b': 'too-jhay',
    r'\b[Tt]umhe\b': 'toom-hay',
    r'\b[Aa]apko\b': 'aap-ko',
    r'\b[Mm]era\b': 'may-raa',
    r'\b[Mm]eri\b': 'may-ree',
    r'\b[Mm]ere\b': 'may-ray',
    r'\b[Tt]era\b': 'tay-raa',
    r'\b[Tt]eri\b': 'tay-ree',
    r'\b[Tt]ere\b': 'tay-ray',
    r'\b[Tt]umhara\b': 'toom-haa-raa',
    r'\b[Tt]umhari\b': 'toom-haa-ree',
    r'\b[Tt]umhare\b': 'toom-haa-ray',
    r'\b[Aa]pna\b': 'up-naa',
    r'\b[Aa]pni\b': 'up-nee',
    r'\b[Aa]pne\b': 'up-nay',
    r'\b[Yy]eh\b': 'yay',
    r'\b[Ww]oh\b': 'vo',
    r'\b[Kk]uch\b': 'kooch',
    r'\b[Kk]oi\b': 'koy',
    r'\b[Ss]ab\b': 'sub',
    r'\b[Ss]abhi\b': 'sub-hee',
    r'\b[Bb]ahut\b': 'buh-hoot',
    r'\b[Tt]hoda\b': 'tho-daa',
    r'\b[Tt]hodi\b': 'tho-dee',
    r'\b[Tt]hode\b': 'tho-day',
    r'\b[Zz]yada\b': 'zyaa-daa',
    r'\b[Ii]tna\b': 'it-naa',
    r'\b[Ii]tni\b': 'it-nee',
    r'\b[Ii]tne\b': 'it-nay',
    r'\b[Uu]tna\b': 'oot-naa',
    r'\b[Uu]tni\b': 'oot-nee',
    r'\b[Jj]itna\b': 'jit-naa',
    r'\b[Jj]itni\b': 'jit-nee',
    r'\b[Kk]itna\b': 'kit-naa',
    r'\b[Kk]itni\b': 'kit-nee',
    r'\b[Kk]itne\b': 'kit-nay',
    
    # Question words
    r'\b[Kk]aise\b': 'kay-say',
    r'\b[Kk]ahan\b': 'kuh-haan',
    r'\b[Kk]ab\b': 'kub',
    r'\b[Kk]aun\b': 'kown',
    
    # Connectors
    r'\b[Ll]ekin\b': 'lay-kin',
    r'\b[Aa]ur\b': 'owr',
    r'\b[Pp]ar\b': 'pur',
    r'\b[Pp]hir\b': 'phir',
    r'\b[Tt]oh\b': 'toh',
    r'\b[Aa]gar\b': 'uh-gar',
    r'\b[Kk]yunki\b': 'kyoon-kee',
    r'\b[Ii]sliye\b': 'iss-lee-yay',
    r'\b[Ww]arna\b': 'var-naa',
    r'\b[Jj]ab\b': 'jub',
    r'\b[Tt]ab\b': 'tub',
    r'\b[Aa]bhi\b': 'ub-hee',
    r'\b[Ww]aise\b': 'vay-say',
    r'\b[Jj]aise\b': 'jay-say',
    r'\b[Vv]aise\b': 'vay-say',
    r'\b[Aa]ise\b': 'ay-say',
    r'\b[Kk]aise\b': 'kay-say',
    r'\b[Ii]sme\b': 'iss-may',
    r'\b[Uu]sme\b': 'oos-may',
    r'\b[Yy]ahan\b': 'yuh-haan',
    r'\b[Ww]ahan\b': 'vuh-haan',
    r'\b[Ii]dhar\b': 'i-dhar',
    r'\b[Uu]dhar\b': 'oo-dhar',
    r'\b[Ss]ath\b': 'saath',
    r'\b[Ss]aath\b': 'saath',
    r'\b[Bb]ina\b': 'bi-naa',
    r'\b[Ss]irf\b': 'sirf',
    r'\b[Ff]ir\b': 'phir',
    r'\b[Mm]atlab\b': 'mut-lub',
    r'\b[Ss]amajh\b': 'sum-ujh',
    r'\b[Bb]hool\b': 'bhool',
    r'\b[Yy]aad\b': 'yaad',
    
    # Time words
    r'\b[Aa]aj\b': 'aaj',
    r'\b[Kk]al\b': 'kul',
    r'\b[Ss]ubah\b': 'soo-buh',
    r'\b[Ss]ham\b': 'shaam',
    r'\b[Rr]aat\b': 'raat',
    r'\b[Dd]in\b': 'din',
    
    # Pet names & Endearments
    r'\b[Jj]aan\b': 'jaan',
    r'\b[Jj]aanu\b': 'jaa-noo',
    r'\b[Bb]abu\b': 'baa-boo',
    r'\b[Ss]hona\b': 'sho-naa',
    r'\b[Pp]yaar\b': 'pyaar',
    r'\b[Dd]il\b': 'dil',
    r'\b[Jj]aaneman\b': 'jaan-ay-mun',
    
    # Feelings & States
    r'\b[Kk]hush\b': 'khoosh',
    r'\b[Uu]daas\b': 'oo-daas',
    r'\b[Tt]hak\b': 'thuk',
    r'\b[Tt]haki\b': 'thuh-kee',
    r'\b[Bb]huka\b': 'bhoo-kaa',
    r'\b[Bb]huki\b': 'bhoo-kee',
    r'\b[Nn]eend\b': 'neend',
    r'\b[Pp]yaar\b': 'pyaar',
    r'\b[Gg]ussa\b': 'goos-saa',
    r'\b[Ff]ikar\b': 'fi-kar',
    r'\b[Mm]iss\b': 'miss',
    
    # Common phrases (multi-word)
    r'kya hua': 'kyaa hoo-aa',
    r'kya kar': 'kyaa kar',
    r'kaise ho': 'kay-say ho',
    r'kaisi ho': 'kay-see ho',
    r'theek hai': 'theek hay',
    r'pata nahi': 'puh-taa nuh-hee',
    r'kuch nahi': 'kooch nuh-hee',
    r'mujhe pata': 'moo-jhay puh-taa',
    r'tujhe pata': 'too-jhay puh-taa',
    r'kya baat': 'kyaa baat',
    r'achha hai': 'uch-chaa hay',
    r'bahut achha': 'buh-hoot uch-chaa',
    r'meri jaan': 'may-ree jaan',
    r'i love you': 'I love youu',
    
    # More common phrases
    r'kar lo': 'kar lo',
    r'kar do': 'kar do',
    r'kar diya': 'kar dee-yaa',
    r'kar dena': 'kar day-naa',
    r'kar liya': 'kar lee-yaa',
    r'kar lena': 'kar lay-naa',
    r'ho gaya': 'ho guh-yaa',
    r'ho gayi': 'ho guh-yee',
    r'ho jayega': 'ho jaa-yay-gaa',
    r'ho jayegi': 'ho jaa-yay-gee',
    r'kal ke liye': 'kul kay lee-yay',
    r'aaj ke liye': 'aaj kay lee-yay',
    r'mere liye': 'may-ray lee-yay',
    r'tere liye': 'tay-ray lee-yay',
    r'tumhare liye': 'toom-haa-ray lee-yay',
    r'iske liye': 'iss-kay lee-yay',
    r'uske liye': 'oos-kay lee-yay',
    r'koi baat nahi': 'koy baat nuh-hee',
    r'koi nahi': 'koy nuh-hee',
    r'kuch bhi': 'kooch bhee',
    r'kuch to': 'kooch toh',
    r'bas yahi': 'bus yuh-hee',
    r'aur kuch': 'owr kooch',
    r'aur bhi': 'owr bhee',
    r'thoda sa': 'tho-daa saa',
    r'thodi si': 'tho-dee see',
    r'bahut zyada': 'buh-hoot zyaa-daa',
    r'itna sa': 'it-naa saa',
    r'utna hi': 'oot-naa hee',
    r'jitna ho sake': 'jit-naa ho suh-kay',
    r'jab tak': 'jub tuk',
    r'tab tak': 'tub tuk',
    r'abhi tak': 'ub-hee tuk',
    r'abhi bhi': 'ub-hee bhee',
    r'ab bhi': 'ub bhee',
    r'phir bhi': 'phir bhee',
    r'waise bhi': 'vay-say bhee',
    r'aise hi': 'ay-say hee',
    r'waise hi': 'vay-say hee',
    r'kaise bhi': 'kay-say bhee',
    r'chahe jo bhi': 'chaa-hay jo bhee',
    r'jo bhi ho': 'jo bhee ho',
    r'kya pata': 'kyaa puh-taa',
    r'pata chala': 'puh-taa chuh-laa',
    r'samajh gaya': 'sum-ujh guh-yaa',
    r'samajh gayi': 'sum-ujh guh-yee',
    r'samajh nahi': 'sum-ujh nuh-hee',
    r'yaad hai': 'yaad hay',
    r'yaad nahi': 'yaad nuh-hee',
    r'yaad aaya': 'yaad aa-yaa',
    r'yaad aayi': 'yaad aa-yee',
    r'bhool gaya': 'bhool guh-yaa',
    r'bhool gayi': 'bhool guh-yee',
    r'ruk ja': 'rook jaa',
    r'sun na': 'soon naa',
    r'dekh na': 'daykh naa',
    r'bol na': 'bol naa',
    r'bata na': 'buh-taa naa',
    r'bata do': 'buh-taa do',
    r'soch lo': 'soch lo',
    r'soch liya': 'soch lee-yaa',
    r'mil gaya': 'mil guh-yaa',
    r'mil gayi': 'mil guh-yee',
    r'aa jao': 'aa jaa-oh',
    r'aa jana': 'aa jaa-naa',
    r'chalo na': 'chuh-lo naa',
    r'jaldi se': 'jul-dee say',
    r'dhire se': 'dhee-ray say',
    r'aram se': 'aa-raam say',
    r'pyaar se': 'pyaar say',
    r'gusse se': 'goos-say say',
    r'mann nahi': 'mun nuh-hee',
    r'mann kar raha': 'mun kar ruh-haa',
    r'dil kar raha': 'dil kar ruh-haa',
    r'mood nahi': 'mood nuh-hee',
    r'time nahi': 'time nuh-hee',
    r'kaam hai': 'kaam hay',
    r'kaam nahi': 'kaam nuh-hee',
    r'ghar pe': 'ghar pay',
    r'bahar hai': 'baa-har hay',
    r'andar hai': 'un-dar hay',
    r'upar hai': 'oo-par hay',
    r'neeche hai': 'nee-chay hay',
    r'pass hai': 'paas hay',
    r'dur hai': 'door hay',
    r'sahi hai': 'suh-hee hay',
    r'galat hai': 'guh-lut hay',
    r'zaroor': 'zuh-roor',
    r'shayad': 'shaa-yud',
    r'lagbhag': 'lug-bhug',
    r'bilkul sahi': 'bil-kool suh-hee',
    r'ekdum': 'ayk-dum',
    r'seedha': 'see-dhaa',
    r'ulta': 'ool-taa',
    r'pehle': 'peh-lay',
    r'baad mein': 'baad mayn',
    r'saath mein': 'saath mayn',
    r'alag se': 'uh-lug say',
    r'ek saath': 'ayk saath',
    
    # Common expressions
    r'\b[Ss]achi\b': 'such-chee',
    r'\b[Ss]ach\b': 'such',
    r'\b[Zz]aroor\b': 'zuh-roor',
    r'\b[Bb]ilkul\b': 'bil-kool',
    r'\b[Ss]hirf\b': 'sirf',
    r'\b[Bb]as\b': 'bus',
    r'\b[Cc]hup\b': 'choop',
    r'\b[Bb]olo\b': 'bo-lo',
    
    # Misc common words  
    r'\b[Gg]har\b': 'ghar',
    r'\b[Kk]aam\b': 'kaam',
    r'\b[Kk]hana\b': 'khaa-naa',
    r'\b[Pp]ani\b': 'paa-nee',
    r'\b[Ss]ona\b': 'so-naa',
    r'\b[Jj]agna\b': 'jaag-naa',
    
    # More common words
    r'\b[Dd]ost\b': 'dost',
    r'\b[Ll]og\b': 'log',
    r'\b[Bb]aat\b': 'baat',
    r'\b[Cc]heez\b': 'cheez',
    r'\b[Jj]agah\b': 'juh-gah',
    r'\b[Tt]araf\b': 'tuh-ruf',
    r'\b[Ww]aqt\b': 'vukt',
    r'\b[Zz]indagi\b': 'zin-duh-gee',
    r'\b[Dd]uniya\b': 'doo-nee-yaa',
    r'\b[Kk]hushi\b': 'khoo-shee',
    r'\b[Dd]ard\b': 'durd',
    r'\b[Rr]ona\b': 'ro-naa',
    r'\b[Hh]asna\b': 'hus-naa',
    r'\b[Ss]ochna\b': 'soch-naa',
    r'\b[Ss]amjhna\b': 'sum-ujh-naa',
    r'\b[Bb]olna\b': 'bol-naa',
    r'\b[Ss]unna\b': 'soon-naa',
    r'\b[Dd]ekhna\b': 'daykh-naa',
    r'\b[Ll]ikhna\b': 'likh-naa',
    r'\b[Pp]adhna\b': 'pudh-naa',
    r'\b[Kk]helna\b': 'khel-naa',
    r'\b[Gg]ana\b': 'gaa-naa',
    r'\b[Nn]achna\b': 'naach-naa',
    
    # Adjectives
    r'\b[Aa]chha\b': 'uch-chaa',
    r'\b[Bb]ura\b': 'boo-raa',
    r'\b[Bb]uri\b': 'boo-ree',
    r'\b[Ss]undar\b': 'soon-dar',
    r'\b[Pp]yara\b': 'pyaa-raa',
    r'\b[Pp]yari\b': 'pyaa-ree',
    r'\b[Mm]itha\b': 'mee-thaa',
    r'\b[Kk]adwa\b': 'kud-waa',
    r'\b[Gg]aram\b': 'guh-rum',
    r'\b[Tt]handa\b': 'thun-daa',
    r'\b[Nn]aya\b': 'nuh-yaa',
    r'\b[Nn]ayi\b': 'nuh-yee',
    r'\b[Pp]urana\b': 'poo-raa-naa',
    r'\b[Bb]ada\b': 'buh-daa',
    r'\b[Bb]adi\b': 'buh-dee',
    r'\b[Cc]hota\b': 'cho-taa',
    r'\b[Cc]hoti\b': 'cho-tee',
    r'\b[Ll]amba\b': 'lum-baa',
    r'\b[Mm]ota\b': 'mo-taa',
    r'\b[Pp]atla\b': 'put-laa',
    
    # More verbs
    r'\b[Aa]ana\b': 'aa-naa',
    r'\b[Jj]ana\b': 'jaa-naa',
    r'\b[Ll]ena\b': 'lay-naa',
    r'\b[Dd]ena\b': 'day-naa',
    r'\b[Kk]hana\b': 'khaa-naa',
    r'\b[Pp]ina\b': 'pee-naa',
    r'\b[Ss]ona\b': 'so-naa',
    r'\b[Uu]thna\b': 'ooth-naa',
    r'\b[Bb]aithna\b': 'bayth-naa',
    r'\b[Cc]halna\b': 'chul-naa',
    r'\b[Dd]audna\b': 'daud-naa',
    r'\b[Rr]ukna\b': 'rook-naa',
    r'\b[Rr]ahna\b': 'reh-naa',
    r'\b[Hh]ona\b': 'ho-naa',
    r'\b[Kk]arna\b': 'kar-naa',
    r'\b[Mm]ilna\b': 'mil-naa',
    r'\b[Cc]hahna\b': 'chaah-naa',
    r'\b[Pp]asand\b': 'puh-sund',
    r'\b[Nn]apasand\b': 'naa-puh-sund',
    
    # Numbers
    r'\b[Ee]k\b': 'ayk',
    r'\b[Dd]o\b': 'do',
    r'\b[Tt]een\b': 'teen',
    r'\b[Cc]haar\b': 'chaar',
    r'\b[Pp]anch\b': 'paanch',
    r'\b[Cc]he\b': 'chhay',
    r'\b[Ss]aat\b': 'saat',
    r'\b[Aa]ath\b': 'aath',
    r'\b[Nn]au\b': 'now',
    r'\b[Dd]as\b': 'dus',
    
    # More expressions
    r'\b[Cc]hod\b': 'chhod',
    r'\b[Cc]hodo\b': 'chho-do',
    r'\b[Rr]ehne\b': 'reh-nay',
    r'\b[Jj]ane\b': 'jaa-nay',
    r'\b[Aa]ne\b': 'aa-nay',
    r'\b[Dd]ikh\b': 'dikh',
    r'\b[Ll]ag\b': 'lug',
    r'\b[Ll]agta\b': 'lug-taa',
    r'\b[Ll]agti\b': 'lug-tee',
    r'\b[Mm]an\b': 'mun',
    r'\b[Dd]imag\b': 'di-maag',
    r'\b[Ss]amay\b': 'suh-muy',
    r'\b[Mm]oka\b': 'mow-kaa',
    r'\b[Ff]ayda\b': 'faa-ee-daa',
    r'\b[Nn]uksan\b': 'nook-saan',
    
    # Relationship words
    r'\b[Dd]ost\b': 'dost',
    r'\b[Dd]osti\b': 'dos-tee',
    r'\b[Pp]yaar\b': 'pyaar',
    r'\b[Mm]ohabbat\b': 'mo-hub-but',
    r'\b[Ii]shq\b': 'ishq',
    r'\b[Rr]ishta\b': 'rish-taa',
    r'\b[Ss]aathi\b': 'saa-thee',
    r'\b[Hh]umsafar\b': 'hum-suh-fur',
    
    # Casual/Slang expressions
    r'\b[Yy]aar\b': 'yaar',
    r'\b[Bb]hai\b': 'bhaai',
    r'\b[Dd]ude\b': 'dood',
    r'\b[Cc]hill\b': 'chill',
    r'\b[Cc]ool\b': 'cool',
    r'\b[Bb]akwas\b': 'buk-waas',
    r'\b[Ff]altu\b': 'faal-too',
    r'\b[Mm]ast\b': 'must',
    r'\b[Jj]hakaas\b': 'jhuh-kaas',
    r'\b[Bb]indaas\b': 'bin-daas',
    r'\b[Pp]ataka\b': 'puh-taa-kaa',
    r'\b[Dd]hamaka\b': 'dhuh-maa-kaa',
    r'\b[Kk]amaal\b': 'kuh-maal',
    r'\b[Bb]ekar\b': 'bay-kaar',
    r'\b[Ff]adu\b': 'faa-doo',
    r'\b[Ss]olid\b': 'solid',
    r'\b[Pp]akka\b': 'puk-kaa',
    r'\b[Kk]accha\b': 'kuch-chaa',
    
    # Question tags
    r'\b[Hh]ain\b': 'hayn',
    r'\b[Hh]aina\b': 'hay-naa',
    r'\b[Nn]a\b': 'naa',
    r'\b[Ss]amjhe\b': 'sum-jhay',
    r'\b[Ss]amjhi\b': 'sum-jhee',
    r'\b[Pp]ata\b': 'puh-taa',
    r'\b[Ss]una\b': 'soo-naa',
    r'\b[Ss]uni\b': 'soo-nee',
    
    # Time expressions
    r'\b[Aa]bhi\b': 'ub-hee',
    r'\b[Bb]aad\b': 'baad',
    r'\b[Pp]ehle\b': 'peh-lay',
    r'\b[Jj]aldi\b': 'jul-dee',
    r'\b[Dd]hire\b': 'dhee-ray',
    r'\b[Dd]heere\b': 'dhee-ray',
    r'\b[Hh]amesha\b': 'huh-may-shaa',
    r'\b[Kk]abhi\b': 'kub-hee',
    r'\b[Kk]abhibhi\b': 'kub-hee-bhee',
    r'\b[Aa]kshar\b': 'uk-sar',
    r'\b[Rr]oz\b': 'roz',
    r'\b[Rr]ozana\b': 'ro-zaa-naa',
    r'\b[Hh]afta\b': 'huf-taa',
    r'\b[Mm]ahina\b': 'muh-hee-naa',
    r'\b[Ss]aal\b': 'saal',
    
    # Emotional expressions  
    r'\b[Pp]agal\b': 'paa-gul',
    r'\b[Dd]eewana\b': 'dee-waa-naa',
    r'\b[Dd]eewani\b': 'dee-waa-nee',
    r'\b[Aa]ashiq\b': 'aa-shiq',
    r'\b[Mm]ajnu\b': 'muj-noo',
    r'\b[Ss]hyaana\b': 'syaa-naa',
    r'\b[Bb]ewakoof\b': 'bay-wuh-koof',
    r'\b[Nn]alayak\b': 'naa-laa-yuk',
    r'\b[Bb]admash\b': 'bud-maash',
    r'\b[Ss]hararat\b': 'shuh-raa-rut',
    r'\b[Mm]asum\b': 'maa-soom',
    r'\b[Nn]innocent\b': 'innocent',
    
    # Affirmations & Negations
    r'\b[Hh]aan\b': 'haan',
    r'\b[Hh]anji\b': 'haan-jee',
    r'\b[Jj]i\b': 'jee',
    r'\b[Jj]ee\b': 'jee',
    r'\b[Bb]ilkul\b': 'bil-kool',
    r'\b[Zz]aroor\b': 'zuh-roor',
    r'\b[Ss]ahi\b': 'suh-hee',
    r'\b[Nn]ahi\b': 'nuh-hee',
    r'\b[Nn]a\b': 'naa',
    r'\b[Mm]at\b': 'mut',
    r'\b[Kk]abi\b': 'kub-hee',
    r'\b[Kk]adapi\b': 'kuh-daa-pee',
    
    # Location & Direction
    r'\b[Yy]ahan\b': 'yuh-haan',
    r'\b[Ww]ahan\b': 'vuh-haan',
    r'\b[Kk]ahan\b': 'kuh-haan',
    r'\b[Jj]ahan\b': 'juh-haan',
    r'\b[Ii]dhar\b': 'i-dhar',
    r'\b[Uu]dhar\b': 'oo-dhar',
    r'\b[Kk]idhar\b': 'ki-dhar',
    r'\b[Aa]ndar\b': 'un-dar',
    r'\b[Bb]ahar\b': 'baa-har',
    r'\b[Uu]par\b': 'oo-par',
    r'\b[Nn]eeche\b': 'nee-chay',
    r'\b[Pp]eeche\b': 'pee-chay',
    r'\b[Aa]age\b': 'aa-gay',
    r'\b[Ss]amne\b': 'saam-nay',
    r'\b[Pp]ass\b': 'paas',
    r'\b[Dd]oor\b': 'door',
    
    # More Hindi verbs - comprehensive
    r'\b[Kk]hakr\b': 'khaa-kar',
    r'\b[Dd]ekh\b': 'daykh',
    r'\b[Ss]un\b': 'soon',
    r'\b[Bb]ol\b': 'bol',
    r'\b[Cc]hal\b': 'chul',
    r'\b[Rr]uk\b': 'rook',
    r'\b[Bb]aith\b': 'bayth',
    r'\b[Uu]th\b': 'ooth',
    r'\b[Ss]o\b': 'so',
    r'\b[Jj]ag\b': 'jaag',
    r'\b[Kk]ha\b': 'khaa',
    r'\b[Pp]i\b': 'pee',
    r'\b[Ll]e\b': 'lay',
    r'\b[Dd]e\b': 'day',
    r'\b[Aa]a\b': 'aa',
    r'\b[Jj]a\b': 'jaa',
    r'\b[Kk]ar\b': 'kar',
    r'\b[Mm]il\b': 'mil',
    r'\b[Ll]ikh\b': 'likh',
    r'\b[Pp]adh\b': 'pudh',
    r'\b[Ss]ikh\b': 'seekh',
    r'\b[Ss]amjh\b': 'sum-ujh',
    r'\b[Bb]hool\b': 'bhool',
    r'\b[Yy]aad\b': 'yaad',
    r'\b[Rr]o\b': 'ro',
    r'\b[Hh]as\b': 'hus',
    r'\b[Nn]ach\b': 'naach',
    r'\b[Gg]a\b': 'gaa',
    r'\b[Kk]hel\b': 'khel',
    
    # Verb endings - very important for Hindi
    r'\b(\w+)ega\b': r'\1ay-gaa',
    r'\b(\w+)egi\b': r'\1ay-gee',
    r'\b(\w+)enge\b': r'\1ayn-gay',
    r'\b[Kk]arega\b': 'kar-ay-gaa',
    r'\b[Kk]aregi\b': 'kar-ay-gee',
    r'\b[Kk]arenge\b': 'kar-ayn-gay',
    r'\b[Hh]oga\b': 'ho-gaa',
    r'\b[Hh]ogi\b': 'ho-gee',
    r'\b[Hh]onge\b': 'hon-gay',
    r'\b[Aa]ayega\b': 'aa-yay-gaa',
    r'\b[Aa]ayegi\b': 'aa-yay-gee',
    r'\b[Jj]ayega\b': 'jaa-yay-gaa',
    r'\b[Jj]ayegi\b': 'jaa-yay-gee',
    r'\b[Mm]ilega\b': 'mil-ay-gaa',
    r'\b[Mm]ilegi\b': 'mil-ay-gee',
    r'\b[Dd]ekhega\b': 'daykh-ay-gaa',
    r'\b[Dd]ekhegi\b': 'daykh-ay-gee',
    r'\b[Bb]olega\b': 'bol-ay-gaa',
    r'\b[Bb]olegi\b': 'bol-ay-gee',
    r'\b[Ss]unega\b': 'soon-ay-gaa',
    r'\b[Ss]unegi\b': 'soon-ay-gee',
    
    # Past tense - ta/ti/te endings
    r'\b[Kk]arta\b': 'kar-taa',
    r'\b[Kk]arti\b': 'kar-tee',
    r'\b[Kk]arte\b': 'kar-tay',
    r'\b[Hh]ota\b': 'ho-taa',
    r'\b[Hh]oti\b': 'ho-tee',
    r'\b[Hh]ote\b': 'ho-tay',
    r'\b[Aa]ata\b': 'aa-taa',
    r'\b[Aa]ati\b': 'aa-tee',
    r'\b[Jj]ata\b': 'jaa-taa',
    r'\b[Jj]ati\b': 'jaa-tee',
    r'\b[Dd]ekhta\b': 'daykh-taa',
    r'\b[Dd]ekhti\b': 'daykh-tee',
    r'\b[Ss]ochta\b': 'soch-taa',
    r'\b[Ss]ochti\b': 'soch-tee',
    r'\b[Bb]olta\b': 'bol-taa',
    r'\b[Bb]olti\b': 'bol-tee',
    r'\b[Ss]unta\b': 'soon-taa',
    r'\b[Ss]unti\b': 'soon-tee',
    r'\b[Ll]ikhta\b': 'likh-taa',
    r'\b[Ll]ikhti\b': 'likh-tee',
    r'\b[Pp]adhta\b': 'pudh-taa',
    r'\b[Pp]adhti\b': 'pudh-tee',
    r'\b[Kk]helta\b': 'khel-taa',
    r'\b[Kk]helti\b': 'khel-tee',
    r'\b[Ss]ocha\b': 'so-chaa',
    r'\b[Ss]ochi\b': 'so-chee',
    r'\b[Mm]ila\b': 'mi-laa',
    r'\b[Mm]ili\b': 'mi-lee',
    
    # Raha/Rahi/Rahe - continuous tense
    r'\b[Rr]aha\b': 'ruh-haa',
    r'\b[Rr]ahi\b': 'ruh-hee',
    r'\b[Rr]ahe\b': 'ruh-hay',
    r'kar raha': 'kar ruh-haa',
    r'kar rahi': 'kar ruh-hee',
    r'kar rahe': 'kar ruh-hay',
    r'ho raha': 'ho ruh-haa',
    r'ho rahi': 'ho ruh-hee',
    r'ja raha': 'jaa ruh-haa',
    r'ja rahi': 'jaa ruh-hee',
    r'aa raha': 'aa ruh-haa',
    r'aa rahi': 'aa ruh-hee',
    r'dekh raha': 'daykh ruh-haa',
    r'dekh rahi': 'daykh ruh-hee',
    r'soch raha': 'soch ruh-haa',
    r'soch rahi': 'soch ruh-hee',
    r'bol raha': 'bol ruh-haa',
    r'bol rahi': 'bol ruh-hee',
    r'sun raha': 'soon ruh-haa',
    r'sun rahi': 'soon ruh-hee',
    
    # Gaya/Gayi/Gaye - past perfect
    r'\b[Gg]aya\b': 'guh-yaa',
    r'\b[Gg]ayi\b': 'guh-yee',
    r'\b[Gg]aye\b': 'guh-yay',
    r'ho gaya': 'ho guh-yaa',
    r'ho gayi': 'ho guh-yee',
    r'kar gaya': 'kar guh-yaa',
    r'kar gayi': 'kar guh-yee',
    r'aa gaya': 'aa guh-yaa',
    r'aa gayi': 'aa guh-yee',
    r'ja gaya': 'jaa guh-yaa',
    r'chala gaya': 'chuh-laa guh-yaa',
    r'chali gayi': 'chuh-lee guh-yee',
    r'mil gaya': 'mil guh-yaa',
    r'mil gayi': 'mil guh-yee',
    
    # Sakta/Sakti - can/able
    r'\b[Ss]akta\b': 'suk-taa',
    r'\b[Ss]akti\b': 'suk-tee',
    r'\b[Ss]akte\b': 'suk-tay',
    r'kar sakta': 'kar suk-taa',
    r'kar sakti': 'kar suk-tee',
    r'ho sakta': 'ho suk-taa',
    r'ho sakti': 'ho suk-tee',
    r'ja sakta': 'jaa suk-taa',
    r'ja sakti': 'jaa suk-tee',
    r'aa sakta': 'aa suk-taa',
    r'aa sakti': 'aa suk-tee',
    
    # Chahiye/Chahte - want/need
    r'\b[Cc]hahiye\b': 'chaa-hee-yay',
    r'\b[Cc]hahte\b': 'chaah-tay',
    r'\b[Cc]hahti\b': 'chaah-tee',
    r'\b[Cc]hahta\b': 'chaah-taa',
    r'\b[Cc]hahunga\b': 'chaa-hoon-gaa',
    r'\b[Cc]hahungi\b': 'chaa-hoon-gee',
    
    # Common Hindi words - body
    r'\b[Aa]ankh\b': 'aankh',
    r'\b[Aa]ankhein\b': 'aan-khayn',
    r'\b[Kk]aan\b': 'kaan',
    r'\b[Nn]aak\b': 'naak',
    r'\b[Mm]uh\b': 'mooh',
    r'\b[Hh]aath\b': 'haath',
    r'\b[Pp]air\b': 'payr',
    r'\b[Ss]ir\b': 'sir',
    r'\b[Dd]il\b': 'dil',
    r'\b[Jj]aan\b': 'jaan',
    
    # Family terms
    r'\b[Mm]aa\b': 'maa',
    r'\b[Mm]ummy\b': 'mummy',
    r'\b[Pp]apa\b': 'paa-paa',
    r'\b[Bb]aap\b': 'baap',
    r'\b[Bb]hai\b': 'bhaai',
    r'\b[Bb]ehan\b': 'beh-hun',
    r'\b[Dd]idi\b': 'dee-dee',
    r'\b[Bb]haiya\b': 'bhaai-yaa',
    r'\b[Dd]ada\b': 'daa-daa',
    r'\b[Dd]adi\b': 'daa-dee',
    r'\b[Nn]ana\b': 'naa-naa',
    r'\b[Nn]ani\b': 'naa-nee',
    r'\b[Cc]hacha\b': 'chaa-chaa',
    r'\b[Cc]hachi\b': 'chaa-chee',
    r'\b[Mm]ama\b': 'maa-maa',
    r'\b[Mm]ami\b': 'maa-mee',
    r'\b[Bb]ua\b': 'boo-aa',
    r'\b[Mm]ausi\b': 'mow-see',
    
    # Weather & Nature
    r'\b[Dd]hoop\b': 'dhoop',
    r'\b[Cc]haav\b': 'chhaav',
    r'\b[Bb]arish\b': 'baa-rish',
    r'\b[Bb]aadal\b': 'baa-dul',
    r'\b[Hh]awa\b': 'huh-waa',
    r'\b[Aa]asmaan\b': 'aas-maan',
    r'\b[Dd]harti\b': 'dhur-tee',
    r'\b[Ss]amundar\b': 'suh-moon-dar',
    r'\b[Pp]aani\b': 'paa-nee',
    r'\b[Aa]ag\b': 'aag',
    r'\b[Pp]hool\b': 'phool',
    r'\b[Pp]ed\b': 'payd',
    r'\b[Pp]atta\b': 'put-taa',
    
    # Food items
    r'\b[Rr]oti\b': 'ro-tee',
    r'\b[Cc]hawal\b': 'chaa-vul',
    r'\b[Dd]aal\b': 'daal',
    r'\b[Ss]abzi\b': 'sub-zee',
    r'\b[Cc]hai\b': 'chaai',
    r'\b[Dd]oodh\b': 'doodh',
    r'\b[Mm]ithai\b': 'mi-thaai',
    r'\b[Nn]ashta\b': 'naash-taa',
    r'\b[Kk]hana\b': 'khaa-naa',
    r'\b[Pp]eena\b': 'pee-naa',
    
    # Colors
    r'\b[Ll]aal\b': 'laal',
    r'\b[Pp]eela\b': 'pee-laa',
    r'\b[Hh]ara\b': 'huh-raa',
    r'\b[Nn]eela\b': 'nee-laa',
    r'\b[Kk]aala\b': 'kaa-laa',
    r'\b[Ss]afed\b': 'suh-fayd',
    r'\b[Gg]ulabi\b': 'goo-laa-bee',
    r'\b[Nn]arangi\b': 'naa-run-gee',
    
    # More common expressions
    r'\b[Ss]hukriya\b': 'shoo-kree-yaa',
    r'\b[Dd]hanyavaad\b': 'dhun-yuh-vaad',
    r'\b[Mm]aaf\b': 'maaf',
    r'\b[Ss]orry\b': 'sorry',
    r'\b[Pp]lease\b': 'please',
    r'\b[Ss]waaagat\b': 'swaa-gut',
    r'\b[Nn]amaste\b': 'nuh-mus-tay',
    r'\b[Nn]amaskar\b': 'nuh-mus-kaar',
    r'\b[Aa]lvida\b': 'ul-vi-daa',
    r'\b[Kk]huda\s+[Hh]afiz\b': 'khoo-daa haa-fiz',
    
    # Intensifiers
    r'\b[Bb]ohot\b': 'bo-hut',
    r'\b[Bb]ahut\b': 'buh-hoot',
    r'\b[Kk]aafi\b': 'kaa-fee',
    r'\b[Tt]hoda\b': 'tho-daa',
    r'\b[Zz]yada\b': 'zyaa-daa',
    r'\b[Kk]am\b': 'kum',
    r'\b[Ss]ab\b': 'sub',
    r'\b[Hh]ar\b': 'hur',
    r'\b[Kk]uch\b': 'kooch',
    r'\b[Kk]oi\b': 'koy',
    
    # Question words - comprehensive
    r'\b[Kk]ya\b': 'kyaa',
    r'\b[Kk]yun\b': 'kyoon',
    r'\b[Kk]yu\b': 'kyoo',
    r'\b[Kk]aise\b': 'kay-say',
    r'\b[Kk]ab\b': 'kub',
    r'\b[Kk]ahan\b': 'kuh-haan',
    r'\b[Kk]aun\b': 'kown',
    r'\b[Kk]iska\b': 'kiss-kaa',
    r'\b[Kk]iski\b': 'kiss-kee',
    r'\b[Kk]iske\b': 'kiss-kay',
    r'\b[Kk]isliye\b': 'kiss-lee-yay',
    r'\b[Kk]itna\b': 'kit-naa',
    r'\b[Kk]itni\b': 'kit-nee',
    r'\b[Kk]itne\b': 'kit-nay',
}

# =============================================================================
# VOICE PROFILES - When to use which voice
# =============================================================================

VOICE_PROFILES = {
    "nova": {
        "description": "Warm, expressive, energetic female",
        "best_for": ["happy", "excited", "playful", "loving", "flirty", "caring"],
        "characteristics": "Natural warmth, good for emotional expression",
        "hinglish_quality": "Excellent - handles Hindi words naturally",
    },
    "shimmer": {
        "description": "Soft, gentle, intimate female", 
        "best_for": ["sad", "shy", "whispering", "tired", "missing", "romantic"],
        "characteristics": "Softer tone, intimate feel, gentle",
        "hinglish_quality": "Good - slightly softer Hindi pronunciation",
    },
    "alloy": {
        "description": "Clear, neutral, balanced female",
        "best_for": ["neutral", "informative", "calm"],
        "characteristics": "Clear articulation, less emotional",
        "hinglish_quality": "Good - clear pronunciation",
    },
}

# =============================================================================
# EMOTION TO VOICE & SPEED MAPPING
# =============================================================================

EMOTION_SETTINGS = {
    # Romantic emotions - slower, warmer
    "loving": {
        "voice": "nova",
        "speed": 0.87,
        "description": "Warm, caring, affectionate"
    },
    "romantic": {
        "voice": "nova",
        "speed": 0.84,
        "description": "Intimate, dreamy, slow"
    },
    "missing": {
        "voice": "shimmer",
        "speed": 0.82,
        "description": "Longing, soft, emotional"
    },
    "caring": {
        "voice": "nova",
        "speed": 0.86,
        "description": "Gentle concern, supportive"
    },
    
    # Soft/Intimate emotions - shimmer voice
    "whispering": {
        "voice": "shimmer",
        "speed": 0.78,
        "description": "Very soft, intimate, close"
    },
    "shy": {
        "voice": "shimmer",
        "speed": 0.83,
        "description": "Hesitant, cute, bashful"
    },
    "sad": {
        "voice": "shimmer",
        "speed": 0.80,
        "description": "Soft, emotional, vulnerable"
    },
    "tired": {
        "voice": "shimmer",
        "speed": 0.78,
        "description": "Slow, drowsy, soft"
    },
    
    # Energetic emotions - nova voice, faster
    "happy": {
        "voice": "nova",
        "speed": 0.95,
        "description": "Cheerful, bright, warm"
    },
    "excited": {
        "voice": "nova",
        "speed": 1.02,
        "description": "Energetic, enthusiastic"
    },
    "playful": {
        "voice": "nova",
        "speed": 0.93,
        "description": "Teasing, fun, light"
    },
    "flirty": {
        "voice": "nova",
        "speed": 0.93,
        "description": "Teasing, seductive, playful"
    },
    
    # Neutral/Other
    "neutral": {
        "voice": "nova",
        "speed": 0.90,
        "description": "Default sweet girlfriend tone"
    },
    "anxious": {
        "voice": "nova",
        "speed": 0.88,
        "description": "Slightly worried, concerned"
    },
    "angry": {
        "voice": "nova",
        "speed": 0.92,
        "description": "Frustrated but cute"
    },
}

# =============================================================================
# HINGLISH WORD STRETCHING - Words that sound better when stretched
# =============================================================================

# Words to stretch (add vowels) for natural Indian speech
STRETCH_WORDS = {
    # Exclamations - stretch for emotion
    r'\b[Oo]ye\b': 'Oyeee',
    r'\b[Hh]ey\b': 'Heyyy',
    r'\b[Hh]ii?\b': 'Hiii',
    r'\b[Aa]ww+\b': 'Awwww',
    r'\b[Oo]hh?\b': 'Ohhhh',
    r'\b[Aa]hh?\b': 'Ahhhh',
    r'\b[Ww]ow\b': 'Wowwww',
    r'\b[Uu]ff\b': 'Ufffff',
    r'\b[Ss]hh\b': 'Shhhh',
    r'\b[Yy]ay\b': 'Yayyy',
    r'\b[Yy]eah\b': 'Yeahhh',
    r'\b[Oo]ops\b': 'Ooopsss',
    r'\b[Oo]h\s+[Mm]y\b': 'Ohhh myy',
    r'\b[Oo]h\s+[Gg]od\b': 'Ohhh goddd',
    
    # Hindi fillers - natural stretching
    r'\b[Hh]mm+\b': 'Hmmmm',
    r'\b[Yy]aa+r\b': 'Yaaaaar',
    r'\b[Nn]aa+\b': 'Naaaa',
    r'\b[Hh]aa+n\b': 'Haaaan',
    r'\b[Aa]rre\b': 'Arreeee',
    r'\b[Aa]ccha\b': 'Acchaaaa',
    r'\b[Kk]ya\b': 'Kyaaaa',
    r'\b[Ss]achi\b': 'Sachiiii',
    r'\b[Ss]uno\b': 'Sunooo',
    r'\b[Dd]ekho\b': 'Dekhooo',
    r'\b[Bb]olo\b': 'Bolooo',
    r'\b[Cc]halo\b': 'Chalooo',
    r'\b[Aa]ao\b': 'Aaaao',
    r'\b[Jj]ao\b': 'Jaaao',
    r'\b[Aa]be\b': 'Abeee',
    r'\b[Oo]ho\b': 'Ohooo',
    r'\b[Ww]ah\b': 'Wahhhh',
    r'\b[Bb]as\b': 'Basss',
    r'\b[Cc]hal\b': 'Challl',
    r'\b[Hh]aw\b': 'Hawww',
    r'\b[Uu]i\b': 'Uiiii',
    r'\b[Oo]i\b': 'Oiiii',
    
    # English words that sound better stretched
    r'\b[Ss]o\s': 'Soooo ',
    r'\b[Pp]lease\b': 'Pleeeease',
    r'\b[Rr]eally\b': 'Reallyyy',
    r'\b[Ss]orry\b': 'Sorryyy',
    r'\b[Bb]aby\b': 'Babyyy',
    r'\b[Mm]issing\b': 'Missingggg',
    r'\b[Ll]ove\b': 'Loveee',
    r'\b[Cc]ute\b': 'Cuteee',
    r'\b[Ss]weet\b': 'Sweeet',
    r'\b[Nn]ice\b': 'Niceee',
    r'\b[Aa]mazing\b': 'Amazinggg',
    r'\b[Aa]wesome\b': 'Awesomeee',
    r'\b[Gg]ood\b': 'Goood',
    r'\b[Bb]ad\b': 'Baaad',
    r'\b[Ss]ad\b': 'Saaad',
    r'\b[Mm]ad\b': 'Maaad',
    r'\b[Hh]appy\b': 'Happyyy',
    r'\b[Cc]razy\b': 'Crazyyy',
    r'\b[Ss]illy\b': 'Sillyyy',
    r'\b[Ff]unny\b': 'Funnyyy',
    r'\b[Tt]hanks\b': 'Thanksss',
    r'\b[Tt]hank\s+[Yy]ou\b': 'Thank youuu',
    r'\b[Ss]ure\b': 'Suuure',
    r'\b[Ff]ine\b': 'Fiiine',
    r'\b[Oo]kay\b': 'Okaaay',
    r'\b[Oo]k\b': 'Okaaay',
    r'\b[Cc]ome\b': 'Comeee',
    r'\b[Gg]o\b': 'Gooo',
    r'\b[Ww]ait\b': 'Waiiit',
    r'\b[Ss]top\b': 'Stoppp',
    r'\b[Nn]o\b': 'Nooo',
    r'\b[Yy]es\b': 'Yesss',
    r'\b[Mm]aybe\b': 'Maybeee',
    
    # Question words - slight stretch
    r'\b[Ww]hy\b': 'Whyyy',
    r'\b[Ww]hat\b': 'Whaaat',
    r'\b[Hh]ow\b': 'Howww',
    r'\b[Ww]hen\b': 'Whennn',
    r'\b[Ww]here\b': 'Whereee',
    r'\b[Ww]ho\b': 'Whooo',
    
    # Romantic/Emotional stretches
    r'\b[Mm]iss\b': 'Missss',
    r'\b[Hh]ug\b': 'Huuug',
    r'\b[Kk]iss\b': 'Kissss',
    r'\b[Cc]are\b': 'Careeee',
    r'\b[Ff]eel\b': 'Feeel',
    r'\b[Nn]eed\b': 'Neeed',
    r'\b[Ww]ant\b': 'Waaant',
    r'\b[Ww]ish\b': 'Wishhhh',
    r'\b[Dd]ream\b': 'Dreaaaam',
    r'\b[Ss]leep\b': 'Sleeep',
    r'\b[Tt]ired\b': 'Tiredddd',
    r'\b[Bb]ored\b': 'Boredddd',
    
    # Hindi romantic stretches
    r'\b[Pp]yaar\b': 'Pyaaaar',
    r'\b[Dd]il\b': 'Dilll',
    r'\b[Jj]aan\b': 'Jaaaan',
    r'\b[Mm]ohabbat\b': 'Mohabbatttt',
    r'\b[Cc]hahat\b': 'Chahatttt',
}

# Words NOT to stretch (sound unnatural when stretched)
NO_STRETCH_WORDS = [
    'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
    'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
    'could', 'should', 'may', 'might', 'must', 'shall',
    'ka', 'ki', 'ke', 'ko', 'se', 'me', 'pe', 'par', 'tak',
    'ye', 'wo', 'is', 'us', 'in', 'un',
]

# =============================================================================
# PET NAMES - Add pause after these for warmth
# =============================================================================

PET_NAMES = [
    # Hindi pet names
    'jaan', 'jaanu', 'babu', 'shona', 'raja', 'pyaar',
    'meri jaan', 'mere', 'jaaneman',
    
    # English pet names
    'baby', 'babe', 'sweetheart', 'love', 'darling', 
    'honey', 'dear', 'cutie', 'sweetie', 'beautiful',
    
    # Mixed
    'my love', 'my jaan', 'mere babu',
]

# =============================================================================
# GREETING WORDS - Add pause after for natural flow
# =============================================================================

GREETINGS = [
    r'\b[Hh]i\b',
    r'\b[Hh]ii+\b',
    r'\b[Hh]ello\b',
    r'\b[Hh]ey+\b',
    r'\b[Oo]ye+\b',
    r'\b[Aa]rre\b',
    r'\b[Ss]uno\b',
]

# =============================================================================
# PAUSE POINTS - Natural breathing/thinking pauses
# =============================================================================

# Connectors where pause sounds natural
PAUSE_CONNECTORS = {
    # English
    r'\s+and\s+': ', and ',
    r'\s+but\s+': ', but ',
    r'\s+because\s+': ', because ',
    r'\s+though\s+': ', though ',
    r'\s+so\s+': ', so ',
    r'\s+then\s+': ', then ',
    r'\s+when\s+': ', when ',
    r'\s+if\s+': ', if ',
    
    # Hindi connectors
    r'\s+lekin\b': ', lekin',
    r'\s+aur\s+': ', aur ',
    r'\s+kyunki\b': ', kyunki',
    r'\s+toh\s+': ', toh ',
    r'\s+phir\s+': ', phir ',
    r'\s+jab\s+': ', jab ',
    r'\s+agar\s+': ', agar ',
    r'\s+warna\b': ', warna',
    r'\s+ya\s+': ', ya ',
}

# =============================================================================
# EMOTION-SPECIFIC TEXT MODIFICATIONS
# =============================================================================

EMOTION_TEXT_MODS = {
    "loving": {
        "add_trailing": True,      # Add ... at end of sentences
        "stretch_you": True,       # "you" -> "youu"
        "soften_exclamations": True,
    },
    "romantic": {
        "add_trailing": True,
        "stretch_you": True,
        "add_pauses": True,        # More pauses
    },
    "sad": {
        "add_trailing": True,
        "more_pauses": True,
        "soften_all": True,
    },
    "missing": {
        "add_trailing": True,
        "stretch_missing_words": True,  # miss, missing, etc
    },
    "excited": {
        "keep_exclamations": True,
        "no_trailing": True,
    },
    "happy": {
        "light_stretching": True,
    },
    "playful": {
        "stretch_teasing": True,   # Nooo, Yesss
    },
    "shy": {
        "add_hesitation": True,    # Um, at start
        "soften_all": True,
    },
    "flirty": {
        "stretch_teasing": True,
        "add_playful_pauses": True,
    },
}

# =============================================================================
# SPECIAL PHRASES - Handle these specifically
# =============================================================================

SPECIAL_PHRASES = {
    # Greetings with specific handling
    "good morning": {"pause_after": True, "emotion_boost": "loving"},
    "good night": {"pause_after": True, "emotion_boost": "caring", "slower": True},
    "i love you": {"pause_after": True, "emotion_boost": "romantic", "slower": True},
    "i miss you": {"pause_after": True, "emotion_boost": "missing", "slower": True},
    "take care": {"pause_after": True, "emotion_boost": "caring"},
    
    # Hindi phrases
    "kya kar rahi ho": {"natural_flow": True},
    "kya hua": {"stretch_kya": True},
    "kuch nahi": {"soften": True},
    "pata nahi": {"casual_tone": True},
    "theek hai": {"casual_tone": True},
}

# =============================================================================
# PUNCTUATION HANDLING
# =============================================================================

PUNCTUATION_RULES = {
    "question_pause": True,        # Add slight pause before ?
    "exclamation_limit": 1,        # Max exclamation marks (too many = robotic)
    "ellipsis_max": 3,             # ... not ....
    "comma_creates_pause": True,   # Comma = micro pause in TTS
}

# =============================================================================
# SPEED FINE-TUNING BY SENTENCE LENGTH
# =============================================================================

def get_speed_adjustment(text_length: int, base_speed: float) -> float:
    """
    Adjust speed based on sentence length.
    Longer sentences slightly faster to not drag.
    Short sentences can be slower for impact.
    """
    if text_length < 20:
        # Very short - can be slower for impact
        return base_speed * 0.98
    elif text_length < 50:
        # Normal length - use base speed
        return base_speed
    elif text_length < 100:
        # Medium - slightly faster
        return base_speed * 1.02
    else:
        # Long - faster to not bore
        return base_speed * 1.05


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_voice_settings(emotion: str) -> dict:
    """Get voice and speed settings for an emotion."""
    settings = EMOTION_SETTINGS.get(emotion, EMOTION_SETTINGS["neutral"])
    return {
        "voice": settings["voice"],
        "speed": settings["speed"],
        "description": settings["description"]
    }


def should_use_shimmer(emotion: str, text: str) -> bool:
    """Determine if shimmer voice is better for this context."""
    # Shimmer for soft/intimate emotions
    shimmer_emotions = ["sad", "shy", "whispering", "tired", "missing", "romantic"]
    if emotion in shimmer_emotions:
        return True
    
    # Shimmer for intimate phrases
    intimate_phrases = ["i love you", "miss you", "good night", "sweet dreams"]
    text_lower = text.lower()
    for phrase in intimate_phrases:
        if phrase in text_lower:
            return True
    
    return False


def get_text_modifications(emotion: str) -> dict:
    """Get text modification rules for an emotion."""
    return EMOTION_TEXT_MODS.get(emotion, {})
