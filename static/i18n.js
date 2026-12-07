(function () {
  // Ordre des traductions : [en, ar, ha, tmh, dje, ff]
  // Une case vide = la phrase reste en francais.
  var LANGS = [
    { code: 'fr', label: 'Français', dir: 'ltr' },
    { code: 'en', label: 'English', dir: 'ltr' },
    { code: 'ar', label: 'العربية', dir: 'rtl' },
    { code: 'ha', label: 'Hausa', dir: 'ltr' },
    { code: 'tmh', label: 'Tamasheq', dir: 'ltr' },
    { code: 'dje', label: 'Zarma', dir: 'ltr' },
    { code: 'ff', label: 'Fulfulde', dir: 'ltr' }
  ];
  var COL = { en: 0, ar: 1, ha: 2, tmh: 3, dje: 4, ff: 5 };

  var D = {
    "Accueil": ["Home", "الرئيسية", "Gida", "", "", ""],
    "Annonces": ["Listings", "الإعلانات", "Tallace-tallace", "", "", ""],
    "Nos services": ["Our services", "خدماتنا", "Ayyukanmu", "", "", ""],
    "Services": ["Services", "الخدمات", "Ayyuka", "", "", ""],
    "Proposer un bien": ["List a property", "اعرض عقارك", "Ba da kadara", "", "", ""],
    "Contact": ["Contact", "اتصل بنا", "Tuntuɓa", "", "", ""],
    "Admin": ["Admin", "الإدارة", "Admin", "", "", ""],
    "Administration": ["Administration", "الإدارة", "Gudanarwa", "", "", ""],
    "🔒 Administration": ["🔒 Administration", "🔒 الإدارة", "🔒 Gudanarwa", "", "", ""],
    "Toutes les annonces": ["All listings", "كل الإعلانات", "Duk tallace-tallace", "", "", ""],
    "Navigation": ["Navigation", "التنقل", "Hanyoyi", "", "", ""],
    "Voir toutes les annonces →": ["See all listings →", "عرض كل الإعلانات →", "Duba duk tallace-tallace →", "", "", ""],
    "Voir toutes les annonces": ["See all listings", "عرض كل الإعلانات", "Duba duk tallace-tallace", "", "", ""],
    "Chargement...": ["Loading...", "جارٍ التحميل...", "Ana lodawa...", "", "", ""],
    "🔍 Rechercher": ["🔍 Search", "🔍 بحث", "🔍 Nema", "", "", ""],
    "🔍 Filtrer": ["🔍 Filter", "🔍 تصفية", "🔍 Tace", "", "", ""],
    "✖ Reset": ["✖ Reset", "✖ إعادة", "✖ Sake", "", "", ""],
    "Tous": ["All", "الكل", "Duka", "", "", ""],
    "Photos et vidéos (facultatif)": ["Photos and videos (optional)", "صور وفيديوهات (اختياري)", "Hotuna da bidiyo (ba dole ba)", "", "", ""],
    "🔍 Filtres ▾": ["🔍 Filters ▾", "🔍 تصفية ▾", "🔍 Tace ▾", "", "", ""],
    "❤ Mes favoris": ["❤ My favourites", "❤ مفضلتي", "❤ Abubuwan da na so", "", "", ""],
    "Terrain": ["Land", "أرض", "Fili", "", "", ""],
    "Maison": ["House", "منزل", "Gida", "", "", ""],
    "Villa": ["Villa", "فيلا", "Villa", "", "", ""],
    "Appartement": ["Apartment", "شقة", "Ɗaki", "", "", ""],
    "Studio": ["Studio", "استوديو", "Ɗaki ɗaya", "", "", ""],
    "Chambre": ["Room", "غرفة", "Daki", "", "", ""],
    "Boutique": ["Shop", "متجر", "Shago", "", "", ""],
    "Toutes les villes": ["All cities", "كل المدن", "Dukkan birane", "", "", ""],
    "Type de bien": ["Property type", "نوع العقار", "Nau'in kadara", "", "", ""],
    "Vente ou location": ["Sale or rent", "بيع أو إيجار", "Sayarwa ko haya", "", "", ""],
    "Vendre": ["Sell", "بيع", "Sayarwa", "", "", ""],
    "Louer": ["Rent", "إيجار", "Haya", "", "", ""],
    "À vendre": ["For sale", "للبيع", "Don sayarwa", "", "", ""],
    "À louer": ["For rent", "للإيجار", "Don haya", "", "", ""],
    "Je souhaite *": ["I want to *", "أريد *", "Ina so *", "", "", ""],
    "Biens": ["Properties", "عقارات", "Kadarori", "", "", ""],
    "Réponse": ["Response", "الرد", "Amsa", "", "", ""],
    "Satisfaits": ["Satisfied", "راضون", "Masu gamsuwa", "", "", ""],
    "Vérifié": ["Verified", "موثّق", "An tabbatar", "", "", ""],
    "Achetez, vendez ou louez": ["Buy, sell or rent", "اشترِ، بِع أو أجّر", "Saya, sayar ko haya", "", "", ""],
    "votre": ["your", "", "naku", "", "", ""],
    "bien immobilier": ["property", "", "kadarar gida", "", "", ""],
    "au Niger": ["in Niger", "", "a Nijar", "", "", ""],
    "Terrains, maisons, villas, appartements — des biens vérifiés à vendre ou à louer.": ["Land, houses, villas, apartments — verified properties for sale or rent.", "", "Filaye, gidaje, villa, ɗakuna — kadarori da aka tabbatar don sayarwa ko haya.", "", "", ""],
    "Service rapide, sécurisé et 100% personnalisé.": ["Fast, secure and 100% personalised service.", "", "Sabis mai sauri, mai tsaro kuma na musamman 100%.", "", "", ""],
    "Disponibles maintenant": ["Available now", "متوفرة الآن", "Akwai yanzu", "", "", ""],
    "Nos derniers biens": ["Our latest properties", "أحدث عقاراتنا", "Sabbin kadarorinmu", "", "", ""],
    "Terrains, maisons et locations vérifiés": ["Verified land, houses and rentals", "أراضٍ ومنازل وإيجارات موثّقة", "Filaye, gidaje da haya da aka tabbatar", "", "", ""],
    "Processus simple": ["Simple process", "خطوات بسيطة", "Tsari mai sauƙi", "", "", ""],
    "Comment ça marche ?": ["How does it work?", "كيف يعمل؟", "Yaya ake yi?", "", "", ""],
    "5 étapes, on s'occupe de tout": ["5 steps, we take care of everything", "5 خطوات ونحن نتولى كل شيء", "Matakai 5, mu ke kula da komai", "", "", ""],
    "1. Formulaire": ["1. Form", "١. النموذج", "1. Fom", "", "", ""],
    "2. Analyse": ["2. Analysis", "٢. التحليل", "2. Bincike", "", "", ""],
    "3. Visite": ["3. Visit", "٣. الزيارة", "3. Ziyara", "", "", ""],
    "4. Mise en relation": ["4. Introduction", "٤. التواصل", "4. Haɗuwa", "", "", ""],
    "5. Signature": ["5. Signing", "٥. التوقيع", "5. Sa hannu", "", "", ""],
    "Ce qu'ils disent": ["What they say", "ماذا يقولون", "Abin da suke faɗa", "", "", ""],
    "Nos clients témoignent": ["Our clients speak", "شهادات عملائنا", "Shaidun abokan cinikinmu", "", "", ""],
    "Propriétaires & Bailleurs": ["Owners & landlords", "الملاك والمؤجرون", "Masu gidaje", "", "", ""],
    "Vous avez un bien à vendre ou à louer ?": ["Do you have a property to sell or rent?", "هل لديك عقار للبيع أو الإيجار؟", "Kana da kadara don sayarwa ko haya?", "", "", ""],
    "Soumettre mon bien": ["Submit my property", "أرسل عقاري", "Aika kadarata", "", "", ""],
    "Nom *": ["Name *", "الاسم *", "Suna *", "", "", ""],
    "Téléphone *": ["Phone *", "الهاتف *", "Waya *", "", "", ""],
    "Quartier": ["Area", "الحي", "Unguwa", "", "", ""],
    "Prix (FCFA)": ["Price (FCFA)", "السعر (فرنك)", "Farashi (FCFA)", "", "", ""],
    "Description": ["Description", "الوصف", "Bayani", "", "", ""],
    "Envoyer ma proposition →": ["Send my proposal →", "أرسل اقتراحي →", "Aika shawarata →", "", "", ""],
    "Besoin d'aide pour trouver votre logement ?": ["Need help finding your home?", "تحتاج مساعدة في العثور على سكنك؟", "Kana buƙatar taimako wajen nemo gida?", "", "", ""],
    "Notre équipe vous accompagne personnellement. Contactez-nous !": ["Our team is here to help you. Contact us!", "فريقنا في خدمتك. تواصل معنا!", "Ƙungiyarmu tana tare da ku. Tuntuɓe mu!", "", "", ""],
    "Notre bureau — Google Maps": ["Our office — Google Maps", "مكتبنا — خرائط غوغل", "Ofishinmu — Google Maps", "", "", ""],
    "Votre bien immobilier, simplement. Service humain, rapide et sécurisé partout au Niger.": ["Your property, simply. Fast, human and secure service across Niger.", "عقارك، ببساطة. خدمة إنسانية وسريعة وآمنة في كل أنحاء النيجر.", "Kadararka, cikin sauƙi. Sabis mai sauri da tsaro a ko'ina cikin Nijar.", "", "", ""],
    "Conçu par": ["Designed by", "صمّم بواسطة", "An tsara ta", "", "", ""],
    "— Développement Web & Mobile": ["— Web & Mobile Development", "— تطوير الويب والتطبيقات", "— Ci gaban yanar gizo & wayar hannu", "", "", ""],
    "© 2025 Loge Facile Niger — Tous droits réservés": ["© 2025 Loge Facile Niger — All rights reserved", "© 2025 Loge Facile Niger — جميع الحقوق محفوظة", "© 2025 Loge Facile Niger — Duk hakkoki an kiyaye", "", "", ""],
    "Terrains, maisons & logements au Niger": ["Land, houses & rentals in Niger", "أراضٍ ومنازل وإيجارات في النيجر", "Filaye, gidaje & haya a Nijar", "", "", ""],
    "À vendre ou à louer — des biens vérifiés par notre équipe": ["For sale or rent — properties verified by our team", "للبيع أو الإيجار — عقارات موثّقة من فريقنا", "Don sayarwa ko haya — kadarori da ƙungiyarmu ta tabbatar", "", "", ""],
    "Plus recent": ["Most recent", "الأحدث", "Mafi sabo", "", "", ""],
    "Prix croissant": ["Price: low to high", "السعر: من الأدنى", "Farashi: daga ƙasa", "", "", ""],
    "Prix decroissant": ["Price: high to low", "السعر: من الأعلى", "Farashi: daga sama", "", "", ""],
    "Charger plus d'annonces": ["Load more listings", "تحميل المزيد", "Ƙara wasu tallace-tallace", "", "", ""],
    "Prix min (FCFA)": ["Min price (FCFA)", "أدنى سعر (فرنك)", "Mafi ƙarancin farashi (FCFA)", "", "", ""],
    "Prix max (FCFA)": ["Max price (FCFA)", "أعلى سعر (فرنك)", "Mafi girman farashi (FCFA)", "", "", ""],
    "Rechercher (titre, quartier...)": ["Search (title, area...)", "ابحث (العنوان، الحي...)", "Nema (take, unguwa...)", "", "", ""],
    "bien(s) trouvé(s)": ["propert(y/ies) found", "عقار موجود", "kadara da aka samu", "", "", ""],
    "Retour aux annonces": ["Back to listings", "العودة إلى الإعلانات", "Koma zuwa tallace-tallace", "", "", ""],
    "Aucune description disponible.": ["No description available.", "لا يوجد وصف.", "Babu bayani.", "", "", ""],
    "Pièces": ["Rooms", "غرف", "Ɗakuna", "", "", ""],
    "Surface": ["Area", "المساحة", "Fadi", "", "", ""],
    "Meublé": ["Furnished", "مفروش", "An yi masa kayan daki", "", "", ""],
    "Meuble": ["Furnished", "مفروش", "An yi masa kayan daki", "", "", ""],
    "Oui": ["Yes", "نعم", "Eh", "", "", ""],
    "Non": ["No", "لا", "A'a", "", "", ""],
    "Vérifié par Loge Facile": ["Verified by Loge Facile", "موثّق من Loge Facile", "An tabbatar da Loge Facile", "", "", ""],
    "Contacter sur WhatsApp": ["Contact on WhatsApp", "تواصل عبر واتساب", "Tuntuɓi ta WhatsApp", "", "", ""],
    "Appeler le propriétaire": ["Call the owner", "اتصل بالمالك", "Kira mai gidan", "", "", ""],
    "Logement introuvable": ["Property not found", "العقار غير موجود", "Ba a sami gidan ba", "", "", ""],
    "Il n'est plus disponible ou le lien est incorrect.": ["It is no longer available or the link is incorrect.", "لم يعد متاحًا أو أن الرابط غير صحيح.", "Ba ya samuwa ko kuma hanyar ba daidai ba ce.", "", "", ""],
    "Prix sur demande": ["Price on request", "السعر عند الطلب", "Farashi idan an nema", "", "", ""],
    "/ mois": ["/ month", "/ شهر", "/ wata", "", "", ""],
    "Disponible": ["Available", "متاح", "Akwai", "", "", ""],
    "Voir les détails →": ["View details →", "عرض التفاصيل →", "Duba cikakken bayani →", "", "", ""],
    "Voir →": ["View →", "عرض →", "Duba →", "", "", ""],
    "Aucun logement disponible pour le moment.": ["No property available at the moment.", "لا توجد عقارات متاحة حاليا.", "Babu kadarar da ake samu yanzu.", "", "", ""],
    "Impossible de charger les logements.": ["Unable to load properties.", "تعذر تحميل العقارات.", "Ba a iya loda kadarori ba.", "", "", ""]
  };

  var lang = localStorage.getItem('lf_lang') || 'fr';
  if (lang !== 'fr' && !COL.hasOwnProperty(lang)) lang = 'fr';

  function tr(t) {
    if (lang === 'fr') return null;
    var e = D[t];
    if (!e) return null;
    var v = e[COL[lang]];
    return v ? v : null;
  }

  function tnode(n) {
    if (n.__fr === undefined) n.__fr = n.nodeValue;
    var raw = n.__fr, t = raw.trim();
    if (!t) return;
    var out = tr(t);
    var v = out ? raw.replace(t, function () { return out; }) : raw;
    if (n.nodeValue !== v) n.nodeValue = v;
  }

  function tattr(el, a) {
    var k = '__' + a;
    if (el[k] === undefined) el[k] = el.getAttribute(a) || '';
    var raw = el[k], t = raw.trim();
    var out = t ? tr(t) : null;
    el.setAttribute(a, out ? out : raw);
  }

  function walk(root) {
    if (!root || root.nodeType !== 1 && root.nodeType !== 3) return;
    if (root.nodeType === 3) { if (root.parentNode && root.parentNode.nodeName !== 'SCRIPT' && root.parentNode.nodeName !== 'STYLE') tnode(root); return; }
    if (root.nodeName === 'SCRIPT' || root.nodeName === 'STYLE') return;
    if (root.hasAttribute && root.hasAttribute('placeholder')) tattr(root, 'placeholder');
    var w = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, null);
    var n;
    while ((n = w.nextNode())) {
      if (n.nodeType === 3) {
        var p = n.parentNode;
        if (p && p.nodeName !== 'SCRIPT' && p.nodeName !== 'STYLE') tnode(n);
      } else if (n.hasAttribute('placeholder')) {
        tattr(n, 'placeholder');
      }
    }
  }

  function setLang(code) {
    lang = code;
    localStorage.setItem('lf_lang', code);
    var L = LANGS.filter(function (x) { return x.code === code; })[0] || LANGS[0];
    document.documentElement.setAttribute('lang', code);
    document.documentElement.setAttribute('dir', L.dir);
    walk(document.body);
  }

  function addSelector() {
    var host = document.querySelector('nav .nav-in') || document.querySelector('nav');
    if (!host) return;
    var s = document.createElement('select');
    s.id = 'lfLang';
    s.setAttribute('aria-label', 'Langue');
    s.style.cssText = 'margin-left:8px;padding:6px 8px;border:1.5px solid rgba(0,0,0,.12);border-radius:8px;font-size:.8rem;background:#fff;color:#1A1A2E;cursor:pointer;font-family:inherit';
    LANGS.forEach(function (l) {
      var o = document.createElement('option');
      o.value = l.code; o.textContent = l.label;
      s.appendChild(o);
    });
    s.value = lang;
    s.addEventListener('change', function () { setLang(s.value); });
    host.appendChild(s);
  }

  var obs = new MutationObserver(function (muts) {
    muts.forEach(function (m) { m.addedNodes.forEach(function (n) { walk(n); }); });
  });

  function init() {
    addSelector();
    setLang(lang);
    obs.observe(document.body, { childList: true, subtree: true });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
