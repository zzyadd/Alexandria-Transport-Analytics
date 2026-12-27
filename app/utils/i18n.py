"""Small, dependency-free bilingual UI layer for the Streamlit app."""

import streamlit as st


TRANSLATIONS = {
    "English": {
        "Language": "Language",
        "English": "English",
        "Arabic": "Arabic",
    },
    "Arabic": {
        "Language": "اللغة",
        "English": "الإنجليزية",
        "Arabic": "العربية",
        "Alexandria Public Transport Analytics": "تحليلات النقل العام في الإسكندرية",
        "Historical transportation network analysis | 2023–2024": "تحليل شبكة النقل التاريخية | 2023–2024",
        "Project Overview": "نظرة عامة على المشروع",
        "Routes": "الخطوط",
        "Stops": "المواقف",
        "Trips": "الرحلات",
        "Terminals": "المحطات النهائية",
        "Connected to database": "تم الاتصال بقاعدة البيانات",
        "Database connection failed": "فشل الاتصال بقاعدة البيانات",
        "Alexandria Transport Network": "شبكة نقل الإسكندرية",
        "Explore historical routes, stops, and bus terminals.": "استكشف الخطوط والمواقف ومحطات الحافلات التاريخية.",
        "Select a route": "اختر خطاً",
        "Select direction": "اختر الاتجاه",
        "No routes found in the database.": "لم يتم العثور على خطوط في قاعدة البيانات.",
        "No routes found.": "لم يتم العثور على خطوط.",
        "No route geometry is available for this route.": "لا تتوفر خريطة هندسية لهذا الخط.",
        "No shape geometry found for this selection.": "لم يتم العثور على خريطة هندسية لهذا الاختيار.",
        "Route Map": "خريطة الخط",
        "View stops in route order": "عرض المواقف بالترتيب",
        "View route geometry details": "عرض تفاصيل مسار الخط",
        "Shape geometries": "الأشكال الهندسية للمسار",
        "Stops in direction": "المواقف في الاتجاه",
        "Average shape length": "متوسط طول المسار",
        "Route Analysis": "تحليل الخطوط",
        "Direction Comparison": "مقارنة الاتجاهات",
        "Direction Details": "تفاصيل الاتجاه",
        "Stops Sequence": "تسلسل المواقف",
        "Analysis Notes": "ملاحظات التحليل",
        "Available directions": "الاتجاهات المتاحة",
        "Total unique stops": "إجمالي المواقف الفريدة",
        "Network Hubs Analysis": "تحليل محاور الشبكة",
        "Transportation Coverage Analysis": "تحليل تغطية النقل",
        "Data Quality & Validation": "جودة البيانات والتحقق منها",
        "Service Redundancy Analysis": "تحليل تكرار الخدمة",
        "Insights & Findings": "الاستنتاجات والنتائج",
        "Unable to load the map": "تعذر تحميل الخريطة",
        "Unable to load route analysis": "تعذر تحميل تحليل الخط",
        "Unable to load network hub analysis": "تعذر تحميل تحليل محاور الشبكة",
        "Unable to load coverage data": "تعذر تحميل بيانات التغطية",
        "Unable to load quality checks": "تعذر تحميل فحوصات الجودة",
        "Failed to load redundancy analysis": "فشل تحميل تحليل التكرار",
        "Failed to load insights": "فشل تحميل الاستنتاجات",
        "Data Quality & Validation": "جودة البيانات والتحقق منها",
        "Database integrity and validation | Historical dataset 2023–2024": "سلامة قاعدة البيانات والتحقق منها | بيانات تاريخية 2023–2024",
        "Quality Overview": "نظرة عامة على الجودة",
        "Dataset Statistics": "إحصائيات مجموعة البيانات",
        "Referential Integrity": "سلامة العلاقات المرجعية",
        "Duplicate Detection": "اكتشاف التكرارات",
        "Spatial Data Validation": "التحقق من البيانات المكانية",
        "Stop Mapping Audit": "مراجعة ربط المواقف",
        "Mapping Distance Statistics": "إحصائيات مسافات الربط",
        "Mapping Methods and Confidence": "طرق الربط ودرجة الثقة",
        "GeoJSON Stops Linked to Multiple GTFS Stops": "مواقف GeoJSON المرتبطة بأكثر من موقف GTFS",
        "Unmapped GTFS Stops": "مواقف GTFS غير المرتبطة",
        "Validation Summary": "ملخص التحقق",
        "All implemented data quality checks passed.": "اجتازت جميع فحوصات جودة البيانات المنفذة.",
        "No reused GeoJSON stop IDs found.": "لم يتم العثور على معرفات مواقف GeoJSON معاد استخدامها.",
        "All GTFS stops have a mapping record.": "جميع مواقف GTFS لها سجل ربط.",
        "Network Hubs Analysis": "تحليل محاور الشبكة",
        "Top 30 Most Connected Stops": "أكثر 30 موقفاً اتصالاً",
        "Geographic Distribution of Network Hubs": "التوزيع الجغرافي لمحاور الشبكة",
        "Network Hubs Ranking Table": "جدول ترتيب محاور الشبكة",
        "Key Finding": "النتيجة الرئيسية",
        "Transportation Coverage Analysis": "تحليل تغطية النقل",
        "Coverage data is empty.": "بيانات التغطية فارغة.",
        "Coverage Overview": "نظرة عامة على التغطية",
        "Stop Density Distribution": "توزيع كثافة المواقف",
        "Interactive Coverage Map": "خريطة التغطية التفاعلية",
        "Coverage Insights": "استنتاجات التغطية",
        "View Grid-Level Data": "عرض بيانات مستوى الشبكة",
        "Service Redundancy Analysis": "تحليل تكرار الخدمة",
        "No redundancy data available.": "لا تتوفر بيانات عن تكرار الخدمة.",
        "Redundancy Distribution": "توزيع تكرار الخدمة",
        "Most Redundant Routes": "الخطوط الأكثر تكراراً",
        "Routes whose stops are almost entirely served by others": "الخطوط التي تخدم خطوط أخرى معظم مواقفها تقريباً",
        "Top Overlapping Route Pairs": "أكثر أزواج الخطوط تداخلاً",
        "Full redundancy table (all routes)": "جدول التكرار الكامل (كل الخطوط)",
        "Insights & Findings": "الاستنتاجات والنتائج",
        "Insufficient data to build the insights view.": "البيانات غير كافية لإنشاء شاشة الاستنتاجات.",
        "Alexandria Insight Map": "خريطة استنتاجات الإسكندرية",
        "Top Connected Stops (Hubs)": "أكثر المواقف اتصالاً (المحاور)",
        "All Findings": "كل النتائج",
        "Select direction to inspect": "اختر اتجاهاً لفحصه",
        "Direction Comparison": "مقارنة الاتجاهات",
        "Direction Details": "تفاصيل الاتجاه",
        "Stops Sequence": "تسلسل المواقف",
        "View Shape Geometry Details": "عرض تفاصيل الشكل الهندسي",
        "Starting point:": "نقطة البداية:",
        "Ending point:": "نقطة النهاية:",
        "No stops found for this direction.": "لم يتم العثور على مواقف لهذا الاتجاه.",
        "No analysis data available for this route.": "لا تتوفر بيانات تحليلية لهذا الخط.",
        "Stop Density Grid (1 km)": "شبكة كثافة المواقف (1 كم)",
        "500 m Proximity Coverage": "تغطية نطاق 500 متر",
        "Individual Stops (Clustered)": "المواقف الفردية (مجمعة)",
        "Route geometry": "المسار الهندسي",
        "Route stops": "مواقف الخط",
        "Bus terminals": "محطات الحافلات",
        "View stops in route order": "عرض المواقف بالترتيب على الخط",
        "View route geometry details": "عرض تفاصيل المسار الهندسي",
    },
}


def setup_language() -> str:
    """Render the global language control and return the active language."""
    valid_languages = {"English", "Arabic"}
    query_language = st.query_params.get("lang")
    if query_language not in valid_languages:
        query_language = None

    if "language" not in st.session_state:
        st.session_state.language = query_language or "English"
    elif query_language and st.session_state.language != query_language:
        st.session_state.language = query_language

    # Keep the widget's value aligned with the persistent language before
    # rendering it; otherwise a new page can overwrite Arabic with its default.
    if st.session_state.get("language_selector") not in valid_languages:
        st.session_state.language_selector = st.session_state.language

    def sync_language_widget() -> None:
        value = st.session_state.get("language_selector", "English")
        if value in valid_languages:
            st.session_state.language = value
            st.query_params["lang"] = value

    left, right = st.columns([7, 3], gap="large")
    with right:
        st.selectbox(
            "Language",
            ["English", "Arabic"],
            # Keep option labels stable; only the field label follows the UI
            # language. This prevents the selector from visually flipping
            # between translated and untranslated choices on reruns.
            format_func=lambda value: "English" if value == "English" else "العربية",
            key="language_selector",
            label_visibility="visible",
            on_change=sync_language_widget,
        )

    # Also write the initial/default choice so page navigation carries it.
    if st.query_params.get("lang") != st.session_state.language:
        st.query_params["lang"] = st.session_state.language

    direction = "rtl" if st.session_state.language == "Arabic" else "ltr"
    align = "right" if direction == "rtl" else "left"
    st.markdown(
        f"""<style>
        :root {{ --app-direction: {direction}; --app-align: {align}; }}
        .stApp {{ direction: {direction}; }}
        .stApp h1, .stApp h2, .stApp h3, .stApp h4,
        .stApp .stMarkdown, .stApp label,
        .stApp [data-testid="stMetricLabel"],
        .stApp [data-testid="stMetricValue"] {{ text-align: {align}; }}
        .stApp .block-container {{ max-width: 1500px; padding-top: 2rem; padding-bottom: 3rem; }}
        [data-testid="stHorizontalBlock"] {{ direction: {direction}; gap: 1rem; }}
        [data-testid="stMetric"] {{ border: 1px solid rgba(23,107,135,.16); border-radius: 12px; padding: .8rem 1rem; background: rgba(255,255,255,.72); box-shadow: 0 2px 8px rgba(16,42,67,.05); }}
        [data-testid="stDataFrame"], .stApp .js-plotly-plot,
        .stApp iframe, .stApp code, .stApp pre {{ direction: ltr; text-align: left; }}
        .stApp .stButton > button, .stApp [data-baseweb="select"] {{ border-radius: 8px; }}
        @media (max-width: 900px) {{ .stApp .block-container {{ padding-left: 1rem; padding-right: 1rem; }} }}
        </style>""",
        unsafe_allow_html=True,
    )
    return st.session_state.language


def t(text: str) -> str:
    language = st.session_state.get("language", "English")
    translated = TRANSLATIONS[language].get(text, text)
    if language == "Arabic" and translated == text:
        replacements = {
            "Database connection failed:": "فشل الاتصال بقاعدة البيانات:",
            "Unable to load the map:": "تعذر تحميل الخريطة:",
            "Unable to load route analysis:": "تعذر تحميل تحليل الخط:",
            "Unable to load network hub analysis:": "تعذر تحميل تحليل محاور الشبكة:",
            "Unable to load coverage data:": "تعذر تحميل بيانات التغطية:",
            "Unable to load quality checks:": "تعذر تحميل فحوصات الجودة:",
            "Failed to load redundancy analysis:": "فشل تحميل تحليل التكرار:",
            "Failed to load insights:": "فشل تحميل الاستنتاجات:",
            "Direction ": "الاتجاه ",
        }
        for source, target in replacements.items():
            if text.startswith(source):
                return target + text[len(source):]
    return translated


def install_translations() -> None:
    """Translate common Streamlit labels without changing analytics code."""
    if st.session_state.get("_translations_installed"):
        return
    for method_name in ("title", "header", "subheader", "caption", "markdown", "write", "info", "warning", "success", "error", "metric", "selectbox", "expander"):
        original = getattr(st, method_name)
        def translated(*args, _original=original, **kwargs):
            if args and isinstance(args[0], str):
                args = (t(args[0]), *args[1:])
            if "label" in kwargs and isinstance(kwargs["label"], str):
                kwargs["label"] = t(kwargs["label"])
            return _original(*args, **kwargs)
        setattr(st, method_name, translated)
    st.session_state._translations_installed = True
