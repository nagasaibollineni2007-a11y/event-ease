import React, { createContext, useContext, useState } from 'react';
import en from '../locales/en.json';
import te from '../locales/te.json';
import ta from '../locales/ta.json';
import hi from '../locales/hi.json';

type LangCode = 'en' | 'te' | 'ta' | 'hi';

const dictionaries: Record<LangCode, any> = { en, te, ta, hi };

interface LanguageContextValue {
  lang: LangCode;
  setLang: (lang: LangCode) => void;
  t: (path: string) => string;
}

const LanguageContext = createContext<LanguageContextValue | undefined>(undefined);

export const LanguageProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [lang, setLangState] = useState<LangCode>(
    (localStorage.getItem('ee_lang') as LangCode) || 'en'
  );

  const setLang = (newLang: LangCode) => {
    setLangState(newLang);
    localStorage.setItem('ee_lang', newLang);
  };

  const t = (path: string): string => {
    const keys = path.split('.');
    let current = dictionaries[lang];
    for (const k of keys) {
      current = current?.[k];
    }
    if (typeof current === 'string') return current;
    let fallback = dictionaries.en;
    for (const k of keys) {
      fallback = fallback?.[k];
    }
    return typeof fallback === 'string' ? fallback : path;
  };

  return (
    <LanguageContext.Provider value={{ lang, setLang, t }}>
      {children}
    </LanguageContext.Provider>
  );
};

export const useLanguage = () => {
  const ctx = useContext(LanguageContext);
  if (!ctx) throw new Error('useLanguage must be used within LanguageProvider');
  return ctx;
};
