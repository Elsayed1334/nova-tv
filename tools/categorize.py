#!/usr/bin/env python3
"""Categorise the Nilesat directory by name/country keywords (Arabic + English).

Uncertain channels stay in «عام» on purpose instead of being guessed.
"""
import json, re, sys

RULES = [
    ("أخبار", r"news|cgtn|rudaw|akhbar|إخبار|اخبار|أخبار|الاخبارية|إخبارية|newstv|hadath|الحدث|alarabiya|العربية|alghad|الغد|extra\s*live|ekhbariya|press\s*tv|alalam|mayadeen|الميادين|rt\s*arabic|روسيا اليوم|sky\s*news|سكاي|cnn|bbc|france\s*24|dw|trt|euronews|الجزيرة|aljazeera|al\s*hurra|الحرة|24\s*tv|العالم|العهد|أخبار|عاجل|alnahar\s*tv|النهار|kahera\s*wal\s*nas|القاهرة والناس|ten\s*tv|dmc\s*news|sada\s*el\s*balad|صدى البلد|العاصمة|alasema|المحور|elmehwar|al\s*ghad|alarab|العربي|al\s*hurra"),
    ("رياضة", r"sport|رياض|رياضة|ملاعب|beIN|بين سبورت|al\s*kass|الكأس|zamalek|الزمالك|ahly|الأهلي|الاهلي|ssc|دوري|goal|kora|الكورة|stadium"),
    ("دينية", r"quran|قرآن|قران|qur'an|sunna|سنة|sunnah|دين|إسلام|اسلام|islam|فتوى|azhar|الأزهر|الازهر|church|كنيسة|قبط|agapy|أجابي|magd|المجد|karma|الكرمة|kalema|الكلمة|grace|النعمة|noursat|نورسات|taqwa|التقوى|hedaya|الهداية|fath|الفتح|basira|البصيرة|saeedah|السعيدة|resalah|الرسالة|mecca|مكة|madina|المدينة|alkawthar|الكوثر|thikrayat|ذكريات|روحانيات|rawhaniat"),
    ("أطفال", r"kids|أطفال|اطفال|cartoon|كرتون|toon|سبيستون|spacetoon|طيور|majid|ماجد|baraem|براعم|junior|jeem|جيم"),
    ("تعليم", r"madrasa|madrasetna|مدرسة|تعليم|education|school|nile\s*education|nile\s*culture|ثقافة|culture|university|جامعة|academy|أكاديمية|elm|علم|learning|know"),
    ("طبخ", r"food|طبخ|مطبخ|kitchen|cuisine|chef|shawarma|مأكولات"),
    ("أفلام", r"cinema|سينما|movie|movies|film|أفلام|افلام|mbc\s*2|mbc\s*max|mbc\s*action|روتانا سينما|rotana\s*cinema|cima|سيما|box\s*office|drama\s*plus"),
    ("دراما", r"drama|دراما|مسلسل|mosalsal|series|حكايات|hikayat|one\s*drama|on\s*drama|cbc\s*drama|panorama|بانوراما|zaman|زمن"),
    ("موسيقى", r"music|موسيق|طرب|tarab|mazzika|مزيكا|rotana\s*clip|rotana\s*classic|clip|classic|fm|radio|راديو|أغاني|اغاني|nagham|نغم|mazaj|مزاج"),
    ("وثائقية", r"document|وثائق|ناشيونال|national\s*geo|nat\s*geo|discovery|dawn|nature|history|تاريخ|عالم|science|علوم"),
    ("منوعات", r"variety|منوع|ترفيه|life|حياة|hayah|الحياة|dmc|on\s*e|cbc|mix|هيا|beity|بيتي|top|زمن|sahar|سهر|layal|ليال|nagham"),
    ("قنوات رسمية", r"^(saudi|oman|qatar|kuwait|bahrain|sudan|yemen|jordan|syria|egyptian|egypt|nile|iraq|libya|palestine|al\s*aoula|al\s*maghrib|2m|al\s*masriya|mubashir|المصرية|السعودية|العمانية|القطرية|الكويتية|السورية|الأردنية|السودانية|اليمنية|العراقية|الليبية|الفلسطينية)\b"),
]


# Curated brand/known-channel map (checked by hand against the LyngSat list).
BRANDS = [
    ("أخبار", r"alikhbaria|al-nahar|elnahar|nahar tv|mehwar|el mehwar|^ten$|al sabah|alsharqiya|al sharqiya|mamlaka|saudia alaan|ekhbariya|kurdistan 24|rudaw|almasirah|alahad|alghad|al quds|quds today|alaraby|mayadeen|al hadath|hadath|alahad tv|asharq business|bloomberg|cnbc|alhurra|hurra|24|press|alalam|al alam|alarabiya|al arabiya|ajm|alqahera|kahera|sada|alghad|alghad tv|misr al zeraya"),
    ("رياضة", r"dubai racing|arryadia|el heddaf|heddaf|padel|red bull|outdoor channel|fishing|ginx|olympics|al kass|kass|ssc|sport"),
    ("دينية", r"al rahma|al salam|al iman|aliman|al-sirat|sirat|thaqalayn|imam reza|maaref|menhag|haqiqa|dua channel|riyad al salihin|naeem|almajd|al-majd|agapy|moled|taha tv|hodhod|nabaa|zad tv|mta 3|tv 5 coran|assadissa|alkofiya|kofiya|karbala|al rasheed|supreme master|daystar|angel tv|kto|sat 7"),
    ("أطفال", r"toyor|karameesh|mbc 3|majid|spacetoon|toon|kids"),
    ("أفلام", r"zee aflam|mbc 2|mbc bollywood|mbc max|mbc action|cima|cinema|box office"),
    ("دراما", r"zee alwan|mbc 4|drama|mosalsal|series|hikayat|panorama"),
    ("موسيقى", r"rotana khalejia|rotana clip|rotana classic|wanasah|mazzika|tarab|nagham|fm$|radio"),
    ("منوعات", r"mbc masr|mbc iraq|lbc|mbc 5|mbc mood|dubai tv|sama dubai|abu dhabi tv|al emarat|yas tv|baynounah|ajman tv|fujairah tv|al dafrah|sharjah|watania|elwatania|el hayat|elhiwar|hannibal|attessia|telvza|tunisna|carthage|nessma|echorouk|ennahar|el bilad|samira|el djaza|canal alg|entv|thalitha|^tv [4-9]$|tele maroc|al aoula|al maghribia|laayoune|tamazight|berbere|chebab|athaqafia|2m tv|medi 1|al thaqafeya|samira|bahia|el janoubiya|insen tv|telvza|qbc|^a tv$|atv|utv|aic|chada|lana tv|sbn|me sat|alittihad|al janoub|eshraq|al mashhad|al shahed|al sumaria|alsumaria|dijlah|ana dejlah|baghdad|rabiaa|ntv iraq|1 iraq|alrasheed|rudaw|kurdistan tv|zagros|cira|ronahi|payam|bangawaz|zarok|turkmeneli|sahar|al watan|oyoun|hadramout|hadhramaut|aden tv|reef yemen|saba tv|anbar|joumhouriyah|qanaat|elnas|al nada|shams tv|modern mti|tv5monde|world fashion|arirang|kbs world|ginx|supreme|^tv \d"),
    ("قنوات رسمية", r"saudi tv|oman tv|qatar tv|kuwait tv|bahrain|sudan tv|yemen tv|jordan tv|syria tv|egyptian tv|egypt tv|nile tv|nile culture|iraq tv|libya|palestine tv|al aoula|al masriya|mubashir|watania|sbc|abu dhabi tv|al emarat|dubai tv|sharjah|ajman|fujairah|al dafrah|qatar tv 2|oman tv cultural|saudia|al ekhbariya|alriyadhia|al-saudi"),
]

def categorize(name, country=""):
    low = (name or "").lower()
    for cat, pat in RULES:
        if re.search(pat, low):
            return cat
    for cat, pat in BRANDS:
        if re.search(pat, low):
            return cat
    return "عام"

def main():
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    for c in d:
        c["c"] = categorize(c["n"], c.get("co", ""))
    json.dump(d, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    from collections import Counter
    cnt = Counter(c["c"] for c in d)
    for k, v in cnt.most_common():
        print(f"{k}: {v}")
    print("عام %", round(100 * cnt["عام"] / len(d), 1))

if __name__ == "__main__":
    main()
