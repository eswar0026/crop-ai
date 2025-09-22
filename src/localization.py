"""
Localization support for multiple languages
"""

import json
import os

class LocalizationManager:
    def __init__(self):
        self.current_language = 'en'
        self.translations = {}
        self.load_translations()
    
    def load_translations(self):
        """Load translation files"""
        translation_files = {
            'en': 'translations/en.json',
            'hi': 'translations/hi.json',
            'te': 'translations/te.json',
            'ta': 'translations/ta.json',
            'bn': 'translations/bn.json',
            'mr': 'translations/mr.json',
            'gu': 'translations/gu.json',
            'kn': 'translations/kn.json',
            'ml': 'translations/ml.json',
            'or': 'translations/or.json'
        }
        
        for lang, file_path in translation_files.items():
            try:
                if os.path.exists(file_path):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        self.translations[lang] = json.load(f)
                else:
                    # Create default translation file
                    self.translations[lang] = self._get_default_translations()
                    self._save_translation_file(lang, self.translations[lang])
            except Exception as e:
                print(f"Error loading translation for {lang}: {e}")
                self.translations[lang] = self._get_default_translations()
    
    def _get_default_translations(self):
        """Get default English translations"""
        return {
            "app_name": "CropAI",
            "nav_home": "Home",
            "nav_dashboard": "Dashboard",
            "nav_about": "About",
            "hero_title": "AI-Powered Crop Yield Prediction",
            "hero_subtitle": "Maximize your agricultural productivity with data-driven insights and intelligent recommendations for irrigation, fertilization, and pest control.",
            "btn_predict_yield": "Predict Yield",
            "btn_view_dashboard": "View Dashboard",
            "features_title": "Key Features",
            "features_subtitle": "Empowering farmers with cutting-edge AI technology",
            "feature_ai_title": "AI Prediction",
            "feature_ai_desc": "Advanced machine learning models predict crop yields with high accuracy using historical data and environmental factors.",
            "feature_recommendations_title": "Smart Recommendations",
            "feature_recommendations_desc": "Get personalized recommendations for irrigation, fertilization, and pest control tailored to your specific crop and region.",
            "feature_analytics_title": "Data Analytics",
            "feature_analytics_desc": "Comprehensive analytics and visualizations to understand trends and optimize your farming practices.",
            "prediction_form_title": "Crop Yield Prediction",
            "form_crop": "Crop Type",
            "form_year": "Crop Year",
            "form_season": "Season",
            "form_state": "State",
            "form_area": "Area (hectares)",
            "form_production": "Expected Production (tons)",
            "form_rainfall": "Annual Rainfall (mm)",
            "form_fertilizer": "Fertilizer (kg)",
            "form_pesticide": "Pesticide (kg)",
            "btn_predict": "Predict Yield",
            "results_title": "Prediction Results",
            "predicted_yield": "Predicted Yield",
            "tons_per_hectare": "tons per hectare",
            "optimization_suggestions": "Optimization Suggestions",
            "irrigation_recommendations": "Irrigation Recommendations",
            "fertilization_tips": "Fertilization Tips",
            "pest_control_tips": "Pest Control Tips",
            "feature_importance": "Feature Importance",
            "loading_text": "Analyzing your data...",
            "loading_subtitle": "Please wait while our AI models process your information.",
            "error_generic": "An error occurred. Please try again.",
            "error_network": "Network error. Please check your connection.",
            "success_prediction": "Prediction completed successfully!",
            "dashboard_title": "Analytics Dashboard",
            "dashboard_subtitle": "Comprehensive insights into crop yield data and trends",
            "stats_total_records": "Total Records",
            "stats_crop_types": "Crop Types",
            "stats_states": "States",
            "stats_avg_yield": "Avg Yield (tons/ha)",
            "chart_top_crops": "Top Performing Crops",
            "chart_top_states": "Top Performing States",
            "table_title": "Dataset Overview",
            "about_title": "About CropAI",
            "about_subtitle": "Revolutionizing agriculture through artificial intelligence",
            "mission_title": "Our Mission",
            "mission_text": "To empower farmers with AI-driven insights that increase agricultural productivity by at least 10% through data-driven decision making.",
            "tech_title": "Technology Stack",
            "tech_subtitle": "Built with modern technologies for maximum performance and scalability",
            "impact_title": "Our Impact",
            "impact_subtitle": "Empowering farmers to make data-driven decisions",
            "impact_productivity": "Increased Productivity",
            "impact_productivity_desc": "Farmers using our platform see an average 10-15% increase in crop yields through optimized practices.",
            "impact_cost": "Cost Reduction",
            "impact_cost_desc": "Optimized fertilizer and pesticide usage reduces input costs by 20-30% while maintaining yield quality.",
            "impact_sustainable": "Sustainable Farming",
            "impact_sustainable_desc": "Data-driven recommendations promote sustainable agricultural practices and environmental conservation.",
            "get_started_title": "Get Started Today",
            "get_started_text": "Join thousands of farmers who are already benefiting from AI-powered agricultural insights.",
            "btn_start_predicting": "Start Predicting",
            "footer_text": "AI-powered crop yield prediction and optimization platform for farmers.",
            "footer_copyright": "All rights reserved."
        }
    
    def _save_translation_file(self, lang, translations):
        """Save translation file"""
        try:
            os.makedirs('translations', exist_ok=True)
            file_path = f'translations/{lang}.json'
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(translations, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving translation file for {lang}: {e}")
    
    def set_language(self, language):
        """Set current language"""
        if language in self.translations:
            self.current_language = language
            return True
        return False
    
    def get_text(self, key, language=None):
        """Get translated text for a key"""
        lang = language or self.current_language
        
        if lang in self.translations and key in self.translations[lang]:
            return self.translations[lang][key]
        elif 'en' in self.translations and key in self.translations['en']:
            return self.translations['en'][key]
        else:
            return key  # Return key if translation not found
    
    def get_available_languages(self):
        """Get list of available languages"""
        return list(self.translations.keys())
    
    def get_language_name(self, lang_code):
        """Get language name from code"""
        language_names = {
            'en': 'English',
            'hi': 'हिन्दी',
            'te': 'తెలుగు',
            'ta': 'தமிழ்',
            'bn': 'বাংলা',
            'mr': 'मराठी',
            'gu': 'ગુજરાતી',
            'kn': 'ಕನ್ನಡ',
            'ml': 'മലയാളം',
            'or': 'ଓଡ଼ିଆ'
        }
        return language_names.get(lang_code, lang_code)

# Create translation files for Indian languages
def create_translation_files():
    """Create translation files for Indian languages"""
    translations = {
        'hi': {  # Hindi
            "app_name": "क्रॉपएआई",
            "nav_home": "होम",
            "nav_dashboard": "डैशबोर्ड",
            "nav_about": "के बारे में",
            "hero_title": "एआई-संचालित फसल उत्पादन भविष्यवाणी",
            "hero_subtitle": "सिंचाई, उर्वरक और कीट नियंत्रण के लिए डेटा-संचालित अंतर्दृष्टि और बुद्धिमान सिफारिशों के साथ अपनी कृषि उत्पादकता को अधिकतम करें।",
            "btn_predict_yield": "उत्पादन भविष्यवाणी",
            "btn_view_dashboard": "डैशबोर्ड देखें",
            "features_title": "मुख्य विशेषताएं",
            "features_subtitle": "किसानों को अत्याधुनिक एआई तकनीक से सशक्त बनाना",
            "feature_ai_title": "एआई भविष्यवाणी",
            "feature_ai_desc": "उन्नत मशीन लर्निंग मॉडल ऐतिहासिक डेटा और पर्यावरणीय कारकों का उपयोग करके उच्च सटीकता के साथ फसल उत्पादन की भविष्यवाणी करते हैं।",
            "feature_recommendations_title": "स्मार्ट सिफारिशें",
            "feature_recommendations_desc": "अपनी विशिष्ट फसल और क्षेत्र के अनुरूप सिंचाई, उर्वरक और कीट नियंत्रण के लिए व्यक्तिगत सिफारिशें प्राप्त करें।",
            "feature_analytics_title": "डेटा एनालिटिक्स",
            "feature_analytics_desc": "ट्रेंड को समझने और अपनी खेती की प्रथाओं को अनुकूलित करने के लिए व्यापक एनालिटिक्स और विज़ुअलाइज़ेशन।",
            "prediction_form_title": "फसल उत्पादन भविष्यवाणी",
            "form_crop": "फसल प्रकार",
            "form_year": "फसल वर्ष",
            "form_season": "मौसम",
            "form_state": "राज्य",
            "form_area": "क्षेत्र (हेक्टेयर)",
            "form_production": "अपेक्षित उत्पादन (टन)",
            "form_rainfall": "वार्षिक वर्षा (मिमी)",
            "form_fertilizer": "उर्वरक (किलो)",
            "form_pesticide": "कीटनाशक (किलो)",
            "btn_predict": "उत्पादन भविष्यवाणी",
            "results_title": "भविष्यवाणी परिणाम",
            "predicted_yield": "भविष्यवाणी उत्पादन",
            "tons_per_hectare": "टन प्रति हेक्टेयर",
            "optimization_suggestions": "अनुकूलन सुझाव",
            "irrigation_recommendations": "सिंचाई सिफारिशें",
            "fertilization_tips": "उर्वरक सुझाव",
            "pest_control_tips": "कीट नियंत्रण सुझाव",
            "feature_importance": "विशेषता महत्व",
            "loading_text": "आपका डेटा विश्लेषण कर रहे हैं...",
            "loading_subtitle": "कृपया प्रतीक्षा करें जब तक हमारे एआई मॉडल आपकी जानकारी को संसाधित करते हैं।",
            "error_generic": "एक त्रुटि हुई। कृपया पुनः प्रयास करें।",
            "error_network": "नेटवर्क त्रुटि। कृपया अपना कनेक्शन जांचें।",
            "success_prediction": "भविष्यवाणी सफलतापूर्वक पूरी हुई!",
            "dashboard_title": "एनालिटिक्स डैशबोर्ड",
            "dashboard_subtitle": "फसल उत्पादन डेटा और रुझानों में व्यापक अंतर्दृष्टि",
            "stats_total_records": "कुल रिकॉर्ड",
            "stats_crop_types": "फसल प्रकार",
            "stats_states": "राज्य",
            "stats_avg_yield": "औसत उत्पादन (टन/हेक्टेयर)",
            "chart_top_crops": "शीर्ष प्रदर्शन करने वाली फसलें",
            "chart_top_states": "शीर्ष प्रदर्शन करने वाले राज्य",
            "table_title": "डेटासेट अवलोकन",
            "about_title": "क्रॉपएआई के बारे में",
            "about_subtitle": "कृत्रिम बुद्धिमत्ता के माध्यम से कृषि में क्रांति",
            "mission_title": "हमारा मिशन",
            "mission_text": "डेटा-संचालित निर्णय लेने के माध्यम से किसानों को एआई-संचालित अंतर्दृष्टि प्रदान करना जो कृषि उत्पादकता को कम से कम 10% बढ़ाती है।",
            "tech_title": "तकनीकी स्टैक",
            "tech_subtitle": "अधिकतम प्रदर्शन और स्केलेबिलिटी के लिए आधुनिक तकनीकों के साथ निर्मित",
            "impact_title": "हमारा प्रभाव",
            "impact_subtitle": "किसानों को डेटा-संचालित निर्णय लेने में सशक्त बनाना",
            "impact_productivity": "बढ़ी हुई उत्पादकता",
            "impact_productivity_desc": "हमारे प्लेटफॉर्म का उपयोग करने वाले किसान अनुकूलित प्रथाओं के माध्यम से फसल उत्पादन में औसतन 10-15% वृद्धि देखते हैं।",
            "impact_cost": "लागत में कमी",
            "impact_cost_desc": "अनुकूलित उर्वरक और कीटनाशक उपयोग उत्पादन गुणवत्ता बनाए रखते हुए इनपुट लागत को 20-30% कम करता है।",
            "impact_sustainable": "टिकाऊ खेती",
            "impact_sustainable_desc": "डेटा-संचालित सिफारिशें टिकाऊ कृषि प्रथाओं और पर्यावरण संरक्षण को बढ़ावा देती हैं।",
            "get_started_title": "आज ही शुरू करें",
            "get_started_text": "हजारों किसानों में शामिल हों जो पहले से ही एआई-संचालित कृषि अंतर्दृष्टि से लाभान्वित हो रहे हैं।",
            "btn_start_predicting": "भविष्यवाणी शुरू करें",
            "footer_text": "किसानों के लिए एआई-संचालित फसल उत्पादन भविष्यवाणी और अनुकूलन प्लेटफॉर्म।",
            "footer_copyright": "सभी अधिकार सुरक्षित।"
        },
        'te': {  # Telugu
            "app_name": "క్రాప్AI",
            "nav_home": "హోమ్",
            "nav_dashboard": "డాష్‌బోర్డ్",
            "nav_about": "గురించి",
            "hero_title": "AI-ఆధారిత పంట దిగుబడి అంచనా",
            "hero_subtitle": "సాగు, ఎరువులు మరియు కీటక నియంత్రణ కోసం డేటా-ఆధారిత అంతర్దృష్టులు మరియు తెలివైన సిఫార్సులతో మీ వ్యవసాయ ఉత్పాదకతను గరిష్టంగా చేయండి.",
            "btn_predict_yield": "దిగుబడి అంచనా",
            "btn_view_dashboard": "డాష్‌బోర్డ్ చూడండి",
            "features_title": "ముఖ్య లక్షణాలు",
            "features_subtitle": "కర్ణాటక AI సాంకేతికతతో రైతులను శక్తివంతం చేయడం",
            "feature_ai_title": "AI అంచనా",
            "feature_ai_desc": "చరిత్రాత్మక డేటా మరియు పర్యావరణ కారకాలను ఉపయోగించి అధిక ఖచ్చితత్వంతో పంట దిగుబడులను అంచనా వేసే అధునాతన మెషిన్ లెర్నింగ్ మోడల్స్.",
            "feature_recommendations_title": "స్మార్ట్ సిఫార్సులు",
            "feature_recommendations_desc": "మీ నిర్దిష్ట పంట మరియు ప్రాంతానికి అనుగుణంగా సాగు, ఎరువులు మరియు కీటక నియంత్రణ కోసం వ్యక్తిగత సిఫార్సులు పొందండి.",
            "feature_analytics_title": "డేటా విశ్లేషణ",
            "feature_analytics_desc": "ప్రవృత్తులను అర్థం చేసుకోవడానికి మరియు మీ వ్యవసాయ పద్ధతులను ఆప్టిమైజ్ చేయడానికి సమగ్ర విశ్లేషణ మరియు విజువలైజేషన్.",
            "prediction_form_title": "పంట దిగుబడి అంచనా",
            "form_crop": "పంట రకం",
            "form_year": "పంట సంవత్సరం",
            "form_season": "కాలం",
            "form_state": "రాష్ట్రం",
            "form_area": "విస్తీర్ణం (హెక్టార్లు)",
            "form_production": "అంచనా ఉత్పత్తి (టన్నులు)",
            "form_rainfall": "వార్షిక వర్షపాతం (మిమీ)",
            "form_fertilizer": "ఎరువు (కిలోలు)",
            "form_pesticide": "కీటకనాశకం (కిలోలు)",
            "btn_predict": "దిగుబడి అంచనా",
            "results_title": "అంచనా ఫలితాలు",
            "predicted_yield": "అంచనా దిగుబడి",
            "tons_per_hectare": "టన్నులు హెక్టారుకు",
            "optimization_suggestions": "ఆప్టిమైజేషన్ సూచనలు",
            "irrigation_recommendations": "సాగు సిఫార్సులు",
            "fertilization_tips": "ఎరువు చిట్కాలు",
            "pest_control_tips": "కీటక నియంత్రణ చిట్కాలు",
            "feature_importance": "లక్షణ ప్రాముఖ్యత",
            "loading_text": "మీ డేటాను విశ్లేషిస్తున్నాము...",
            "loading_subtitle": "మా AI మోడల్స్ మీ సమాచారాన్ని ప్రాసెస్ చేస్తున్నప్పుడు దయచేసి వేచి ఉండండి.",
            "error_generic": "ఒక లోపం సంభవించింది. దయచేసి మళ్లీ ప్రయత్నించండి.",
            "error_network": "నెట్‌వర్క్ లోపం. దయచేసి మీ కనెక్షన్‌ను తనిఖీ చేయండి.",
            "success_prediction": "అంచనా విజయవంతంగా పూర్తయింది!",
            "dashboard_title": "విశ్లేషణ డాష్‌బోర్డ్",
            "dashboard_subtitle": "పంట దిగుబడి డేటా మరియు ప్రవృత్తులలో సమగ్ర అంతర్దృష్టులు",
            "stats_total_records": "మొత్తం రికార్డులు",
            "stats_crop_types": "పంట రకాలు",
            "stats_states": "రాష్ట్రాలు",
            "stats_avg_yield": "సగటు దిగుబడి (టన్నులు/హెక్టారు)",
            "chart_top_crops": "అత్యుత్తమ పనితీరు పంటలు",
            "chart_top_states": "అత్యుత్తమ పనితీరు రాష్ట్రాలు",
            "table_title": "డేటాసెట్ అవలోకనం",
            "about_title": "క్రాప్AI గురించి",
            "about_subtitle": "కృత్రిమ మేధస్సు ద్వారా వ్యవసాయంలో విప్లవం",
            "mission_title": "మా లక్ష్యం",
            "mission_text": "డేటా-ఆధారిత నిర్ణయం తీసుకోవడం ద్వారా వ్యవసాయ ఉత్పాదకతను కనీసం 10% పెంచే AI-ఆధారిత అంతర్దృష్టులతో రైతులను శక్తివంతం చేయడం.",
            "tech_title": "సాంకేతిక స్టాక్",
            "tech_subtitle": "గరిష్ట పనితీరు మరియు స్కేలబిలిటీ కోసం ఆధునిక సాంకేతికతలతో నిర్మించబడింది",
            "impact_title": "మా ప్రభావం",
            "impact_subtitle": "రైతులను డేటా-ఆధారిత నిర్ణయాలు తీసుకోవడానికి శక్తివంతం చేయడం",
            "impact_productivity": "పెరిగిన ఉత్పాదకత",
            "impact_productivity_desc": "మా ప్లాట్‌ఫారమ్‌ను ఉపయోగించే రైతులు ఆప్టిమైజ్ చేసిన పద్ధతుల ద్వారా పంట దిగుబడులలో సగటు 10-15% పెరుగుదల చూస్తారు.",
            "impact_cost": "ఖర్చు తగ్గింపు",
            "impact_cost_desc": "ఆప్టిమైజ్ చేసిన ఎరువు మరియు కీటకనాశక వినియోగం దిగుబడి నాణ్యతను నిర్వహిస్తూ ఇన్‌పుట్ ఖర్చులను 20-30% తగ్గిస్తుంది.",
            "impact_sustainable": "స్థిరమైన వ్యవసాయం",
            "impact_sustainable_desc": "డేటా-ఆధారిత సిఫార్సులు స్థిరమైన వ్యవసాయ పద్ధతులను మరియు పర్యావరణ పరిరక్షణను ప్రోత్సహిస్తాయి.",
            "get_started_title": "ఈరోజే ప్రారంభించండి",
            "get_started_text": "ఇప్పటికే AI-ఆధారిత వ్యవసాయ అంతర్దృష్టుల నుండి ప్రయోజనం పొందుతున్న వేలాది రైతులలో చేరండి.",
            "btn_start_predicting": "అంచనా ప్రారంభించండి",
            "footer_text": "రైతుల కోసం AI-ఆధారిత పంట దిగుబడి అంచనా మరియు ఆప్టిమైజేషన్ ప్లాట్‌ఫారమ్.",
            "footer_copyright": "అన్ని హక్కులు ప్రత్యేకించబడ్డాయి."
        }
    }
    
    # Create translation files
    for lang, translation in translations.items():
        try:
            os.makedirs('translations', exist_ok=True)
            file_path = f'translations/{lang}.json'
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(translation, f, ensure_ascii=False, indent=2)
            print(f"Created translation file: {file_path}")
        except Exception as e:
            print(f"Error creating translation file for {lang}: {e}")

if __name__ == "__main__":
    # Create translation files
    create_translation_files()
    
    # Test localization manager
    loc_manager = LocalizationManager()
    
    # Test different languages
    for lang in ['en', 'hi', 'te']:
        loc_manager.set_language(lang)
        print(f"\nLanguage: {lang}")
        print(f"App Name: {loc_manager.get_text('app_name')}")
        print(f"Hero Title: {loc_manager.get_text('hero_title')}")
        print(f"Available languages: {loc_manager.get_available_languages()}")
