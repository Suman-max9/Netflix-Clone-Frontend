const language = document.querySelector('#language');
const settings = document.querySelector('dialog');
const remember = document.querySelector('#remember');
const warning = settings.querySelector('[role="alert"]');
const storageKey = 'netflixDemo.language';

const hindi = {
    signIn: 'साइन इन',
    headline: 'अनगिनत फ़िल्में, टीवी',
    headlineEnd: 'शो और बहुत कुछ',
    pricing: 'सिर्फ़ 2.99 अमेरिकी डॉलर से शुरू। कभी भी कैंसल करें।',
    invitation: 'देखने के लिए तैयार हैं? सदस्यता शुरू या फिर से चालू करने के लिए अपना ईमेल डालें।',
    start: 'शुरू करें >',
    tv: 'अपने टीवी पर देखें',
    tvBody: 'स्मार्ट टीवी, PlayStation, Xbox, Chromecast, Apple TV, Blu-ray प्लेयर और अन्य डिवाइस पर देखें।',
    downloads: 'ऑफ़लाइन देखने के लिए शो डाउनलोड करें',
    downloadsBody: 'अपने पसंदीदा शो सेव करें और जब चाहें देखें।',
    everywhere: 'कहीं भी देखें',
    everywhereBody: 'अपने फ़ोन, टैबलेट, लैपटॉप और टीवी पर अनगिनत फ़िल्में और टीवी शो देखें।',
    kids: 'बच्चों के लिए प्रोफ़ाइल बनाएँ',
    kidsBody: 'बच्चों को उनकी पसंद के किरदारों के साथ रोमांचक सफ़र पर भेजें। बच्चों की यह खास दुनिया आपकी सदस्यता में शामिल है।',
    faq: 'अक्सर पूछे जाने वाले सवाल',
    what: 'Netflix क्या है?',
    whatAnswer: 'Netflix एक सदस्यता सेवा है जिस पर आप फ़िल्में, टीवी शो, डॉक्यूमेंट्री और बहुत कुछ देख सकते हैं।',
    cost: 'Netflix का कितना खर्च आता है?',
    costAnswer: 'प्लान और कीमतें देश के अनुसार अलग हैं। साइन अप करते समय Netflix पर उपलब्ध प्लान देखें।',
    catalogue: 'मैं Netflix पर क्या देख सकता हूँ?',
    catalogueAnswer: 'आप फ़िल्में, सीरीज़, डॉक्यूमेंट्री, ऐनिमे और बच्चों के शो देख सकते हैं। उपलब्धता क्षेत्र के अनुसार बदलती है।',
    where: 'मैं कहाँ देख सकता हूँ?',
    whereAnswer: 'Netflix ऐप या ब्राउज़र से संगत स्मार्ट टीवी, फ़ोन, टैबलेट, कंप्यूटर या गेम कंसोल पर देखें।',
    questions: 'सवाल हैं? 000-800-919-1694 पर कॉल करें',
    investors: 'निवेशक संबंध',
    jobs: 'नौकरियाँ',
    devices: 'देखने के तरीके',
    terms: 'उपयोग की शर्तें',
    help: 'सहायता केंद्र',
    account: 'खाता',
    speed: 'स्पीड टेस्ट',
    notices: 'कानूनी सूचनाएँ',
    media: 'मीडिया केंद्र',
    privacy: 'गोपनीयता',
    preferences: 'कुकी सेटिंग्स',
    corporate: 'कंपनी की जानकारी',
    contact: 'हमसे संपर्क करें',
    originals: 'सिर्फ़ Netflix पर',
    storageInfo: 'यह डेमो कुकीज़ सेट नहीं करता। आप इस ब्राउज़र में अपनी भाषा सेव कर सकते हैं। यह सेटिंग बाहरी साइटों या यहाँ दिखाए गए बाहरी मीडिया पर लागू नहीं होती।',
    remember: 'इस डिवाइस पर मेरी भाषा याद रखें',
    storageError: 'ब्राउज़र में सेव नहीं हो सका। ब्राउज़र की सेटिंग्स जाँचें।',
    cancel: 'रद्द करें',
    save: 'सेव करें'
};

// The HTML provides the English copy and works without JavaScript.
const translations = Array.from(document.querySelectorAll('[data-i18n]'), element => ({
    element,
    english: element.textContent,
    translated: hindi[element.dataset.i18n]
}));

function renderLanguage() {
    const isHindi = language.value === 'hi';
    document.documentElement.lang = language.value;
    language.setAttribute('aria-label', isHindi ? 'भाषा' : 'Language');
    const email = document.querySelector('input[type=email]');
    email.placeholder = isHindi ? 'ईमेल पता' : 'Email Address';
    email.setAttribute('aria-label', email.placeholder);
    for (const { element, english, translated } of translations) {
        element.textContent = isHindi ? translated ?? english : english;
    }
    const start = document.querySelector('[data-i18n="start"]');
    start.setAttribute('aria-label', start.textContent.replace(/\s*>\s*$/, ''));
    document.querySelectorAll('.playback').forEach(labelPlayback);
}

let persist = false;
language.value = 'en';
try {
    const saved = localStorage.getItem(storageKey);
    if (saved === 'hi' || saved === 'en') {
        language.value = saved;
        persist = true;
    }
} catch {
    // Language switching still works when browser storage is blocked.
}
renderLanguage();

function savePreference(enabled) {
    try {
        if (enabled) localStorage.setItem(storageKey, language.value);
        else localStorage.removeItem(storageKey);
        persist = enabled;
        return true;
    } catch {
        return false;
    }
}

function openSettings() {
    remember.checked = persist;
    warning.hidden = true;
    settings.showModal();
}

language.addEventListener('change', () => {
    renderLanguage();
    if (persist && !savePreference(true)) {
        openSettings();
        warning.hidden = false;
    }
});

document.querySelector('#cookies').addEventListener('click', openSettings);
settings.querySelector('[value="cancel"]').addEventListener('click', () => settings.close());
settings.querySelector('form').addEventListener('submit', event => {
    if (!savePreference(remember.checked)) {
        event.preventDefault();
        warning.hidden = false;
    }
});

// Both clips are decorative. Respect the device's motion preference.
function labelPlayback(button) {
    const paused = button.previousElementSibling.paused;
    const heading = button.closest('section').querySelector('h2').textContent;
    const action = language.value === 'hi'
        ? (paused ? 'वीडियो चलाएँ' : 'वीडियो रोकें')
        : (paused ? 'Play video' : 'Pause video');
    button.textContent = paused ? '▶' : '❚❚';
    button.setAttribute('aria-label', action + ' — ' + heading);
}

for (const video of document.querySelectorAll('.secImg video')) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'playback';
    video.after(button);
    button.addEventListener('click', () => {
        if (video.paused) video.play().catch(() => labelPlayback(button));
        else video.pause();
    });
    video.addEventListener('play', () => labelPlayback(button));
    video.addEventListener('pause', () => labelPlayback(button));
    labelPlayback(button);
}

const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
function updatePlayback(event) {
    for (const video of document.querySelectorAll('.secImg video')) {
        video.autoplay = !reducedMotion.matches;
        if (reducedMotion.matches) video.pause();
        else if (event) video.play().catch(() => { /* Autoplay may be blocked. */ });
    }
}
updatePlayback();
reducedMotion.addEventListener('change', updatePlayback);
