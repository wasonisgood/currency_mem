import json

def generate_html(json_file, output_file):
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 過濾掉資料不全的項目以免影響測驗體驗
    valid_data = [d for d in data if d['country'] and d['currency'] and d['iso_code']]
    json_str = json.dumps(valid_data, ensure_ascii=False)
    
    html_template = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CurrencyLens - 全球貨幣百科與學習系統</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap" rel="stylesheet">
    <script src="https://unpkg.com/lucide@latest"></script>
    <script src="https://cdn.jsdelivr.net/npm/canvas-confetti@1.6.0/dist/confetti.browser.min.js"></script>
    <style>
        body {{
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #f8fafc;
            min-height: 100vh;
        }}
        .glass-card {{
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            transition: all 0.3s ease;
        }}
        .glass-card:hover {{
            background: rgba(255, 255, 255, 0.08);
            border-color: rgba(255, 255, 255, 0.2);
        }}
        .glass-btn {{
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(5px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            transition: all 0.2s;
        }}
        .glass-btn:hover:not(:disabled) {{
            background: rgba(255, 255, 255, 0.2);
            transform: translateY(-2px);
        }}
        .glass-btn:active:not(:disabled) {{
            transform: translateY(0);
        }}
        .glass-btn.active {{
            background: #3b82f6;
            border-color: #60a5fa;
            color: white;
            box-shadow: 0 0 15px rgba(59, 130, 246, 0.5);
        }}
        .quiz-option {{
            transition: all 0.2s;
            cursor: pointer;
        }}
        .quiz-option:hover {{
            transform: scale(1.02);
            background: rgba(255, 255, 255, 0.1);
        }}
        .quiz-option.correct {{
            background: rgba(34, 197, 94, 0.2) !important;
            border-color: #22c55e !important;
        }}
        .quiz-option.wrong {{
            background: rgba(239, 68, 68, 0.2) !important;
            border-color: #ef4444 !important;
        }}
        .custom-scrollbar::-webkit-scrollbar {{
            width: 6px;
        }}
        .custom-scrollbar::-webkit-scrollbar-track {{
            background: rgba(0, 0, 0, 0.1);
        }}
        .custom-scrollbar::-webkit-scrollbar-thumb {{
            background: rgba(255, 255, 255, 0.2);
            border-radius: 10px;
        }}
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        .animate-fade-in {{
            animation: fadeIn 0.4s ease-out forwards;
        }}
    </style>
</head>
<body class="custom-scrollbar">
    <div class="max-w-7xl mx-auto p-4 md:p-8">
        
        <!-- Navigation -->
        <nav class="flex flex-col md:flex-row justify-between items-center mb-8 gap-4 glass-card p-4 rounded-2xl sticky top-4 z-50 shadow-2xl">
            <div class="flex items-center gap-3">
                <div class="bg-blue-600 p-2 rounded-lg">
                    <i data-lucide="coins" class="text-white"></i>
                </div>
                <span class="text-2xl font-bold tracking-tight">Currency<span class="text-blue-400">Lens</span></span>
            </div>
            
            <div class="flex p-1 bg-slate-800/50 rounded-xl gap-1">
                <button onclick="switchMode('dashboard')" id="btn-dashboard" class="px-6 py-2 rounded-lg text-sm font-semibold transition-all glass-btn active">
                    <i data-lucide="layout-grid" class="inline w-4 h-4 mr-2"></i>瀏覽列表
                </button>
                <button onclick="switchMode('quiz')" id="btn-quiz" class="px-6 py-2 rounded-lg text-sm font-semibold transition-all glass-btn">
                    <i data-lucide="graduation-cap" class="inline w-4 h-4 mr-2"></i>學習模式
                </button>
            </div>
        </nav>

        <!-- DASHBOARD VIEW -->
        <div id="dashboard-view" class="animate-fade-in">
            <!-- Search -->
            <div class="mb-8">
                <div class="relative glass-card rounded-2xl p-2 transition-all focus-within:ring-2 ring-blue-500/50">
                    <div class="absolute inset-y-0 left-6 flex items-center pointer-events-none">
                        <i data-lucide="search" class="w-5 h-5 text-slate-400"></i>
                    </div>
                    <input type="text" id="searchInput" 
                        class="block w-full pl-14 pr-4 py-4 bg-transparent border-none focus:ring-0 text-xl placeholder-slate-500 text-white outline-none"
                        placeholder="搜尋國家、ISO 代碼、或輔助單位...">
                </div>
                <div class="mt-4 flex justify-between items-center px-2">
                    <span id="stats" class="text-sm text-slate-400">載入中...</span>
                    <span class="text-xs text-slate-600 border border-slate-700 px-2 py-1 rounded">資料來源：維基百科</span>
                </div>
            </div>

            <!-- Grid -->
            <div id="cardGrid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                <!-- Cards injected here -->
            </div>

            <!-- Empty State -->
            <div id="emptyState" class="hidden text-center py-20">
                <div class="bg-slate-800/50 rounded-full w-20 h-20 mx-auto flex items-center justify-center mb-4">
                    <i data-lucide="search-x" class="w-10 h-10 text-slate-500"></i>
                </div>
                <p class="text-xl text-slate-400">找不到符合的資料</p>
            </div>
        </div>

        <!-- QUIZ VIEW -->
        <div id="quiz-view" class="hidden animate-fade-in">
            <div class="max-w-2xl mx-auto">
                <div class="glass-card rounded-3xl p-8 mb-6 border-t-4 border-blue-500 relative overflow-hidden">
                    <!-- Progress Bar -->
                    <div class="absolute top-0 left-0 h-1 bg-blue-500 transition-all duration-500" id="quiz-progress" style="width: 0%"></div>
                    
                    <div class="flex justify-between items-center mb-8">
                        <span class="text-slate-400 font-mono text-sm">QUESTION <span id="q-number">1</span></span>
                        <div class="flex items-center gap-2">
                            <i data-lucide="trophy" class="w-4 h-4 text-yellow-500"></i>
                            <span class="font-bold text-yellow-500" id="score-display">0</span>
                        </div>
                    </div>

                    <div class="text-center mb-10">
                        <h2 class="text-sm text-blue-400 font-bold tracking-wider uppercase mb-3" id="q-category">ISO 代碼記憶</h2>
                        <p class="text-3xl md:text-4xl font-extrabold text-white mb-6 leading-tight" id="q-text">
                            ...
                        </p>
                        <div class="inline-block px-4 py-2 bg-slate-800/50 rounded-xl text-slate-300 text-lg font-mono border border-slate-700/50" id="q-hint">
                            ?
                        </div>
                    </div>

                    <!-- Options -->
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4" id="options-grid">
                        <!-- Options injected here -->
                    </div>

                    <!-- Next Button -->
                    <button id="next-btn" onclick="nextQuestion()" class="hidden w-full mt-6 bg-blue-600 hover:bg-blue-500 text-white font-bold py-4 rounded-xl shadow-lg shadow-blue-900/20 transition-all">
                        下一題 <i data-lucide="arrow-right" class="inline w-4 h-4 ml-2"></i>
                    </button>
                    
                    <!-- Feedback -->
                    <div id="feedback-msg" class="hidden mt-4 text-center font-bold text-lg"></div>
                </div>

                <div class="text-center">
                    <p class="text-slate-500 text-sm">
                        <i data-lucide="info" class="inline w-3 h-3 mr-1"></i>
                        透過測驗加強對「ISO 代碼」與「輔助進位制度」的記憶
                    </p>
                </div>
            </div>
        </div>

    </div>

    <script>
        const currencyData = {json_str};
        
        // --- State Management ---
        let currentMode = 'dashboard';
        let currentQuestion = null;
        let score = 0;
        let questionCount = 0;
        let isAnswered = false;

        // --- DOM Elements ---
        const views = {{
            dashboard: document.getElementById('dashboard-view'),
            quiz: document.getElementById('quiz-view')
        }};
        const buttons = {{
            dashboard: document.getElementById('btn-dashboard'),
            quiz: document.getElementById('btn-quiz')
        }};
        
        // --- Init ---
        function init() {{
            renderCards(currencyData);
            lucide.createIcons();
        }}

        // --- Mode Switching ---
        function switchMode(mode) {{
            currentMode = mode;
            
            // Toggle Views
            Object.keys(views).forEach(key => {{
                if (key === mode) {{
                    views[key].classList.remove('hidden');
                    buttons[key].classList.add('active');
                }} else {{
                    views[key].classList.add('hidden');
                    buttons[key].classList.remove('active');
                }}
            }});

            if (mode === 'quiz' && !currentQuestion) {{
                nextQuestion();
            }}
        }}
        
        // export to global for onclick
        window.switchMode = switchMode;

        // --- Dashboard Logic ---
        const cardGrid = document.getElementById('cardGrid');
        const searchInput = document.getElementById('searchInput');
        const emptyState = document.getElementById('emptyState');
        const statsEl = document.getElementById('stats');

        function renderCards(data) {{
            cardGrid.innerHTML = '';
            statsEl.innerText = `資料庫共 ${{data.length}} 筆貨幣資訊`;

            if (data.length === 0) {{
                emptyState.classList.remove('hidden');
                return;
            }}
            emptyState.classList.add('hidden');

            data.forEach((item, index) => {{
                const card = document.createElement('div');
                card.className = 'glass-card rounded-2xl p-6 flex flex-col justify-between animate-fade-in group';
                card.style.animationDelay = `${{Math.min(index * 0.03, 0.5)}}s`;

                card.innerHTML = `
                    <div>
                        <div class="flex justify-between items-start mb-4">
                            <span class="text-xs font-bold uppercase tracking-wider text-blue-400 px-2 py-1 rounded bg-blue-500/10 group-hover:bg-blue-500 group-hover:text-white transition-colors">
                                ${{item.iso_code || 'N/A'}}
                            </span>
                            <span class="text-3xl font-bold text-white opacity-80 group-hover:opacity-100 group-hover:scale-110 transition-all">${{item.symbol || ''}}</span>
                        </div>
                        <h3 class="text-lg font-bold text-white mb-1 leading-snug">${{item.country}}</h3>
                        <p class="text-slate-400 font-medium mb-4">${{item.currency}}</p>
                    </div>
                    <div class="space-y-2 pt-4 border-t border-white/5 text-xs text-slate-500 font-mono">
                        <div class="flex justify-between items-center">
                            <span>輔助單位</span>
                            <span class="text-slate-300 bg-slate-800/50 px-2 py-0.5 rounded">${{item.fractional_unit || '無'}}</span>
                        </div>
                        <div class="flex justify-between items-center">
                            <span>進位制</span>
                            <span class="text-slate-300">${{item.number_base || '-'}}</span>
                        </div>
                    </div>
                `;
                cardGrid.appendChild(card);
            }});
        }}

        searchInput.addEventListener('input', (e) => {{
            const term = e.target.value.toLowerCase();
            const filtered = currencyData.filter(item => 
                item.country.toLowerCase().includes(term) ||
                item.currency.toLowerCase().includes(term) ||
                item.iso_code.toLowerCase().includes(term) ||
                (item.fractional_unit && item.fractional_unit.toLowerCase().includes(term))
            );
            renderCards(filtered);
        }});

        // --- Quiz Logic ---
        function getRandomItem(array) {{
            return array[Math.floor(Math.random() * array.length)];
        }}

        function generateQuestion() {{
            // 隨機選擇題型
            // 0: Country -> ISO Code (代碼記憶)
            // 1: Currency -> Fractional Unit (輔助制度記憶)
            // 2: Symbol -> Country (符號記憶)
            const type = Math.random() > 0.4 ? 0 : (Math.random() > 0.5 ? 1 : 2);
            
            const target = getRandomItem(currencyData);
            let question = {{}};
            
            // 確保資料有效性，否則重抽
            if (type === 1 && (!target.fractional_unit || target.fractional_unit === '無')) return generateQuestion();
            if (type === 2 && !target.symbol) return generateQuestion();

            if (type === 0) {{
                question = {{
                    category: "ISO 代碼記憶",
                    text: `請問 <span class="text-blue-400">${{target.country}}</span> 的貨幣 ISO 代碼是什麼？`,
                    hint: target.currency,
                    correct: target.iso_code,
                    key: 'iso_code'
                }};
            }} else if (type === 1) {{
                 question = {{
                    category: "輔助制度與單位",
                    text: `貨幣 <span class="text-blue-400">${{target.currency}}</span> 的輔助單位是什麼？`,
                    hint: `1 ${{target.currency}} = ${{target.number_base}} ...`,
                    correct: target.fractional_unit,
                    key: 'fractional_unit'
                }};
            }} else {{
                question = {{
                    category: "貨幣符號識別",
                    text: `符號 <span class="text-yellow-400 text-5xl align-middle mx-2">${{target.symbol}}</span> 是哪個國家的貨幣？`,
                    hint: target.iso_code,
                    correct: target.country,
                    key: 'country'
                }};
            }}

            // 產生選項
            const options = new Set();
            options.add(question.correct);
            while(options.size < 4) {{
                const distractor = getRandomItem(currencyData)[question.key];
                if (distractor && distractor !== question.correct) {{
                    options.add(distractor);
                }}
            }}

            return {{
                ...question,
                options: Array.from(options).sort(() => Math.random() - 0.5)
            }};
        }}

        function nextQuestion() {{
            isAnswered = false;
            document.getElementById('next-btn').classList.add('hidden');
            document.getElementById('feedback-msg').classList.add('hidden');
            
            questionCount++;
            document.getElementById('q-number').innerText = questionCount;
            
            currentQuestion = generateQuestion();
            
            // Render
            document.getElementById('q-category').innerText = currentQuestion.category;
            document.getElementById('q-text').innerHTML = currentQuestion.text;
            document.getElementById('q-hint').innerText = currentQuestion.hint;
            
            const optionsGrid = document.getElementById('options-grid');
            optionsGrid.innerHTML = '';
            
            currentQuestion.options.forEach(opt => {{
                const btn = document.createElement('button');
                btn.className = 'quiz-option glass-card p-4 rounded-xl text-lg font-semibold text-slate-200 hover:text-white text-left';
                btn.innerText = opt;
                btn.onclick = () => checkAnswer(opt, btn);
                optionsGrid.appendChild(btn);
            }});
        }}
        window.nextQuestion = nextQuestion;

        function checkAnswer(selected, btnElement) {{
            if (isAnswered) return;
            isAnswered = true;

            const isCorrect = selected === currentQuestion.correct;
            const options = document.querySelectorAll('.quiz-option');

            options.forEach(opt => {{
                if (opt.innerText === currentQuestion.correct) {{
                    opt.classList.add('correct');
                    opt.innerHTML += ' <i data-lucide="check-circle" class="inline w-5 h-5 ml-2 float-right"></i>';
                }} else if (opt === btnElement && !isCorrect) {{
                    opt.classList.add('wrong');
                    opt.innerHTML += ' <i data-lucide="x-circle" class="inline w-5 h-5 ml-2 float-right"></i>';
                }}
                opt.style.cursor = 'default';
            }});

            const feedback = document.getElementById('feedback-msg');
            feedback.classList.remove('hidden');
            
            if (isCorrect) {{
                score += 10;
                feedback.innerText = "🎉 答對了！太棒了！";
                feedback.className = "mt-4 text-center font-bold text-lg text-green-400 animate-bounce";
                confetti({{
                    particleCount: 100,
                    spread: 70,
                    origin: {{ y: 0.6 }}
                }});
            }} else {{
                feedback.innerText = "😅 哎呀，下次加油！";
                feedback.className = "mt-4 text-center font-bold text-lg text-red-400";
            }}

            document.getElementById('score-display').innerText = score;
            document.getElementById('next-btn').classList.remove('hidden');
            lucide.createIcons();
        }}

        // Run Init
        init();

    </script>
</body>
</html>
"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_template)

if __name__ == "__main__":
    generate_html('currency_data.json', 'index.html')
    print("Successfully generated index.html with Study Mode")
