import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont

# モダンカラースキーム
COLORS = {
    'bg_primary': '#2c3e50',
    'bg_secondary': '#34495e',
    'bg_tertiary': '#ecf0f1',
    'accent': '#3498db',
    'accent_hover': '#2980b9',
    'success': '#27ae60',
    'warning': '#f39c12',
    'danger': '#e74c3c',
    'text_primary': '#2c3e50',
    'text_secondary': '#7f8c8d',
    'text_light': '#ffffff',
    'border': '#bdc3c7'
}

class ToolTip:
    """日本語対応の強化されたツールチップクラス"""
    def __init__(self, widget, text, delay=500):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tooltip_window = None
        self.widget.bind("<Enter>", self.on_enter)
        self.widget.bind("<Leave>", self.on_leave)
        self.widget.bind("<Motion>", self.on_motion)
        self.scheduled = None
    
    def on_enter(self, event=None):
        self.schedule()
    
    def on_leave(self, event=None):
        self.unschedule()
        self.hide_tooltip()
    
    def on_motion(self, event=None):
        self.unschedule()
        self.schedule()
    
    def schedule(self):
        self.unschedule()
        self.scheduled = self.widget.after(self.delay, self.show_tooltip)
    
    def unschedule(self):
        if self.scheduled:
            self.widget.after_cancel(self.scheduled)
            self.scheduled = None
    
    def show_tooltip(self):
        if self.tooltip_window or not self.text:
            return
        
        x, y, _, _ = self.widget.bbox("insert") if hasattr(self.widget, 'bbox') else (0, 0, 0, 0)
        x += self.widget.winfo_rootx() + 20
        y += self.widget.winfo_rooty() + 20
        
        self.tooltip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        
        # ツールチップコンテンツの作成
        frame = tk.Frame(tw, background="#2c3e50", relief="solid", borderwidth=1)
        frame.pack()
        
        label = tk.Label(frame, text=self.text, justify="left",
                        background="#2c3e50", foreground="white",
                        relief="flat", borderwidth=0,
                        font=("メイリオ", 9), wraplength=350)
        label.pack(padx=8, pady=5)
    
    def hide_tooltip(self):
        tw = self.tooltip_window
        self.tooltip_window = None
        if tw:
            tw.destroy()

def show_help_dialog():
    """包括的なヘルプダイアログの表示"""
    help_window = tk.Toplevel()
    help_window.title("3DCGレンダラー - ヘルプ")
    help_window.geometry("700x600")
    help_window.resizable(True, True)
    help_window.configure(bg=COLORS['bg_tertiary'])
    
    # ウィンドウを中央に配置
    help_window.update_idletasks()
    x = (help_window.winfo_screenwidth() // 2) - (700 // 2)
    y = (help_window.winfo_screenheight() // 2) - (600 // 2)
    help_window.geometry(f"700x600+{x}+{y}")
    
    # タブ付きヘルプのノートブック作成
    notebook = ttk.Notebook(help_window)
    notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # クイックスタートタブ
    quick_start_frame = ttk.Frame(notebook)
    notebook.add(quick_start_frame, text="クイックスタート")
    
    quick_start_text = tk.Text(quick_start_frame, wrap=tk.WORD, bg='white', font=('メイリオ', 10))
    quick_start_scrollbar = ttk.Scrollbar(quick_start_frame, orient=tk.VERTICAL, command=quick_start_text.yview)
    quick_start_text.configure(yscrollcommand=quick_start_scrollbar.set)
    
    quick_start_content = """
🚀 クイックスタートガイド

1. 基本的なレンダリング
   • 「🎨 シーンをレンダリング」をクリックまたはEnterキーを押してレンダリング
   • 品質設定を調整して高速/高品質レンダリングを選択
   • プリセットを使用して一般的な設定を適用

2. カメラ制御
   • 位置: X、Y、Z座標を設定
   • 回転: カメラビューを回転
   • プリセット: 正面、側面、上面、3/4ビュー

3. オブジェクト回転
   • 回転角度を度で設定
   • クイックボタンで一般的な回転を適用
   • リセットボタンで全ての回転をクリア

4. 品質設定
   • 走査間隔: 低い値 = 高品質、低速レンダリング
   • ピクセルサイズ: 低い値 = 細かいディテール、低速レンダリング
   • プリセット使用: 高品質、中品質、高速

5. キーボードショートカット
   • Enter / F5: レンダリング開始
   • Ctrl+1/2/3: 品質プリセット
   • ツールチップ: コントロールにマウスを置くとヘルプ表示
"""
    
    quick_start_text.insert(tk.END, quick_start_content)
    quick_start_text.config(state=tk.DISABLED)
    quick_start_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    quick_start_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # コントロールタブ
    controls_frame = ttk.Frame(notebook)
    notebook.add(controls_frame, text="コントロール詳細")
    
    controls_text = tk.Text(controls_frame, wrap=tk.WORD, bg='white', font=('メイリオ', 10))
    controls_scrollbar = ttk.Scrollbar(controls_frame, orient=tk.VERTICAL, command=controls_text.yview)
    controls_text.configure(yscrollcommand=controls_scrollbar.set)
    
    controls_content = """
🎛️ コントロール詳細リファレンス

品質設定
├─ 走査間隔: 走査線間でスキップするピクセル数
│  • 低い値 = 高品質、長いレンダリング時間
│  • 範囲: 1-10 (推奨: 1-4)
├─ ピクセルサイズ: レンダリングされる各ピクセルのサイズ
│  • 低い値 = 細かいディテール、長いレンダリング時間
│  • 範囲: 1-10 (推奨: 2-6)
└─ プリセット: クイック品質設定
   • 高品質: 走査=1, ピクセル=2 (最高品質)
   • 中品質: 走査=2, ピクセル=4 (バランス)
   • 高速: 走査=4, ピクセル=6 (クイックプレビュー)

カメラ設定
├─ 位置 (X, Y, Z): カメラのワールド座標
│  • X: 左(-) から 右(+)
│  • Y: 下(-) から 上(+)
│  • Z: 奥(-) から 手前(+)
├─ 焦点距離: カメラレンズの焦点距離
│  • 高い値 = 望遠 (ズームイン)
│  • 低い値 = 広角 (ズームアウト)
├─ 回転 (X°, Y°, Z°): カメラの向き
│  • X: ピッチ (上下傾斜)
│  • Y: ヨー (左右回転)
│  • Z: ロール (視軸周りの回転)
└─ プリセット: 一般的なカメラ位置
   • 正面: 標準正面ビュー
   • 側面: 横からのプロファイルビュー
   • 上面: 上からの俯瞰ビュー
   • 3/4: パースペクティブ3/4ビュー

オブジェクト変形
├─ 回転 (X°, Y°, Z°): 度単位でのオブジェクト回転
│  • 適用順序: X → Y → Z
│  • レンダリング間で回転は累積される
├─ クイック回転: 高速回転ショートカット
│  • 15°, 45°, 90°: Y軸回転を追加
│  • リセット: 全回転を0にクリア
└─ 注意: 回転値は各レンダリング後にリセットされます
"""
    
    controls_text.insert(tk.END, controls_content)
    controls_text.config(state=tk.DISABLED)
    controls_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    controls_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # ヒント・コツタブ
    tips_frame = ttk.Frame(notebook)
    notebook.add(tips_frame, text="ヒント・コツ")
    
    tips_text = tk.Text(tips_frame, wrap=tk.WORD, bg='white', font=('メイリオ', 10))
    tips_scrollbar = ttk.Scrollbar(tips_frame, orient=tk.VERTICAL, command=tips_text.yview)
    tips_text.configure(yscrollcommand=tips_scrollbar.set)
    
    tips_content = """
💡 ヒント・コツ

レンダリングパフォーマンス
• クイックプレビューには「高速」プリセットから始める
• 初期位置決めには高い走査間隔 (3-4) を使用
• 最終レンダリングでのみ「高品質」に切り替える
• 大きなピクセルサイズはレンダリングが大幅に高速

カメラ位置決め
• プリセットボタンで素早く良いアングルを見つける
• カメラをオブジェクト境界外に配置 (±100範囲)
• 負のZ値でカメラをシーンから後退させる
• 焦点距離を調整して被写体をフレーミング

オブジェクト回転
• 細かい調整には小さな増分 (15°) を使用
• 標準建築ビューには45°と90°を使用
• 大きな変更の間で回転をリセット
• Y軸回転が最も一般的に使用される

ワークフローのヒント
• 最初にカメラ位置を設定
• 位置決め作業には中品質を使用
• オブジェクト回転を段階的に適用
• キーボードショートカットで時間を節約

キーボードショートカット
• EnterまたはF5: シーンレンダリング
• Ctrl+1: 高品質プリセット
• Ctrl+2: 中品質プリセット
• Ctrl+3: 高速プリセット
• コントロールホバーで即座のヘルプツールチップ

トラブルシューティング
• 入力エラー: 全フィールドに有効な数字が含まれているか確認
• 遅いレンダリング: 走査間隔とピクセルサイズを増加
• 空のレンダリング: カメラ位置とオブジェクト境界を確認
• アプリケーション凍結: レンダリング完了を待つか強制終了
"""
    
    tips_text.insert(tk.END, tips_content)
    tips_text.config(state=tk.DISABLED)
    tips_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    tips_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # 閉じるボタン
    close_button = ttk.Button(help_window, text="閉じる", command=help_window.destroy)
    close_button.pack(pady=10)

# モダンスタイルの設定
def configure_modern_style():
    style = ttk.Style()
    style.theme_use('clam')
    
    # モダンボタンスタイルの設定
    style.configure('Modern.TButton',
                   background=COLORS['accent'],
                   foreground=COLORS['text_light'],
                   borderwidth=0,
                   focuscolor='none',
                   padding=(10, 8))
    style.map('Modern.TButton',
              background=[('active', COLORS['accent_hover']),
                         ('pressed', COLORS['accent_hover'])])
    
    # プライマリボタンスタイルの設定
    style.configure('Primary.TButton',
                   background=COLORS['success'],
                   foreground=COLORS['text_light'],
                   borderwidth=0,
                   focuscolor='none',
                   padding=(15, 12),
                   font=('メイリオ', 12, 'bold'))
    style.map('Primary.TButton',
              background=[('active', '#229954'),
                         ('pressed', '#1e8449')])
    
    # エントリスタイルの設定
    style.configure('Modern.TEntry',
                   fieldbackground='#ffffff',
                   borderwidth=1,
                   relief='solid',
                   padding=(8, 5))
    
    # ラベルスタイルの設定
    style.configure('Title.TLabel',
                   background=COLORS['bg_tertiary'],
                   foreground=COLORS['text_primary'],
                   font=('メイリオ', 14, 'bold'))
    
    style.configure('Subtitle.TLabel',
                   background=COLORS['bg_tertiary'],
                   foreground=COLORS['text_secondary'],
                   font=('メイリオ', 9))
    
    style.configure('Field.TLabel',
                   background=COLORS['bg_tertiary'],
                   foreground=COLORS['text_primary'],
                   font=('メイリオ', 10))

# モダンデザインによる改良されたスタートアップウィンドウ
def StartWindow():
    root = tk.Tk()
    root.title("3DCGレンダラー - ウィンドウ設定")
    root.geometry("500x350")
    root.resizable(False, False)
    root.configure(bg=COLORS['bg_tertiary'])
    
    # ウィンドウを中央に配置
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (500 // 2)
    y = (root.winfo_screenheight() // 2) - (350 // 2)
    root.geometry(f"500x350+{x}+{y}")
    
    configure_modern_style()
    
    # メインフレーム
    main_frame = ttk.Frame(root, style='Card.TFrame')
    main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
    
    # ヘッダー
    header_frame = ttk.Frame(main_frame)
    header_frame.pack(fill=tk.X, pady=(0, 20))
    
    title_label = tk.Label(header_frame, text="ディスプレイ設定",
                          font=('メイリオ', 18, 'bold'),
                          fg=COLORS['text_primary'],
                          bg=COLORS['bg_tertiary'])
    title_label.pack()
    
    subtitle_label = tk.Label(header_frame, 
                             text="レンダリングウィンドウの寸法を設定してください",
                             font=('メイリオ', 10),
                             fg=COLORS['text_secondary'],
                             bg=COLORS['bg_tertiary'])
    subtitle_label.pack()
    
    # 入力フレーム
    input_frame = ttk.Frame(main_frame)
    input_frame.pack(fill=tk.X, pady=10)
    
    # 幅設定
    width_frame = ttk.Frame(input_frame)
    width_frame.pack(fill=tk.X, pady=5)
    
    width_label = tk.Label(width_frame, text="幅：",
                          font=('メイリオ', 12, 'bold'),
                          fg=COLORS['text_primary'],
                          bg=COLORS['bg_tertiary'])
    width_label.pack(side=tk.LEFT, padx=(0, 10))
    
    width_entry = ttk.Entry(width_frame, font=('メイリオ', 11), width=8, style='Modern.TEntry')
    width_entry.pack(side=tk.LEFT, padx=(0, 5))
    width_entry.insert(0, "12")
    
    width_unit = tk.Label(width_frame, text="00 ピクセル",
                         font=('メイリオ', 11),
                         fg=COLORS['text_secondary'],
                         bg=COLORS['bg_tertiary'])
    width_unit.pack(side=tk.LEFT)
    
    # 高さ設定
    height_frame = ttk.Frame(input_frame)
    height_frame.pack(fill=tk.X, pady=5)
    
    height_label = tk.Label(height_frame, text="高さ：",
                           font=('メイリオ', 12, 'bold'),
                           fg=COLORS['text_primary'],
                           bg=COLORS['bg_tertiary'])
    height_label.pack(side=tk.LEFT, padx=(0, 10))
    
    height_entry = ttk.Entry(height_frame, font=('メイリオ', 11), width=8, style='Modern.TEntry')
    height_entry.pack(side=tk.LEFT, padx=(0, 5))
    height_entry.insert(0, "8")
    
    height_unit = tk.Label(height_frame, text="00 ピクセル",
                          font=('メイリオ', 11),
                          fg=COLORS['text_secondary'],
                          bg=COLORS['bg_tertiary'])
    height_unit.pack(side=tk.LEFT)
    
    # 要件情報
    req_frame = ttk.Frame(main_frame)
    req_frame.pack(fill=tk.X, pady=10)
    
    req_label = tk.Label(req_frame, 
                        text="• 最小幅: 1000 ピクセル\n• 最小高さ: 600 ピクセル",
                        font=('メイリオ', 9),
                        fg=COLORS['text_secondary'],
                        bg=COLORS['bg_tertiary'],
                        justify=tk.LEFT)
    req_label.pack()
    
    # ボタンとエラーフレーム
    button_frame = ttk.Frame(main_frame)
    button_frame.pack(fill=tk.X, pady=(20, 0))
    
    button = ttk.Button(button_frame, text="レンダラーを開始", style='Primary.TButton')
    button.pack(side=tk.RIGHT)
    
    error_label = tk.Label(button_frame, text="",
                          font=('メイリオ', 10),
                          fg=COLORS['danger'],
                          bg=COLORS['bg_tertiary'])
    error_label.pack(side=tk.LEFT)
    
    # ツールチップの追加
    ToolTip(width_entry, "幅を100ピクセル単位で入力\n例: 12 = 1200 ピクセル")
    ToolTip(height_entry, "高さを100ピクセル単位で入力\n例: 8 = 800 ピクセル")
    ToolTip(button, "この寸法で3Dレンダラーを開始")
    
    return root, width_entry, height_entry, button, error_label

# 改良されたレイアウトでモダンメインウィンドウ
def WindowMaker(WinX, WinY):
    root = tk.Tk()
    root.title("3DCGレンダラー")
    root.geometry(f"{WinX}x{WinY+250}")
    root.resizable(True, True)
    root.configure(bg=COLORS['bg_tertiary'])
    
    # メニューバーの追加
    menubar = tk.Menu(root)
    root.config(menu=menubar)
    
    # ヘルプメニュー
    help_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="ヘルプ", menu=help_menu)
    help_menu.add_command(label="ヘルプを表示", command=show_help_dialog)
    help_menu.add_separator()
    help_menu.add_command(label="このソフトについて", command=lambda: messagebox.showinfo(
        "このソフトについて", "3DCGレンダラー\nモダンGUI版\n\nレイキャスティング技術を使用した\nPythonベースの3Dグラフィックスレンダラー"))
    
    # レスポンシブデザインのためのグリッド重み設定
    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(0, weight=1)
    
    # メインコンテナ
    main_container = ttk.Frame(root)
    main_container.grid(row=0, column=0, sticky='nsew', padx=10, pady=10)
    main_container.grid_rowconfigure(0, weight=1)
    main_container.grid_columnconfigure(0, weight=1)
    
    # キャンバスフレーム
    canvas_frame = ttk.LabelFrame(main_container, text="レンダリング出力", padding=10)
    canvas_frame.grid(row=0, column=0, sticky='nsew', padx=(0, 5))
    canvas_frame.grid_rowconfigure(0, weight=1)
    canvas_frame.grid_columnconfigure(0, weight=1)
    
    # モダンスタイリングでレンダリングキャンバス
    canvas = tk.Canvas(canvas_frame, bg='#1a1a1a', width=WinX, height=WinY, 
                      highlightthickness=2, highlightbackground=COLORS['border'])
    canvas.grid(row=0, column=0, sticky='nsew')
    
    # 微妙なボーダー効果を追加
    canvas.create_rectangle(2, 2, WinX-2, WinY-2, outline=COLORS['accent'], width=1)
    
    return root, canvas, main_container

# 整理されたセクションでモダンコントロールパネルを作成
def GUIMaker(main_container, WS, ILL, CP, FL):
    configure_modern_style()
    
    # コントロールパネルフレーム
    control_frame = ttk.Frame(main_container)
    control_frame.grid(row=0, column=1, sticky='nsew', padx=(5, 0))
    control_frame.grid_columnconfigure(0, weight=1)
    
    # タイトルセクション
    title_frame = ttk.Frame(control_frame)
    title_frame.grid(row=0, column=0, sticky='ew', pady=(0, 20))
    title_frame.grid_columnconfigure(0, weight=1)
    
    title_label = tk.Label(title_frame, text="レンダリング制御",
                          font=('メイリオ', 16, 'bold'),
                          fg=COLORS['text_primary'],
                          bg=COLORS['bg_tertiary'])
    title_label.grid(row=0, column=0)
    
    # レンダリングボタン（目立つ位置に配置）
    render_button = ttk.Button(title_frame, text="🎨 シーンをレンダリング", style='Primary.TButton')
    render_button.grid(row=1, column=0, pady=(10, 0), sticky='ew')
    
    # ステータスラベル
    status_label = tk.Label(title_frame, text="レンダリング準備完了",
                           font=('メイリオ', 10),
                           fg=COLORS['text_secondary'],
                           bg=COLORS['bg_tertiary'])
    status_label.grid(row=2, column=0, pady=(5, 0))
    
    # 品質設定セクション
    quality_frame = ttk.LabelFrame(control_frame, text="品質設定", padding=15)
    quality_frame.grid(row=1, column=0, sticky='ew', pady=(0, 15))
    quality_frame.grid_columnconfigure(1, weight=1)
    
    # 走査線間隔
    ttk.Label(quality_frame, text="走査間隔：", style='Field.TLabel').grid(row=0, column=0, sticky='w', pady=5)
    ill_entry = ttk.Entry(quality_frame, width=10, style='Modern.TEntry')
    ill_entry.grid(row=0, column=1, sticky='ew', padx=(10, 0), pady=5)
    ill_entry.insert(0, str(ILL))
    
    ttk.Label(quality_frame, text="ピクセル", style='Subtitle.TLabel').grid(row=0, column=2, sticky='w', padx=(5, 0), pady=5)
    
    # ピクセルサイズ
    ttk.Label(quality_frame, text="ピクセルサイズ：", style='Field.TLabel').grid(row=1, column=0, sticky='w', pady=5)
    ws_entry = ttk.Entry(quality_frame, width=10, style='Modern.TEntry')
    ws_entry.grid(row=1, column=1, sticky='ew', padx=(10, 0), pady=5)
    ws_entry.insert(0, str(WS.z))
    
    ttk.Label(quality_frame, text="単位", style='Subtitle.TLabel').grid(row=1, column=2, sticky='w', padx=(5, 0), pady=5)
    
    # 品質プリセット
    preset_frame = ttk.Frame(quality_frame)
    preset_frame.grid(row=2, column=0, columnspan=3, sticky='ew', pady=(10, 0))
    
    ttk.Label(preset_frame, text="プリセット：", style='Field.TLabel').grid(row=0, column=0, sticky='w')
    high_btn = ttk.Button(preset_frame, text="高品質", style='Modern.TButton', width=8)
    high_btn.grid(row=0, column=1, padx=(10, 2))
    medium_btn = ttk.Button(preset_frame, text="中品質", style='Modern.TButton', width=8)
    medium_btn.grid(row=0, column=2, padx=2)
    fast_btn = ttk.Button(preset_frame, text="高速", style='Modern.TButton', width=8)
    fast_btn.grid(row=0, column=3, padx=2)
    
    # カメラ設定セクション
    camera_frame = ttk.LabelFrame(control_frame, text="カメラ設定", padding=15)
    camera_frame.grid(row=2, column=0, sticky='ew', pady=(0, 15))
    camera_frame.grid_columnconfigure(1, weight=1)
    camera_frame.grid_columnconfigure(3, weight=1)
    
    # 位置制御
    ttk.Label(camera_frame, text="位置", style='Title.TLabel').grid(row=0, column=0, columnspan=4, pady=(0, 10))
    
    ttk.Label(camera_frame, text="X：", style='Field.TLabel').grid(row=1, column=0, sticky='w', pady=2)
    cpx_entry = ttk.Entry(camera_frame, width=8, style='Modern.TEntry')
    cpx_entry.grid(row=1, column=1, sticky='ew', padx=(5, 10), pady=2)
    cpx_entry.insert(0, str(CP.x))
    
    ttk.Label(camera_frame, text="Y：", style='Field.TLabel').grid(row=1, column=2, sticky='w', pady=2)
    cpy_entry = ttk.Entry(camera_frame, width=8, style='Modern.TEntry')
    cpy_entry.grid(row=1, column=3, sticky='ew', padx=(5, 0), pady=2)
    cpy_entry.insert(0, str(CP.y))
    
    ttk.Label(camera_frame, text="Z：", style='Field.TLabel').grid(row=2, column=0, sticky='w', pady=2)
    cpz_entry = ttk.Entry(camera_frame, width=8, style='Modern.TEntry')
    cpz_entry.grid(row=2, column=1, sticky='ew', padx=(5, 10), pady=2)
    cpz_entry.insert(0, str(CP.z))
    
    ttk.Label(camera_frame, text="焦点距離：", style='Field.TLabel').grid(row=2, column=2, sticky='w', pady=2)
    fl_entry = ttk.Entry(camera_frame, width=8, style='Modern.TEntry')
    fl_entry.grid(row=2, column=3, sticky='ew', padx=(5, 0), pady=2)
    fl_entry.insert(0, str(FL))
    
    # カメラ回転
    ttk.Label(camera_frame, text="回転", style='Title.TLabel').grid(row=3, column=0, columnspan=4, pady=(15, 10))
    
    ttk.Label(camera_frame, text="X°：", style='Field.TLabel').grid(row=4, column=0, sticky='w', pady=2)
    crx_entry = ttk.Entry(camera_frame, width=8, style='Modern.TEntry')
    crx_entry.grid(row=4, column=1, sticky='ew', padx=(5, 10), pady=2)
    crx_entry.insert(0, "0")
    
    ttk.Label(camera_frame, text="Y°：", style='Field.TLabel').grid(row=4, column=2, sticky='w', pady=2)
    cry_entry = ttk.Entry(camera_frame, width=8, style='Modern.TEntry')
    cry_entry.grid(row=4, column=3, sticky='ew', padx=(5, 0), pady=2)
    cry_entry.insert(0, "0")
    
    ttk.Label(camera_frame, text="Z°：", style='Field.TLabel').grid(row=5, column=0, sticky='w', pady=2)
    crz_entry = ttk.Entry(camera_frame, width=8, style='Modern.TEntry')
    crz_entry.grid(row=5, column=1, sticky='ew', padx=(5, 10), pady=2)
    crz_entry.insert(0, "0")
    
    # カメラプリセット
    cam_preset_frame = ttk.Frame(camera_frame)
    cam_preset_frame.grid(row=6, column=0, columnspan=4, sticky='ew', pady=(10, 0))
    
    ttk.Label(cam_preset_frame, text="プリセット：", style='Field.TLabel').grid(row=0, column=0, sticky='w')
    front_btn = ttk.Button(cam_preset_frame, text="正面", style='Modern.TButton', width=6)
    front_btn.grid(row=0, column=1, padx=(10, 2))
    side_btn = ttk.Button(cam_preset_frame, text="側面", style='Modern.TButton', width=6)
    side_btn.grid(row=0, column=2, padx=2)
    top_btn = ttk.Button(cam_preset_frame, text="上面", style='Modern.TButton', width=6)
    top_btn.grid(row=0, column=3, padx=2)
    view34_btn = ttk.Button(cam_preset_frame, text="3/4", style='Modern.TButton', width=6)
    view34_btn.grid(row=0, column=4, padx=2)
    
    # オブジェクト設定セクション
    object_frame = ttk.LabelFrame(control_frame, text="オブジェクト変形", padding=15)
    object_frame.grid(row=3, column=0, sticky='ew', pady=(0, 15))
    object_frame.grid_columnconfigure(1, weight=1)
    object_frame.grid_columnconfigure(3, weight=1)
    
    ttk.Label(object_frame, text="回転（度）", style='Title.TLabel').grid(row=0, column=0, columnspan=4, pady=(0, 10))
    
    ttk.Label(object_frame, text="X°：", style='Field.TLabel').grid(row=1, column=0, sticky='w', pady=2)
    rx_entry = ttk.Entry(object_frame, width=8, style='Modern.TEntry')
    rx_entry.grid(row=1, column=1, sticky='ew', padx=(5, 10), pady=2)
    rx_entry.insert(0, "0")
    
    ttk.Label(object_frame, text="Y°：", style='Field.TLabel').grid(row=1, column=2, sticky='w', pady=2)
    ry_entry = ttk.Entry(object_frame, width=8, style='Modern.TEntry')
    ry_entry.grid(row=1, column=3, sticky='ew', padx=(5, 0), pady=2)
    ry_entry.insert(0, "0")
    
    ttk.Label(object_frame, text="Z°：", style='Field.TLabel').grid(row=2, column=0, sticky='w', pady=2)
    rz_entry = ttk.Entry(object_frame, width=8, style='Modern.TEntry')
    rz_entry.grid(row=2, column=1, sticky='ew', padx=(5, 10), pady=2)
    rz_entry.insert(0, "0")
    
    # クイック回転ボタン
    quick_rot_frame = ttk.Frame(object_frame)
    quick_rot_frame.grid(row=3, column=0, columnspan=4, sticky='ew', pady=(10, 0))
    
    ttk.Label(quick_rot_frame, text="クイック：", style='Field.TLabel').grid(row=0, column=0, sticky='w')
    rot15_btn = ttk.Button(quick_rot_frame, text="↻ 15°", style='Modern.TButton', width=6)
    rot15_btn.grid(row=0, column=1, padx=(10, 2))
    rot45_btn = ttk.Button(quick_rot_frame, text="↻ 45°", style='Modern.TButton', width=6)
    rot45_btn.grid(row=0, column=2, padx=2)
    rot90_btn = ttk.Button(quick_rot_frame, text="↻ 90°", style='Modern.TButton', width=6)
    rot90_btn.grid(row=0, column=3, padx=2)
    reset_btn = ttk.Button(quick_rot_frame, text="リセット", style='Modern.TButton', width=6)
    reset_btn.grid(row=0, column=4, padx=2)
    
    # 包括的なツールチップの追加
    ToolTip(render_button, "3Dシーンのレンダリングを開始\nキーボード：EnterまたはF5")
    
    ToolTip(ill_entry, "走査線間隔（スキップするピクセル数）\n低い値 = 高品質、低速レンダリング\n範囲：1-10、推奨：1-4")
    ToolTip(ws_entry, "レンダリングされる各ピクセルのサイズ\n低い値 = 細かいディテール、低速レンダリング\n範囲：1-10、推奨：2-6")
    
    ToolTip(high_btn, "高品質プリセット\n走査=1、ピクセル=2\nキーボード：Ctrl+1")
    ToolTip(medium_btn, "中品質プリセット\n走査=2、ピクセル=4\nキーボード：Ctrl+2")
    ToolTip(fast_btn, "高速プリセット\n走査=4、ピクセル=6\nキーボード：Ctrl+3")
    
    ToolTip(cpx_entry, "カメラX位置\n左(-)から右(+)\n推奨：-100から100")
    ToolTip(cpy_entry, "カメラY位置\n下(-)から上(+)\n推奨：-100から100")
    ToolTip(cpz_entry, "カメラZ位置\n奥(-)から手前(+)\n推奨：-150から-50")
    ToolTip(fl_entry, "カメラ焦点距離\n高い値 = 望遠（ズーム）\n低い値 = 広角")
    
    ToolTip(crx_entry, "カメラX回転（ピッチ）\n上下傾斜を度で指定")
    ToolTip(cry_entry, "カメラY回転（ヨー）\n左右回転を度で指定")
    ToolTip(crz_entry, "カメラZ回転（ロール）\n視軸周りの回転を度で指定")
    
    ToolTip(front_btn, "標準正面ビュー\n位置：(0, 0, -100)")
    ToolTip(side_btn, "プロファイル側面ビュー\n位置：(-100, 0, 0)")
    ToolTip(top_btn, "俯瞰上面ビュー\n位置：(0, 100, 0)")
    ToolTip(view34_btn, "3/4パースペクティブ\n位置：(-70, 50, -70)")
    
    ToolTip(rx_entry, "オブジェクトX軸回転\n最初に適用される回転")
    ToolTip(ry_entry, "オブジェクトY軸回転\n2番目に適用される回転")
    ToolTip(rz_entry, "オブジェクトZ軸回転\n最後に適用される回転")
    
    ToolTip(rot15_btn, "15°Y軸回転を追加\n細かい調整に適しています")
    ToolTip(rot45_btn, "45°Y軸回転を追加\n標準建築角度")
    ToolTip(rot90_btn, "90°Y軸回転を追加\n1/4回転")
    ToolTip(reset_btn, "全回転を0°にリセット\nX、Y、Z回転をクリア")
    
    # バインディング用の新しいボタンを含む全コントロールを返す
    preset_buttons = {
        'quality': {'high': high_btn, 'medium': medium_btn, 'fast': fast_btn},
        'camera': {'front': front_btn, 'side': side_btn, 'top': top_btn, '3/4': view34_btn},
        'rotation': {'15': rot15_btn, '45': rot45_btn, '90': rot90_btn, 'reset': reset_btn}
    }
    
    return (render_button, ill_entry, ws_entry, cpx_entry, cpy_entry, cpz_entry, 
            fl_entry, rx_entry, ry_entry, rz_entry, status_label, crx_entry, cry_entry, crz_entry, preset_buttons)