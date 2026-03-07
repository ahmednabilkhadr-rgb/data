import pandas as pd

input_file = "data-main/Healthcare.csv" 
output_excel = "Healthcare_جاهز_للدكتور.xlsx"

# قاموس ترجمة للأمراض والأعراض الشائعة في ملفك
translate_dict = {
    'Disease': 'المرض',
    'Symptoms': 'الأعراض',
    'Allergy': 'حساسية',
    'Thyroid Disorder': 'اضطراب الغدة الدرقية',
    'Influenza': 'إنفلونزا',
    'Stroke': 'سكتة دماغية',
    'Heart Disease': 'أمراض القلب',
    'Food Poisoning': 'تسمم غذائي',
    'Bronchitis': 'التهاب الشعب الهوائية',
    'COVID-19': 'كوفيد-19',
    'Dermatitis': 'التهاب جلدي',
    'Diabetes': 'السكري',
    'Arthritis': 'التهاب المفاصل',
    'Sinusitis': 'التهاب الجيوب الأنفية',
    'Dementia': 'خرف',
    'Parkinson\'s': 'باركنسون (الشلل الرعاش)',
    'Obesity': 'سمنة مفرطة',
    'fever': 'حمى',
    'back pain': 'ألم ظهر',
    'shortness of breath': 'ضيق تنفس',
    'insomnia': 'أرق',
    'weight loss': 'فقدان وزن',
    'sore throat': 'احتقان حلق',
    'vomiting': 'قيء',
    'diarrhea': 'إسهال',
    'blurred vision': 'زغللة عين',
    'depression': 'اكتئاب',
    'swelling': 'تورم',
    'appetite loss': 'فقدان شهية',
    'nausea': 'غثيان',
    'dizziness': 'دوار',
    'fatigue': 'إرهاق',
    'cough': 'سعال',
    'anxiety': 'قلق'
}

def translate_text(text):
    if pd.isna(text): return text
    # بنحول النص لسمول عشان نعرف نترجمه
    text_lower = str(text).lower()
    for eng, arb in translate_dict.items():
        if eng.lower() in text_lower:
            text_lower = text_lower.replace(eng.lower(), arb)
    return text_lower

try:
    df = pd.read_csv(input_file)
    
    # اختيار الأعمدة
    final_df = df[['Disease', 'Symptoms']].copy()
    
    # تطبيق الترجمة على الأعمدة
    final_df['المرض بالعربي'] = final_df['Disease'].map(lambda x: translate_dict.get(x, x))
    final_df['الأعراض بالعربي'] = final_df['Symptoms'].apply(translate_text)
    
    # إعادة ترتيب الأعمدة لشكل شيك
    final_df = final_df[['Disease', 'المرض بالعربي', 'Symptoms', 'الأعراض بالعربي']]
    
    # حفظ الملف (تأكدي إنه مقفول!)
    final_df.to_excel(output_excel, index=False)
    
    print("-" * 30)
    print(f"✅ مبروك يا جنة! تم إنشاء الملف المترجم بنجاح.")
    print("-" * 30)

except Exception as e:
    print(f"❌ فيه مشكلة: {e}")