/* Language menu shared by all practice apps: translates the app buttons and labels, and explains each answer
   in the learner's language. Ten widely spoken languages. Offline for the interface; explanations use the
   browser's built-in on-device translator when available (recent Chrome/Edge), otherwise Google Translate online. */
(function () {
  "use strict";
  const LANGS = [["bn", "বাংলা"], ["en", "English"], ["zh", "中文"], ["hi", "हिन्दी"], ["es", "Español"], ["ar", "العربية"],
    ["fr", "Français"], ["pt", "Português"], ["ru", "Русский"], ["ur", "اردو"]];
  const NAMES = { en: "English", zh: "Chinese", hi: "Hindi", es: "Spanish", ar: "Arabic", fr: "French", bn: "Bangla", pt: "Portuguese", ru: "Russian", ur: "Urdu" };
  const ORDER = ["zh", "hi", "es", "ar", "fr", "bn", "pt", "ru", "ur"];
  /* English UI string -> [zh, hi, es, ar, fr, bn, pt, ru, ur] */
  const T = {
    "All study tools": ["全部学习工具", "सभी स्टडी टूल्स", "Todas las herramientas", "كل أدوات الدراسة", "Tous les outils", "সব স্টাডি টুল", "Todas as ferramentas", "Все инструменты", "تمام اسٹڈی ٹولز"],
    "Home": ["首页", "होम", "Inicio", "الرئيسية", "Accueil", "হোম", "Início", "Главная", "ہوم"],
    "Next": ["下一题", "अगला", "Siguiente", "التالي", "Suivant", "পরবর্তী", "Próxima", "Далее", "اگلا"],
    "Back": ["上一题", "पीछे", "Atrás", "رجوع", "Retour", "পেছনে", "Voltar", "Назад", "پیچھے"],
    "Previous": ["上一个", "पिछला", "Anterior", "السابق", "Précédent", "আগের", "Anterior", "Предыдущий", "پچھلا"],
    "Review": ["复查", "समीक्षा", "Revisar", "مراجعة", "Revoir", "রিভিউ", "Revisar", "Просмотр", "جائزہ"],
    "Result": ["结果", "परिणाम", "Resultado", "النتيجة", "Résultat", "ফলাফল", "Resultado", "Результат", "نتیجہ"],
    "Your result": ["你的成绩", "आपका परिणाम", "Tu resultado", "نتيجتك", "Votre résultat", "আপনার ফলাফল", "Seu resultado", "Ваш результат", "آپ کا نتیجہ"],
    "Correct": ["正确", "सही", "Correcto", "صحيح", "Correct", "সঠিক", "Correto", "Верно", "درست"],
    "Incorrect": ["错误", "गलत", "Incorrecto", "خطأ", "Incorrect", "ভুল", "Incorreto", "Неверно", "غلط"],
    "Not answered": ["未作答", "उत्तर नहीं दिया", "Sin responder", "لم تتم الإجابة", "Sans réponse", "উত্তর দেওয়া হয়নি", "Sem resposta", "Нет ответа", "جواب نہیں دیا"],
    "Not Answered": ["未作答", "उत्तर नहीं दिया", "Sin responder", "لم تتم الإجابة", "Sans réponse", "উত্তর দেওয়া হয়নি", "Sem resposta", "Нет ответа", "جواب نہیں دیا"],
    "Answered": ["已作答", "उत्तर दिया", "Respondida", "تمت الإجابة", "Répondu", "উত্তর দেওয়া হয়েছে", "Respondida", "Отвечено", "جواب دیا"],
    "Check Answer": ["核对答案", "उत्तर जांचें", "Comprobar", "تحقق من الإجابة", "Vérifier", "উত্তর যাচাই", "Verificar", "Проверить", "جواب جانچیں"],
    "Try Again": ["再试一次", "फिर से कोशिश करें", "Intentar de nuevo", "حاول مرة أخرى", "Réessayer", "আবার চেষ্টা করুন", "Tentar de novo", "Ещё раз", "دوبارہ کوشش کریں"],
    "Solve": ["解题步骤", "हल", "Solución", "الحل", "Résolution", "সমাধান", "Solução", "Решение", "حل"],
    "Explanation and tip": ["解释与技巧", "व्याख्या और सुझाव", "Explicación y consejo", "الشرح والنصيحة", "Explication et conseil", "ব্যাখ্যা ও টিপস", "Explicação e dica", "Объяснение и совет", "وضاحت اور مشورہ"],
    "Key concept": ["核心概念", "मुख्य अवधारणा", "Concepto clave", "المفهوم الأساسي", "Notion clé", "মূল ধারণা", "Conceito-chave", "Ключевая идея", "بنیادی تصور"],
    "Common traps": ["常见陷阱", "आम गलतियाँ", "Trampas comunes", "أخطاء شائعة", "Pièges fréquents", "সাধারণ ফাঁদ", "Armadilhas comuns", "Частые ловушки", "عام غلطیاں"],
    "Why each option is right or wrong": ["每个选项为何对或错", "हर विकल्प सही या गलत क्यों", "Por qué cada opción es correcta o no", "لماذا كل خيار صحيح أو خاطئ", "Pourquoi chaque option est juste ou fausse", "প্রতিটি অপশন কেন সঠিক বা ভুল", "Por que cada opção está certa ou errada", "Почему каждый вариант верен или нет", "ہر آپشن کیوں درست یا غلط ہے"],
    "Meaning of every option": ["每个选项的含义", "हर विकल्प का अर्थ", "Significado de cada opción", "معنى كل خيار", "Sens de chaque option", "প্রতিটি অপশনের অর্থ", "Significado de cada opção", "Значение каждого варианта", "ہر آپشن کا مطلب"],
    "Math words in this question": ["本题中的数学词汇", "इस प्रश्न के गणित शब्द", "Palabras matemáticas de esta pregunta", "كلمات رياضية في هذا السؤال", "Mots mathématiques de cette question", "এই প্রশ্নের গণিত শব্দ", "Palavras de matemática desta questão", "Математические слова в вопросе", "اس سوال کے ریاضی الفاظ"],
    "Calculator": ["计算器", "कैलकुलेटर", "Calculadora", "الآلة الحاسبة", "Calculatrice", "ক্যালকুলেটর", "Calculadora", "Калькулятор", "کیلکولیٹر"],
    "Reference": ["公式表", "सूत्र", "Fórmulas", "المرجع", "Formulaire", "সূত্র", "Fórmulas", "Справка", "حوالہ"],
    "Directions": ["说明", "निर्देश", "Instrucciones", "التعليمات", "Consignes", "নির্দেশনা", "Instruções", "Инструкции", "ہدایات"],
    "Quit": ["退出", "छोड़ें", "Salir", "خروج", "Quitter", "বের হন", "Sair", "Выйти", "باہر نکلیں"],
    "Quit Test": ["退出测试", "टेस्ट छोड़ें", "Salir del examen", "إنهاء الاختبار", "Quitter le test", "টেস্ট ছাড়ুন", "Sair do teste", "Выйти из теста", "ٹیسٹ چھوڑیں"],
    "Save backup": ["保存备份", "बैकअप सहेजें", "Guardar copia", "حفظ نسخة احتياطية", "Sauvegarder", "ব্যাকআপ সেভ", "Salvar backup", "Сохранить копию", "بیک اپ محفوظ کریں"],
    "Load backup": ["载入备份", "बैकअप लोड करें", "Cargar copia", "تحميل النسخة الاحتياطية", "Charger la sauvegarde", "ব্যাকআপ লোড", "Carregar backup", "Загрузить копию", "بیک اپ لوڈ کریں"],
    "Check for updates": ["检查更新", "अपडेट जांचें", "Buscar actualizaciones", "التحقق من التحديثات", "Vérifier les mises à jour", "আপডেট দেখুন", "Verificar atualizações", "Проверить обновления", "اپ ڈیٹ چیک کریں"],
    "Reset all progress": ["重置全部进度", "सारी प्रगति रीसेट करें", "Borrar todo el progreso", "إعادة ضبط كل التقدم", "Tout réinitialiser", "সব অগ্রগতি মুছুন", "Apagar todo o progresso", "Сбросить весь прогресс", "تمام پیش رفت ری سیٹ کریں"],
    "Resume": ["继续", "जारी रखें", "Reanudar", "استئناف", "Reprendre", "আবার শুরু", "Retomar", "Продолжить", "جاری رکھیں"],
    "Discard": ["放弃", "रद्द करें", "Descartar", "تجاهل", "Abandonner", "বাতিল", "Descartar", "Отменить", "ختم کریں"],
    "Continue": ["继续", "जारी रखें", "Continuar", "متابعة", "Continuer", "চালিয়ে যান", "Continuar", "Продолжить", "جاری رکھیں"],
    "Cancel": ["取消", "रद्द करें", "Cancelar", "إلغاء", "Annuler", "বাতিল", "Cancelar", "Отмена", "منسوخ کریں"],
    "Close": ["关闭", "बंद करें", "Cerrar", "إغلاق", "Fermer", "বন্ধ", "Fechar", "Закрыть", "بند کریں"],
    "Copy": ["复制", "कॉपी", "Copiar", "نسخ", "Copier", "কপি", "Copiar", "Копировать", "کاپی"],
    "Practice": ["练习", "अभ्यास", "Práctica", "تدريب", "Entraînement", "অনুশীলন", "Prática", "Практика", "مشق"],
    "Practice all": ["全部练习", "सब अभ्यास करें", "Practicar todo", "تدرّب على الكل", "Tout pratiquer", "সব অনুশীলন", "Praticar tudo", "Практиковать всё", "سب کی مشق"],
    "Practice All": ["全部练习", "सब अभ्यास करें", "Practicar todo", "تدرّب على الكل", "Tout pratiquer", "সব অনুশীলন", "Praticar tudo", "Практиковать всё", "سب کی مشق"],
    "Practice by topic": ["按主题练习", "विषय के अनुसार अभ्यास", "Práctica por tema", "تدريب حسب الموضوع", "Entraînement par thème", "বিষয়ভিত্তিক অনুশীলন", "Prática por tema", "Практика по темам", "موضوع کے لحاظ سے مشق"],
    "Section test": ["分项测试", "सेक्शन टेस्ट", "Examen por sección", "اختبار القسم", "Test de section", "সেকশন টেস্ট", "Teste da seção", "Тест по разделу", "سیکشن ٹیسٹ"],
    "History": ["记录", "इतिहास", "Historial", "السجل", "Historique", "ইতিহাস", "Histórico", "История", "تاریخچہ"],
    "Test history": ["测试记录", "टेस्ट इतिहास", "Historial de exámenes", "سجل الاختبارات", "Historique des tests", "টেস্টের ইতিহাস", "Histórico de testes", "История тестов", "ٹیسٹ کی تاریخ"],
    "Level": ["难度", "स्तर", "Nivel", "المستوى", "Niveau", "লেভেল", "Nível", "Уровень", "سطح"],
    "Status": ["状态", "स्थिति", "Estado", "الحالة", "Statut", "অবস্থা", "Status", "Статус", "حالت"],
    "Skill": ["技能", "कौशल", "Habilidad", "المهارة", "Compétence", "দক্ষতা", "Habilidade", "Навык", "مہارت"],
    "Domain": ["领域", "क्षेत्र", "Área", "المجال", "Domaine", "ডোমেইন", "Área", "Раздел", "شعبہ"],
    "Topic": ["主题", "विषय", "Tema", "الموضوع", "Thème", "বিষয়", "Tema", "Тема", "موضوع"],
    "Type": ["题型", "प्रकार", "Tipo", "النوع", "Type", "ধরন", "Tipo", "Тип", "قسم"],
    "Date": ["日期", "तारीख", "Fecha", "التاريخ", "Date", "তারিখ", "Data", "Дата", "تاریخ"],
    "Score": ["分数", "स्कोर", "Puntuación", "الدرجة", "Score", "স্কোর", "Pontuação", "Балл", "اسکور"],
    "Section": ["部分", "सेक्शन", "Sección", "القسم", "Section", "সেকশন", "Seção", "Раздел", "سیکشن"],
    "Option": ["选项", "विकल्प", "Opción", "الخيار", "Option", "অপশন", "Opção", "Вариант", "آپشن"],
    "Choice": ["选择", "विकल्प", "Opción", "الاختيار", "Choix", "উত্তর", "Escolha", "Ответ", "انتخاب"],
    "Why": ["原因", "क्यों", "Por qué", "السبب", "Pourquoi", "কেন", "Por quê", "Почему", "کیوں"],
    "Word": ["单词", "शब्द", "Palabra", "الكلمة", "Mot", "শব্দ", "Palavra", "Слово", "لفظ"],
    "Pronunciation": ["发音", "उच्चारण", "Pronunciación", "النطق", "Prononciation", "উচ্চারণ", "Pronúncia", "Произношение", "تلفظ"],
    "Meaning (easy English)": ["含义（简单英语）", "अर्थ (आसान अंग्रेज़ी)", "Significado (inglés sencillo)", "المعنى (إنجليزية سهلة)", "Sens (anglais simple)", "অর্থ (সহজ ইংরেজি)", "Significado (inglês simples)", "Значение (простой английский)", "مطلب (آسان انگریزی)"],
    "Marked": ["已标记", "चिह्नित", "Marcada", "معلَّم", "Marquée", "চিহ্নিত", "Marcada", "Отмечено", "نشان زدہ"],
    "Your answer": ["你的答案", "आपका उत्तर", "Tu respuesta", "إجابتك", "Votre réponse", "আপনার উত্তর", "Sua resposta", "Ваш ответ", "آپ کا جواب"],
    "Submit": ["提交", "जमा करें", "Enviar", "إرسال", "Valider", "জমা দিন", "Enviar", "Отправить", "جمع کریں"],
    "Submit module": ["提交本模块", "मॉड्यूल जमा करें", "Enviar módulo", "إرسال الوحدة", "Valider le module", "মডিউল জমা দিন", "Enviar módulo", "Сдать модуль", "ماڈیول جمع کریں"],
    "Begin module": ["开始本模块", "मॉड्यूल शुरू करें", "Comenzar módulo", "ابدأ الوحدة", "Commencer le module", "মডিউল শুরু", "Iniciar módulo", "Начать модуль", "ماڈیول شروع کریں"],
    "Before you begin": ["开始之前", "शुरू करने से पहले", "Antes de empezar", "قبل أن تبدأ", "Avant de commencer", "শুরুর আগে", "Antes de começar", "Перед началом", "شروع کرنے سے پہلے"],
    "Check your work": ["检查你的答案", "अपना काम जांचें", "Revisa tu trabajo", "راجع عملك", "Vérifiez votre travail", "উত্তরগুলো দেখে নিন", "Revise seu trabalho", "Проверьте ответы", "اپنا کام جانچیں"],
    "By domain": ["按领域", "क्षेत्र के अनुसार", "Por área", "حسب المجال", "Par domaine", "ডোমেইন অনুযায়ী", "Por área", "По разделам", "شعبے کے لحاظ سے"],
    "Start random full test": ["开始随机完整测试", "रैंडम पूरा टेस्ट शुरू करें", "Empezar examen completo aleatorio", "ابدأ اختبارًا كاملًا عشوائيًا", "Lancer un test complet aléatoire", "র‍্যান্ডম পূর্ণ টেস্ট শুরু", "Iniciar teste completo aleatório", "Начать случайный полный тест", "رینڈم مکمل ٹیسٹ شروع کریں"],
    "Resume testing": ["继续考试", "टेस्ट जारी रखें", "Reanudar examen", "استئناف الاختبار", "Reprendre le test", "টেস্ট আবার শুরু", "Retomar o teste", "Продолжить тест", "ٹیسٹ جاری رکھیں"],
    "☕ Buy me a coffee": ["☕ 请我喝杯咖啡", "☕ मुझे एक कॉफ़ी पिलाएँ", "☕ Invítame a un café", "☕ ادعمني بفنجان قهوة", "☕ Offrez-moi un café", "☕ আমাকে এক কাপ কফি দিন", "☕ Me pague um café", "☕ Угостите меня кофе", "☕ مجھے ایک کافی پلائیں"],
    "Thank you for your support!": ["感谢你的支持！", "आपके सहयोग के लिए धन्यवाद!", "¡Gracias por tu apoyo!", "شكرًا لدعمك!", "Merci pour votre soutien !", "আপনার সহায়তার জন্য ধন্যবাদ!", "Obrigado pelo seu apoio!", "Спасибо за поддержку!", "آپ کے تعاون کا شکریہ!"],
    "All domains": ["全部领域", "सभी क्षेत्र", "Todas las áreas", "كل المجالات", "Tous les domaines", "সব ডোমেইন", "Todas as áreas", "Все разделы", "تمام شعبے"],
    "All skills": ["全部技能", "सभी कौशल", "Todas las habilidades", "كل المهارات", "Toutes les compétences", "সব দক্ষতা", "Todas as habilidades", "Все навыки", "تمام مہارتیں"],
    "All types": ["全部题型", "सभी प्रकार", "Todos los tipos", "كل الأنواع", "Tous les types", "সব ধরন", "Todos os tipos", "Все типы", "تمام اقسام"],
    "All": ["全部", "सभी", "Todo", "الكل", "Tout", "সব", "Tudo", "Все", "سب"],
    "Start Timed Test": ["开始计时测试", "टाइम्ड टेस्ट शुरू करें", "Empezar examen cronometrado", "ابدأ اختبارًا موقوتًا", "Commencer le test chronométré", "টাইমড টেস্ট শুরু", "Iniciar teste cronometrado", "Начать тест на время", "ٹائمڈ ٹیسٹ شروع کریں"],
    "Timed test": ["计时测试", "टाइम्ड टेस्ट", "Examen cronometrado", "اختبار موقوت", "Test chronométré", "টাইমড টেস্ট", "Teste cronometrado", "Тест на время", "ٹائمڈ ٹیسٹ"],
    "Open": ["打开", "खोलें", "Abrir", "فتح", "Ouvrir", "খুলুন", "Abrir", "Открыть", "کھولیں"],
    "not started": ["未开始", "शुरू नहीं", "sin empezar", "لم يبدأ", "pas commencé", "শুরু হয়নি", "não iniciado", "не начато", "شروع نہیں ہوا"],
    "Easy": ["简单", "आसान", "Fácil", "سهل", "Facile", "সহজ", "Fácil", "Легко", "آسان"],
    "Medium": ["中等", "मध्यम", "Media", "متوسط", "Moyen", "মাঝারি", "Médio", "Средне", "درمیانہ"],
    "Hard": ["困难", "कठिन", "Difícil", "صعب", "Difficile", "কঠিন", "Difícil", "Сложно", "مشکل"],
    "All levels": ["全部难度", "सभी स्तर", "Todos los niveles", "كل المستويات", "Tous niveaux", "সব লেভেল", "Todos os níveis", "Все уровни", "تمام سطحیں"],
    "Not checked yet": ["尚未核对", "अभी जांचा नहीं", "Sin comprobar", "لم يتم التحقق بعد", "Pas encore vérifié", "এখনো যাচাই হয়নি", "Ainda não verificado", "Ещё не проверено", "ابھی جانچا نہیں"],
    "Wrong answers": ["错题", "गलत उत्तर", "Respuestas incorrectas", "الإجابات الخاطئة", "Réponses fausses", "ভুল উত্তর", "Respostas erradas", "Неверные ответы", "غلط جوابات"],
    "Correct answers": ["对题", "सही उत्तर", "Respuestas correctas", "الإجابات الصحيحة", "Bonnes réponses", "সঠিক উত্তর", "Respostas certas", "Верные ответы", "درست جوابات"],
  };
  /* explanation box: [title, button] */
  const BOX = { zh: ["中文解释", "翻译解释"], hi: ["हिन्दी में व्याख्या", "व्याख्या का अनुवाद करें"], es: ["Explicación en español", "Traducir la explicación"],
    ar: ["الشرح بالعربية", "ترجمة الشرح"], fr: ["Explication en français", "Traduire l'explication"], pt: ["Explicação em português", "Traduzir a explicação"],
    ru: ["Объяснение на русском", "Перевести объяснение"], ur: ["اردو میں وضاحت", "وضاحت کا ترجمہ کریں"] };
  const KEY = "practice_app_lang";
  const browser = (navigator.language || "").slice(0, 2).toLowerCase();
  let chosen = localStorage.getItem(KEY) || "bn", lang = chosen;
  /* exam mode (timed test screens) always shows the official language, English */
  const inExam = () => document.body.classList.contains("exam") || !!document.getElementById("tm") || !!document.getElementById("ex-time");
  const tr = s => { const row = T[s]; const i = ORDER.indexOf(lang); return row && i >= 0 ? row[i] : null; };

  /* translate interface text in place (exact matches only, so content is never changed) */
  const ORIG = new WeakMap();
  function walk(root) {
    const it = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let n; const nodes = [];
    while ((n = it.nextNode())) nodes.push(n);
    nodes.forEach(node => {
      const p = node.parentElement; if (!p || p.closest(".lang-box, .passage, .qtext, .opts, .bn, .fb > div:not(.verdict)")) return;
      const raw = ORIG.has(node) ? ORIG.get(node) : node.nodeValue, key = raw.trim();
      if (!key || !T[key]) return;
      ORIG.set(node, raw);
      const t = tr(key); node.nodeValue = t ? raw.replace(key, t) : raw;
    });
  }
  /* Bangla blocks show only when Bangla is chosen; other languages get a translated explanation box */
  function explainText(fb) {
    const c = fb.cloneNode(true);
    c.querySelectorAll(".bn, table.om, .lang-box, .verdict, .topicline, p.small, h4").forEach(e => e.remove());
    return c.innerText.replace(/\n{2,}/g, "\n").trim().slice(0, 4500);
  }
  function decorate(root) {
    document.body.classList.toggle("lang-nobn", lang !== "bn");
    root.querySelectorAll(".fb h4").forEach(h => { if (/বাংলা/.test(h.textContent)) h.classList.add("bnh"); });
    root.querySelectorAll("table.om").forEach(t => { const hs = [...t.querySelectorAll("tr:first-child th")]; const k = hs.findIndex(h => /বাংলা/.test(h.textContent));
      if (k >= 0 && !t.dataset.bncol) { t.dataset.bncol = 1; t.querySelectorAll("tr").forEach(r => { const c = r.children[k]; if (c) c.classList.add("bncol"); }); }
      wordTable(t); });
    root.querySelectorAll(".fb").forEach(fb => {
      if (lang === "en" || lang === "bn") { const b = fb.querySelector(".lang-box"); if (b) b.remove(); return; }
      if (fb.querySelector(".lang-box")) return;
      const box = document.createElement("div"); box.className = "lang-box";
      if (lang === "ar" || lang === "ur") box.dir = "rtl";
      box.innerHTML = `<h4>🌐 ${BOX[lang][0]}</h4><div class="lang-out"></div><button class="btn alt lang-go">🌐 ${BOX[lang][1]}</button>`;
      fb.appendChild(box);
      box.querySelector(".lang-go").onclick = () => translate(explainText(fb), box);
    });
  }
  /* word tables: meaning and pronunciation in the chosen language (hand-written data in w_<lang>.js) */
  const WD = {};
  function words(code) {
    if (WD[code]) return WD[code];
    const raw = (window.WI18N || {})[code]; const m = {};
    if (raw) raw.split("\n").forEach(l => { const [w, a, b] = l.split("\t"); if (w) m[w] = [a || "", b || ""]; });
    return (WD[code] = m);
  }
  const OWN_PRON = { hi: 1, ar: 1, ru: 1, ur: 1 };
  function wordTable(t) {
    const rows = [...t.querySelectorAll("tr")]; if (!rows.length) return;
    const hs = [...rows[0].children], k = hs.findIndex(h => h.classList.contains("bncol"));
    if (k < 0) return;
    const L = lang === "en" || lang === "bn" ? null : words(lang), ipa = words("ipa");
    const head = hs[k]; if (!head.dataset.orig) head.dataset.orig = head.innerHTML;
    head.innerHTML = lang === "bn" || lang === "en" ? head.dataset.orig : "🌐 " + LANGS.find(l => l[0] === lang)[1];
    head.classList.toggle("bncol", lang === "en"); head.classList.toggle("bnshow", lang !== "en");
    rows.slice(1).forEach(r => {
      const b = r.querySelector("td b"), w = b ? b.textContent.trim() : ""; const cell = r.children[k], pr = r.querySelector("td.pron span.bn");
      if (cell && !cell.dataset.orig) cell.dataset.orig = cell.innerHTML;
      if (pr && !pr.dataset.orig) pr.dataset.orig = pr.innerHTML;
      if (lang === "bn") { if (cell) { cell.innerHTML = cell.dataset.orig; cell.classList.remove("bnshow"); cell.dir = ""; } if (pr) { pr.innerHTML = pr.dataset.orig; pr.classList.remove("bnshow"); } return; }
      const d = L && L[w], p = L && OWN_PRON[lang] && d && d[1] ? d[1] : (ipa[w] ? "/" + ipa[w][0] + "/" : "");
      if (pr) { pr.textContent = p; pr.classList.toggle("bnshow", !!p); pr.dir = OWN_PRON[lang] && (lang === "ar" || lang === "ur") ? "rtl" : ""; }
      if (cell) { cell.textContent = d ? d[0] : ""; cell.classList.toggle("bnshow", !!d); cell.dir = lang === "ar" || lang === "ur" ? "rtl" : ""; cell.classList.toggle("bncol", lang === "en"); }
    });
  }
  async function translate(text, box) {
    const out = box.querySelector(".lang-out"), btn = box.querySelector(".lang-go");
    try {
      if ("Translator" in self) {
        const tl = await self.Translator.create({ sourceLanguage: "en", targetLanguage: lang });
        out.textContent = "…"; out.textContent = await tl.translate(text); btn.remove(); return;
      }
    } catch (e) { /* fall back to online translation */ }
    const url = `https://translate.google.com/?sl=en&tl=${lang === "zh" ? "zh-CN" : lang}&op=translate&text=${encodeURIComponent(text)}`;
    if (navigator.onLine === false) { out.textContent = "Translation needs Chrome or Edge with the built-in translator, or an internet connection."; return; }
    window.open(url, "_blank", "noopener");
  }

  /* menu */
  function menu() {
    const w = document.createElement("div"); w.className = "lang-pick";
    w.innerHTML = `<label title="Language">🌐 <select aria-label="Language">${LANGS.map(([c, n]) => `<option value="${c}" ${c === chosen ? "selected" : ""}>${n}</option>`).join("")}</select></label>`;
    w.querySelector("select").onchange = e => { chosen = lang = e.target.value; localStorage.setItem(KEY, lang); document.documentElement.lang = lang;
      document.querySelectorAll(".lang-box").forEach(b => b.remove()); run(); };
    return w;
  }
  function placeMenu() {
    if (document.querySelector(".lang-pick")) return;
    const host = document.querySelector(".topbar .tbtns") || document.querySelector(".topbar");
    if (host && !document.querySelector(".home-tools")) { const a = document.createElement("a"); a.className = "home-tools"; a.href = "https://debapriyoguha.github.io/study/"; a.title = "Free higher study tools: GRE, IELTS, SAT and more"; a.textContent = "All study tools"; host.appendChild(a); }
    if (host) host.appendChild(menu()); else { const m = menu(); m.classList.add("float"); document.body.appendChild(m); }
  }
  let busy = false;
  function run() { if (busy) return; busy = true; try { const ex = inExam(); lang = ex ? "en" : chosen; document.body.classList.toggle("lang-exam", ex); document.documentElement.lang = lang; placeMenu(); walk(document.body); decorate(document); } finally { busy = false; } }
  const css = document.createElement("style");
  css.textContent = `.lang-pick{display:inline-flex;align-items:center;margin-left:8px;font-size:14px}.lang-pick select{font:inherit;padding:3px 6px;border-radius:8px;border:1px solid #c3c8d4;background:#fff;color:#1b1b1b}
   .home-tools{display:inline-flex;align-items:center;margin-left:8px;padding:4px 10px;border-radius:8px;background:#F6C945;color:#0E3B2C !important;font-weight:600;font-size:14px;text-decoration:none;white-space:nowrap}.home-tools:before{content:"🏠";margin-right:5px}body.exam .home-tools,body.lang-exam .home-tools,body.lang-exam .lang-pick{display:none !important}
   .lang-pick.float{position:fixed;top:10px;right:12px;z-index:50}.lang-box{margin-top:16px;padding:12px 14px;border:1.5px dashed #1F7A4D;border-radius:10px;background:#f6faf3}
   .lang-out{white-space:pre-wrap;margin:6px 0}td.pron span.bnshow{white-space:nowrap} body.lang-nobn .fb div.bn, body.lang-nobn .fb h4.bnh, body.lang-nobn .bncol:not(.bnshow), body.lang-nobn td.pron span.bn:not(.bnshow){display:none}`;
  document.head.appendChild(css);
  document.documentElement.lang = lang === "en" ? "en" : lang;
  new MutationObserver(() => run()).observe(document.body, { childList: true, subtree: true });
  window.addEventListener("load", run); setTimeout(run, 0);
  window.APP_LANG = () => lang;
})();
