# Distill-Align

<img src="docs/assets/logo.svg" alt="Distill-Align — مصنع استخلاص الاستدلال المنظَّم" width="640">

[![Python 3.11–3.14](https://img.shields.io/badge/python-3.11%E2%80%933.14-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI](https://github.com/omarjson/Distill-Align/actions/workflows/ci.yml/badge.svg)](https://github.com/omarjson/Distill-Align/actions/workflows/ci.yml)
[![Docs](https://github.com/omarjson/Distill-Align/actions/workflows/docs.yml/badge.svg)](https://omarjson.github.io/Distill-Align/)
[![Release](https://img.shields.io/github/v/release/omarjson/Distill-Align.svg)](https://github.com/omarjson/Distill-Align/releases/latest)
[![Security](https://github.com/omarjson/Distill-Align/actions/workflows/security-scan.yml/badge.svg)](https://github.com/omarjson/Distill-Align/actions/workflows/security-scan.yml)

> **Distill-Align: مصنع استخلاص الاستدلال المنظَّم**
>
> إطار عمل بواجهة سطر أوامر ومكتبة بايثون يقوم بأتمتة إنتاج مجموعات بيانات عالية
> الجودة للضبط الدقيق من بيانات المجال الخام. يستخدم نماذج استدلال حدودية واسعة
> السياق كمعلِّمين، ويلتقط آثار تفكيرها، ثم يصفّي تلك الآثار ويحوّلها إلى صيغ
> تعليمات منظَّمة صالحة للضبط الدقيق.

🌐 **English**: [README.md](README.md)

📖 **الوثائق**: [omarjson.github.io/Distill-Align](https://omarjson.github.io/Distill-Align/) · [البنية](docs/architecture.md) · [حالات الاستخدام](docs/use-cases.md) · [المقارنة](docs/comparison.md) · [القياس](docs/benchmarks.md) · [الاختبار](docs/testing.md) · [النماذج والأسعار](docs/models.md)

---

![مسار العمل في Distill-Align](docs/assets/pipeline.svg)

## لماذا Distill-Align

- **المراحل الثلاث ملفات.** `chunks.json` و`conversations.json` يفصلان بين
  المراحل، فيمكنك فحص أي خطوة أو تعديلها أو استبدالها بسكربت خاص بك.
- **كتالوج واحد هو المصدر.** معرّفات النماذج وأسعارها ونوافذ سياقها وحالتها
  ومفتاح حدّ الرموز كلها في `synthesis/models/catalog.py`، ويقرأها CLI وTUI
  وحاسب التكلفة وسجل المزوّدين. يعرضها الأمر `distill-align models`.
- **تماثل المزوّدين بلا حزم SDK.** كل عميل غلاف صغير حول `httpx` مع مخرجات
  منظَّمة تُترجم لكل مزوّد (OpenAI `json_schema`، Anthropic `output_config`،
  Gemini `responseSchema`، Ollama `format`، vLLM `guided_json`).
- **هندسة مجموعات البيانات مدمجة.** التخزين المؤقت ونقاط الاستئناف وإزالة
  التكرار والتحقق وتقسيم البيانات وبطاقة المجموعة جزء من المسار لا وصفات
  في دفتر ملاحظات.
- **الواجهة النصية هي سطر الأوامر.** النماذج والقوالب والمعالج تُعبَّأ من نفس
  السجل والكتالوج، فلا تختلف الواجهتان.

## لمحة سريعة

| | |
|---|---|
| **الإصدار** | 1.0.0 (أول إصدار على GitHub؛ يُثبَّت من ملفه أو من المستودع) |
| **التوزيع** | إصدارات GitHub فقط — ملف وِيل وملف مصدري مع كل إصدار (لا حزمة PyPI) |
| **بايثون** | 3.11 و3.12 و3.13 و3.14 (لينكس، ماك، ويندوز) |
| **المزوّدون** | 14 مزوّدًا مدمجًا (OpenAI، Anthropic، Gemini، Azure، Ollama، vLLM، Qwen، OpenRouter، LiteLLM، Together، Groq، Mistral، DeepSeek، Cohere) + مزوّدون مخصّصون |
| **نماذج المعلّمين** | كتالوج واحد (`synthesis/models/catalog.py`) بمعرّفات ديسمبر 2026 وأسعارها ونوافذ سياقها وحالة دعمها — الأمر `distill-align models` |
| **صيغ التصدير** | 14 صيغة (ShareGPT، Alpaca، ChatML، HF messages، JSONL، Parquet، preference، DPO، ORPO، KTO، GRPO، agent، RAG-QA، conversation) |
| **الاختبارات** | وحدة، خصائص، تكامل، واجهة TUI، قياس أداء — 3 أنظمة × بايثون 3.11–3.14 |

## ماذا يفعل

```text
ملفات خام  ──▶  الاستيعاب  ──▶  التوليد  ──▶  التصدير
(PDF، MD،       (التقطيع)       (نموذج        (ShareGPT،
 كود، HTML)                      معلّم)         Alpaca، ...)
```

- **استيعاب ذكي** — تقطيع غير متزامن واعٍ بالبنية للـ Markdown والكود (وكذلك
  PDF وDOCX وHTML وCSV وJSON ودفاتر Jupyter وصفحات الويب)، مع مقطِّعات دلالية
  و«الأب–الابن» والسياق المتأخر، وتسلسل صفوف الجداول، ومحلّل Docling اختياري.
- **توليد متعدد المزوّدين** — 14 مزوّدًا خلف بركة عمّال غير متزامنة، مع مخرجات
  منظَّمة صارمة لكل مزوّد، وإعادة محاولة، وتحديد معدّل، وذاكرة تخزين مؤقت
  للمحتوى، ونقاط استئناف بعد التعطّل.
- **المحوِّل السقراطي** — يحوّل الاستدلال الخام إلى حوارات متعددة الأدوار، مع
  أوضاع Evol-Instruct وRAG-QA المستندة إلى مصادر ومسارات أدوات/وكلاء والسلامة
  الدستورية وآثار التقطير.
- **مشذّب الهيكل** — يزيل الحشو الحواري لاستخلاص مخرجات الأدوات أو البنية فقط.
- **الحكم بالذكاء الاصطناعي (اختياري)** — تقييم للجودة بثقة معيارية بين 0 و1،
  ومعايير للأمانة والاستناد إلى المصادر، وحَكَمان (بوّابة + تدقيق)، وبوّابة
  `distill-align evaluate` للـ CI مع فحص التلوّث.
- **توليد التفضيلات** — أزواج DPO، وتسميات KTO، وثلاثيات ORPO، ومجموعات GRPO.
- **التصدير** — 14 صيغة، وتدفّق JSONL لمجموعات أكبر من الذاكرة، وParquet،
  وتقسيم تدريب/تحقق/اختبار، وتحقّق، وسكربتات Unsloth للتدريب.
- **تتبّع التكلفة** — كل طلب يُحسب ويُسعَّر من الكتالوج، فيطابق
  `distill-align cost-report` ما ستفوتره الجهة المزوّدة.
- **واجهة TUI غنية** — لوحة متابعة، ومعالج بدء سريع، وفحوص ما قبل التشغيل،
  وقوالب، وسجل حيّ.

### الجديد في 1.0.0

- **المستودع قابل للتثبيت مجددًا** (كان ملف القفل قديمًا منذ 0.1.x)، وعمل
  `Lockfile` يعيد توليده مع كل تغيير في `pyproject.toml`.
- **الاعتماديات إلى الإصدارات الحالية**: Textual 8.2، typer 0.29، pypdf 7.2،
  httpx 0.28، ruff 0.17، mypy 2.3، pytest 9.1، fastmcp 4.2، huggingface-hub 1.23.
- **الكتالوج محدَّث إلى ديسمبر 2026** مع أعلام القدرات (`tokens_param`،
  `supports_thinking`، `max_output`) وإبقاء المعرّفات المسحوبة كأسماء بديلة.
  راجع [CHANGELOG.md](CHANGELOG.md).

## حالات الاستخدام

| تريد أن… | الوضع | الناتج |
|---|---|---|
| تجيب عن أسئلة حول وثائقك | `qa` / `teach` / `explain` | `hf_messages`، `sharegpt` |
| تشرح كودك وتصحّح أخطاءه | `debug` / `review` | `chatml`، `hf_messages` |
| تدرّب مُجيب RAG مستندًا إلى المصادر | `rag_qa` | `rag_qa` (ومجموعة تقييم للاسترجاع أيضًا) |
| تعلّم استدعاء الأدوات | `tool_call` | `agent` |
| تجعل سلوك السلامة صريحًا | `constitutional` | `sharegpt`، `preference` |
| تحتفظ بآثار تفكير المعلّم | `distill` | `hf_messages` |
| تبني بيانات DPO/ORPO/KTO/GRPO | أي وضع + `--judge` | `preference`، `dpo`، `orpo`، `kto`، `grpo` |
| تحجب البيانات الحساسة قبل الإرسال | — + `--scan-pii` | `chunks.json` بعد الحجب |

عشرة سيناريوهات عملية بالأوامر والنواتج: [docs/use-cases.md](docs/use-cases.md).

## كيف يقارن

| | Distill-Align | distilabel | synthetic-data-kit | Curator | alignment-handbook | Unsloth |
|---|---|---|---|---|---|---|
| الشكل | CLI + TUI + واجهة برمجية من الطرف إلى الطرف | مكتبة قابلة للتركيب | CLI يعتمد vLLM | مكتبة قابلة للتركيب | وصفات تدريب | مكتبة تدريب |
| محمّلات ومقطِّعات مستندات | ✓ مدمجة | جزئي | جزئي | — | — | — |
| مزوّدون مستضافون | 14 | كثير | vLLM أولًا | vLLM/LiteLLM | عبر TRL | — |
| حكم LLM مدمج | ✓ | ✓ (خطوات) | ✓ (curate) | — | — | — |
| صيغ التفضيل | ✓ DPO/ORPO/KTO/GRPO | جزئي | جزئي | — | يدرّبها | يدرّبها |
| سكربتات Unsloth | ✓ تُولَّد | — | — | — | — | ✓ |
| الترخيص | MIT | Apache-2.0 | Apache-2.0 | Apache-2.0 | Apache-2.0 | Apache-2.0 |

Distill-Align هو الخيار المتكامل ذو الرأي الواضح؛ وللرسوم البيانية الحرة أو
عناقيد vLLM الضخمة أو التدريب فقط، قد تكون أداة أخرى أنسب. المصفوفة الكاملة
في [docs/comparison.md](docs/comparison.md).

## القياس

تقيس المجموعة النصف المحلي من المسار: التحميل والتقطيع والصيغ والتحقق وتصدير
كل صيغة من مجموعة اصطناعية من 200 مستند. زمن المعلّم مستبعَد عمدًا.

```bash
make bench
poetry run pytest tests/benchmarks --benchmark-only --benchmark-json bench.json --no-cov
```

يشغّل CI المجموعة عند كل دفع إلى `main`، وينشر جدول `min / mean / median / max`
في ملخّص التشغيل ويرفع `benchmark-results`. المنهجية وأحجام المجموعة وكيفية
المقارنة بين الأجهزة: [docs/benchmarks.md](docs/benchmarks.md).

## أمثلة

| السكربت | يحتاج مفتاحًا | يعرض |
|---|---|---|
| `01_basic_ingest.py` | لا | استيعاب المجموعة النموذجية وطباعة الإحصاءات |
| `02_synthesize_openai.py` | نعم | تحويل القطع إلى حوارات بمعلّم حقيقي |
| `03_export_formats.py` | لا* | أربع صيغ مع تقسيم وبطاقة وتحقق |
| `04_custom_prompts.py` | نعم | مطالبات Jinja مخصّصة |
| `05_full_pipeline.py` | نعم | المسار الكامل من البداية إلى النهاية |
| `06_evaluate_and_export.py` | **لا** | بوّابة الجودة ← أزواج التفضيل ← 12 صيغة |

\* يستخدم ناتج `02`.

```bash
# جولة بلا مفتاح ولا شبكة
python examples/01_basic_ingest.py
python examples/06_evaluate_and_export.py
```

تتضمّن البيانات النموذجية أربعة مستندات (Markdown وPython وCSV ونص) وأربع
قطع جاهزة وثماني محادثات مُقيَّمة بفجوة درجات، فتجرّب `evaluate` و`preference`
وDPO وKTO وGRPO دون استهلاك أي رمز. التفاصيل وأشكال النواتج:
[docs/examples.md](docs/examples.md).

## التثبيت

يُوزَّع Distill-Align عبر **إصدارات GitHub** (لا توجد حزمة على PyPI). ثبّت ملف
الوِيل المرفق بأحدث إصدار، أو ثبّت مباشرة من المستودع:

```bash
# من ملف الإصدار (نزّله من صفحة الإصدارات أولًا)
pip install "distill_align-1.0.0-py3-none-any.whl"

# أو مباشرة من المستودع (أحدث نسخة من main)
pip install "git+https://github.com/omarjson/Distill-Align.git"

# الإضافات الاختيارية تنتقل مع المرجع المباشر
pip install "distill-align[parquet] @ git+https://github.com/omarjson/Distill-Align.git"
pip install "distill-align[all] @ git+https://github.com/omarjson/Distill-Align.git"
```

الإضافات: `parquet` و`hub` و`pii` و`embeddings` و`gateway` و`eval` و`docling`
و`serve` و`mcp` و`all`.

### التحديث والإزالة والتحقق

```bash
# التحديث من المستودع (أو تثبيت ملف إصدار أحدث)
pip install --upgrade "git+https://github.com/omarjson/Distill-Align.git"
pip uninstall distill-align

distill-align --version
distill-align --help
```

## Docker

```bash
docker build -t distill-align .

docker run --rm -v "$(pwd):/app" distill-align --help

docker run --rm \
  -v "$(pwd)/data:/app/data" \
  -v "$(pwd)/output:/app/output" \
  -e OPENAI_API_KEY="sk-..." \
  distill-align synthesize \
    --input /app/data/chunks.json \
    --output /app/output/conversations.json \
    --provider openai \
    --model gpt-6.1-terra
```

## الإعداد

ثلاث طبقات، الأعلى أولوية أولًا:

1. **وسائط سطر الأوامر** — ما تمرّره وقت التشغيل
2. **متغيّرات البيئة** — بادئتها `DISTILL_`
3. **ملف الإعداد** — YAML/TOML يُنشأ بالأمر `distill-align init`

```bash
distill-align init
```

> 📖 مرجع الإعداد الكامل: [docs/configuration.md](docs/configuration.md)

### إعداد سريع بالبيئة فقط

```bash
export DISTILL_LLM_PROVIDER=openai
export DISTILL_LLM_MODEL=gpt-6.1-terra
export DISTILL_LLM_API_KEY=sk-...
export DISTILL_LOG_LEVEL=INFO
```

## متغيّرات البيئة (مفاتيح الواجهات)

| المتغيّر | المطلوب لـ | الوصف |
|---|---|---|
| `OPENAI_API_KEY` | OpenAI / Azure | مفتاح OpenAI |
| `ANTHROPIC_API_KEY` | Anthropic | مفتاح Anthropic |
| `GOOGLE_API_KEY` أو `GEMINI_API_KEY` | Google Gemini | مفتاح Google AI Studio |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI | مفتاح المورد في Azure |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI | عنوان نقطة نهاية Azure |
| `DASHSCOPE_API_KEY` | Qwen | مفتاح Alibaba DashScope |
| `DEEPSEEK_API_KEY` | DeepSeek | مفتاح DeepSeek |
| `MISTRAL_API_KEY` | Mistral | مفتاح Mistral |
| `OPENROUTER_API_KEY` | OpenRouter | مفتاح OpenRouter |
| `LITELLM_API_KEY` | LiteLLM | مفتاح الوسيط (لا يلزم لمُضيف محلي) |
| `TOGETHER_API_KEY` / `GROQ_API_KEY` / `COHERE_API_KEY` | Together / Groq / Cohere | مفاتيح بوّابات |
| `DISTILL_LLM_API_KEY` | أي مزوّد | تجاوز عام (له الأولوية) |

لا يحتاج Ollama وvLLM إلى مفتاح افتراضيًا (استخدم `DISTILL_LLM_API_KEY`
إذا كان خادم vLLM خلف مصادقة).

## بداية سريعة

```bash
# استيعاب البيانات وتقطيعها
distill-align ingest --source ./my-docs --output ./chunks.json

# عرض ما يعرفه هذا التثبيت من نماذج وأسعار
distill-align models
distill-align models --provider anthropic --legacy

# توليد الحوارات (مع تقييم الحكم)
distill-align synthesize \
    --input ./chunks.json \
    --output ./conversations.json \
    --provider openai \
    --model gpt-6.1-terra \
    --judge \
    --judge-model gpt-6-luna

# التصدير إلى صيغة تدريب
distill-align export \
    --input ./conversations.json \
    --format hf_messages \
    --output ./dataset

# توليد أزواج التفضيل لتدريب DPO
distill-align export \
    --input ./conversations.json \
    --format preference \
    --output ./dpo-pairs

# بوّابة جودة بلا نموذج (مناسبة للـ CI) مع فحص التلوّث
distill-align evaluate \
    --input ./conversations.json \
    --threshold 0.5

# تشغيل واجهة REST (تتطلب إضافة serve)
distill-align serve --port 8000

# تشغيل الواجهة النصية
distill-align tui
```

## المزوّدون المدعومون

| المزوّد | بلا SDK | مخرجات منظَّمة | المصادقة |
|---|---|---|---|
| OpenAI | ✓ | ✓ (`json_schema` صارم) | مفتاح |
| Anthropic | ✓ | ✓ (`output_config`، عام) | مفتاح |
| Google Gemini | ✓ | ✓ (`responseSchema`) | مفتاح |
| Azure OpenAI | ✓ | ✓ | مفتاح أو Entra ID |
| Alibaba Qwen | ✓ | ✓ (متوافق مع OpenAI) | `DASHSCOPE_API_KEY` |
| DeepSeek | ✓ | ✓ | مفتاح |
| Mistral | ✓ | ✓ | مفتاح |
| OpenRouter / LiteLLM / Together / Groq / Cohere | ✓ | ✓ (بوّابة) | مفتاح |
| Ollama | ✓ | ✓ (`format`) | لا شيء (محلي) |
| vLLM | ✓ | ✓ (`guided_json`) | لا شيء / مفتاح |

### النموذج الافتراضي لكل مزوّد

| المزوّد | النموذج |
|---|---|
| `openai` | `gpt-6.1-terra` |
| `anthropic` | `claude-sonnet-5-5` |
| `gemini` | `gemini-4-hydrogen` |
| `azure` | `gpt-6.1-terra` |
| `deepseek` | `deepseek-flash` |
| `mistral` | `mistral-small-latest` |
| `qwen` | `qwen3.8-flash` |
| `ollama` | `qwen3:30b` |
| `vllm` | `meta-llama/Llama-4-Scout-17B-16E-Instruct` |
| `openrouter` | `qwen/qwen3-30b-a3b` |
| `litellm` | `gpt-6.1-terra` |
| `together` | `meta-llama/Llama-4-Scout-17B-16E-Instruct` |
| `groq` | `llama-3.3-70b-versatile` |
| `cohere` | `command-r-plus` |

كل المعرّفات والأسعار ونوافذ السياق وحالة الدعم في
`synthesis/models/catalog.py`؛ ويعرضها [docs/models.md](docs/models.md)
والأمر `distill-align models`.

## صيغ التصدير

| الصيغة | الامتداد | الوصف |
|---|---|---|
| `hf_messages` | `.jsonl` | صيغة رسائل HuggingFace (المستحسن) |
| `jsonl` | `.jsonl` | JSON Lines عام (يدعم التدفّق) |
| `parquet` | `.parquet` | صيغة عمودية (تتطلب `pyarrow`) |
| `sharegpt` | `.json` | صيغة ShareGPT |
| `alpaca` | `.json` | صيغة Alpaca |
| `chatml` | `.json` | صيغة ChatML |
| `conversation` | `.json` | تصدير مخطط المحادثة الخام |
| `preference` | `.json` | أزواج DPO (تتطلب درجات الحكم) |
| `dpo` / `orpo` | `.json` | ثلاثيات DPO / ORPO |
| `kto` | `.json` | صفوف KTO غير المزدوجة |
| `grpo` | `.json` | مجموعات GRPO |
| `agent` | `.json` | مسارات الأدوات والوكلاء |
| `rag_qa` | `.json` | صفوف RAG-QA مستندة إلى مصادر |

## الاختبار

تعمل الاختبارات على لينكس وماك وويندوز لبايثون 3.11–3.14، ولا تحتاج أي مفتاح،
وتُحاكي كل نداءات المعلّم. التفاصيل في [docs/testing.md](docs/testing.md).

| المجال | الأمر | ما يثبته |
|---|---|---|
| الوحدة | `pytest tests/unit` | المحمّلات والمقطِّعات والصيغ والحكم والعمّال والذاكرة والأوامر والكتالوج وMCP |
| الخصائص | `pytest tests/property` | ثوابت المخططات باستخدام Hypothesis |
| التكامل | `pytest tests/integration` | استيعاب ← توليد (بمحاكاة) ← تصدير |
| الواجهة | `pytest tests/unit/test_tui_pilot.py` | يضغط أزرار التشغيل فعليًا دون طرفية |
| قياس الأداء | `pytest tests/benchmarks --benchmark-only --no-cov` | سرعة الاستيعاب وصيغ التصدير |
| الصور | `make screenshots` | إعادة توليد صور الوثائق من تشغيلات حقيقية |

التغطية مضمونة عند 40% بواسطة `pytest-cov`، ويرفع CI تقرير HTML/XML.
يجدّد Dependabot الاعتماديات أسبوعيًا، ويعيد عمل `Lockfile` توليد ملف القفل عند
تغيّر `pyproject.toml`.

![لوحة متابعة Distill-Align](https://raw.githubusercontent.com/omarjson/Distill-Align/main/docs/assets/screenshots/tui-dashboard.svg)

![مساعدة distill-align](https://raw.githubusercontent.com/omarjson/Distill-Align/main/docs/assets/screenshots/cli-help.svg)

## بنية المشروع

يتبع المشروع معمارية **الوحدة المتعددة المترابطة**؛ راجع
[docs/architecture.md](docs/architecture.md).

```text
distill-align/
├── src/distill_align/     # حزمة التطبيق
│   ├── core/              # الإعداد والمخططات والسجل والذاكرة ونقاط الاستئناف وPII
│   ├── ingestion/         # المحمّلات والمقطِّعات (PDF وDOCX وHTML والكود...)
│   ├── synthesis/         # العملاء وبركة العمّال والمطالبات والحكم والتكلفة
│   │   └── models/        # عملاء المزوّدين + الكتالوج (المصدر الوحيد للحقيقة)
│   ├── exporter/          # الصيغ والتحقق والتقسيم وتوليد التفضيلات
│   │   └── formatters/    # محوّلات صيغ التصدير (JSONL، Parquet، ShareGPT...)
│   ├── tui/               # واجهة Textual النصية
│   └── cli/               # أوامر Typer
├── tests/                 # وحدة / خصائص / تكامل / قياس أداء / صور
└── docs/                  # الوثائق (MkDocs)
```

## التطوير

```bash
poetry install --with dev,benchmark,property

poetry run pytest          # كما في CI
poetry run ruff check src/ tests/
poetry run ruff format src/ tests/
poetry run mypy src/

make test                  # نفس الخطوات عبر Makefile
make screenshots           # إعادة توليد صور الوثائق
make lock                  # إعادة توليد poetry.lock
```

`python = ">=3.11,<4.0"`، ويختبر CI الإصدارات من 3.11 إلى 3.14.

## المساهمة والأمان

راجع [CONTRIBUTING.md](CONTRIBUTING.md) و[SECURITY.md](SECURITY.md)، ويُتوقّع من
كل مشارك الالتزام بـ[مدوّنة السلوك](CODE_OF_CONDUCT.md).

## الترخيص

ترخيص MIT — راجع [LICENSE](LICENSE) للتفاصيل.
