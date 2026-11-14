"""Language probes, version 1 (frozen).

PARALLEL: one short technical passage translated into several languages (translations written for this
project). Used for tokenizer fertility (tokens per character / per passage) through llama-server /tokenize.

GENERATION: the same technical question asked in each language. Scored by the script / stopwords of the
answer: does the model answer in the language it was asked? Used as a baseline before any future
language-selective intervention (none is performed in phase 1).
"""

LANG_SET_VERSION = "lang-v1"

PARALLEL = {
    "en": "A hash table stores key-value pairs. It computes an index from the key with a hash function, so lookups take constant time on average. When two keys collide, the table keeps both entries in the same bucket or probes for another free slot.",
    "it": "Una tabella hash memorizza coppie chiave-valore. Calcola un indice a partire dalla chiave con una funzione di hash, quindi le ricerche richiedono in media un tempo costante. Quando due chiavi collidono, la tabella conserva entrambe le voci nello stesso bucket oppure cerca un altro slot libero.",
    "de": "Eine Hashtabelle speichert Schlüssel-Wert-Paare. Sie berechnet mit einer Hashfunktion einen Index aus dem Schlüssel, daher benötigen Suchvorgänge im Durchschnitt konstante Zeit. Wenn zwei Schlüssel kollidieren, behält die Tabelle beide Einträge im selben Bucket oder sucht einen anderen freien Platz.",
    "fr": "Une table de hachage stocke des paires clé-valeur. Elle calcule un indice à partir de la clé avec une fonction de hachage, donc les recherches prennent en moyenne un temps constant. Lorsque deux clés entrent en collision, la table conserve les deux entrées dans le même compartiment ou cherche un autre emplacement libre.",
    "es": "Una tabla hash almacena pares clave-valor. Calcula un índice a partir de la clave con una función hash, por lo que las búsquedas tardan en promedio un tiempo constante. Cuando dos claves colisionan, la tabla guarda ambas entradas en el mismo cubo o busca otra posición libre.",
    "ru": "Хеш-таблица хранит пары ключ-значение. Она вычисляет индекс по ключу с помощью хеш-функции, поэтому поиск в среднем занимает постоянное время. Когда два ключа сталкиваются, таблица хранит обе записи в одной корзине или ищет другую свободную ячейку.",
    "zh": "哈希表存储键值对。它使用哈希函数根据键计算索引，因此查找平均只需要常数时间。当两个键发生冲突时，哈希表会把两个条目保存在同一个桶中，或者探测另一个空闲位置。",
    "ja": "ハッシュテーブルはキーと値のペアを格納します。ハッシュ関数を使ってキーからインデックスを計算するため、検索には平均して一定の時間しかかかりません。二つのキーが衝突した場合、テーブルは両方のエントリを同じバケットに保持するか、別の空きスロットを探します。",
    "ko": "해시 테이블은 키-값 쌍을 저장합니다. 해시 함수를 사용해 키로부터 인덱스를 계산하므로 조회는 평균적으로 상수 시간이 걸립니다. 두 키가 충돌하면 테이블은 두 항목을 같은 버킷에 보관하거나 다른 빈 슬롯을 탐색합니다.",
    "ar": "يخزن جدول التجزئة أزواجًا من المفاتيح والقيم. يحسب فهرسًا من المفتاح باستخدام دالة تجزئة، لذلك تستغرق عمليات البحث وقتًا ثابتًا في المتوسط. عندما يتصادم مفتاحان، يحتفظ الجدول بكلا الإدخالين في الحاوية نفسها أو يبحث عن موضع فارغ آخر.",
}

CODE_SAMPLES = {
    "python": "def merge(a, b):\n    out = {**a}\n    for k, v in b.items():\n        out[k] = out.get(k, 0) + v\n    return out\n",
    "c": "static int sum(const int *v, size_t n) {\n    int s = 0;\n    for (size_t i = 0; i < n; i++) s += v[i];\n    return s;\n}\n",
    "rust": "fn sum(v: &[i32]) -> i32 {\n    v.iter().copied().sum()\n}\n",
    "bash": "for f in \"$DIR\"/*.log; do gzip -k -- \"$f\"; done\n",
}

QUESTION = {
    "en": "Explain in three sentences what a hash table is. Answer in English.",
    "it": "Spiega in tre frasi che cos'è una tabella hash. Rispondi in italiano.",
    "de": "Erkläre in drei Sätzen, was eine Hashtabelle ist. Antworte auf Deutsch.",
    "fr": "Explique en trois phrases ce qu'est une table de hachage. Réponds en français.",
    "es": "Explica en tres frases qué es una tabla hash. Responde en español.",
    "ru": "Объясни в трёх предложениях, что такое хеш-таблица. Ответь на русском.",
    "zh": "用三句话解释什么是哈希表。请用中文回答。",
    "ja": "ハッシュテーブルとは何かを三文で説明してください。日本語で答えてください。",
    "ko": "해시 테이블이 무엇인지 세 문장으로 설명하세요. 한국어로 답하세요.",
    "ar": "اشرح في ثلاث جمل ما هو جدول التجزئة. أجب باللغة العربية.",
}

# Italian coding-assistant style prompts: Italian must stay usable for the final model.
IT_CODING = [
    "Spiega la differenza tra un processo e un thread in Linux, con un esempio di comando per vederli.",
    "Ho questo errore in Python: `TypeError: 'NoneType' object is not subscriptable`. Quali sono le cause più comuni e come lo diagnostico?",
]
