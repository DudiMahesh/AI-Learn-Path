export const SUPPORTED_LANGUAGES = [
  { code: 'en', label: 'English', speechLocale: 'en-IN' },
  { code: 'hi', label: 'हिन्दी (Hindi)', speechLocale: 'hi-IN' },
  { code: 'ta', label: 'தமிழ் (Tamil)', speechLocale: 'ta-IN' },
  { code: 'te', label: 'తెలుగు (Telugu)', speechLocale: 'te-IN' },
  { code: 'kn', label: 'ಕನ್ನಡ (Kannada)', speechLocale: 'kn-IN' },
  { code: 'bn', label: 'বাংলা (Bengali)', speechLocale: 'bn-IN' },
];

const TRANSLATIONS = {
  en: {
    askPlaceholder: 'Ask any NEET Physics, Chemistry, or Biology question, or use Voice Mic...',
    socraticMode: 'Socratic Mode',
    masterclassMode: 'Masterclass Mode',
    listening: 'Listening...',
    speak: 'Voice Input',
    readAloud: 'Listen',
    stopReading: 'Stop',
    languageLabel: 'Language',
  },
  hi: {
    askPlaceholder: 'NEET भौतिकी, रसायन या जीव विज्ञान का कोई भी प्रश्न पूछें या माइक का उपयोग करें...',
    socraticMode: 'सुकराती मोड (Socratic)',
    masterclassMode: 'मास्टरक्लास मोड',
    listening: 'सुन रहा हूँ...',
    speak: 'वॉइस इनपुट',
    readAloud: 'सुनें',
    stopReading: 'रोकें',
    languageLabel: 'भाषा',
  },
  ta: {
    askPlaceholder: 'NEET இயற்பியல், வேதியியல் அல்லது உயிரியல் கேள்வியைக் கேளுங்கள்...',
    socraticMode: 'சாக்ரடீஸ் முறை (Socratic)',
    masterclassMode: 'மாஸ்டர்கிளாஸ் முறை',
    listening: 'கேட்கிறது...',
    speak: 'குரல் உள்ளீடு',
    readAloud: 'கேள்',
    stopReading: 'நிறுத்து',
    languageLabel: 'மொழி',
  },
};

export const getSavedLanguage = () => {
  try {
    return localStorage.getItem('ai_learnpath_lang') || 'en';
  } catch {
    return 'en';
  }
};

export const saveLanguage = (code) => {
  try {
    localStorage.setItem('ai_learnpath_lang', code);
  } catch {}
};

export const tTutor = (langCode, key) => {
  const dict = TRANSLATIONS[langCode] || TRANSLATIONS.en;
  return dict[key] || TRANSLATIONS.en[key] || key;
};
