import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading
from MyPackage import WindowMaker, StartWindow, Rendering, Vector3, Camera, OBJ, GUIMaker, GetOption

# グローバル変数
RenderingNow = False
render_thread = None

# 品質プリセット
QUALITY_PRESETS = {
    '高品質': {'ill': 1, 'pixel_size': 2},
    '中品質': {'ill': 2, 'pixel_size': 4},
    '高速': {'ill': 4, 'pixel_size': 6}
}

# カメラプリセット
CAMERA_PRESETS = {
    '正面': {'pos': Vector3(0, 0, -100), 'rot': Vector3(0, 0, 0)},
    '側面': {'pos': Vector3(-100, 0, 0), 'rot': Vector3(0, 90, 0)},
    '上面': {'pos': Vector3(0, 100, 0), 'rot': Vector3(90, 0, 0)},
    '3/4': {'pos': Vector3(-70, 50, -70), 'rot': Vector3(15, 45, 0)}
}

def main():
    """改良された構造を持つメインアプリケーションエントリーポイント"""
    # デフォルト値を初期化
    ILL = 2
    WS = Vector3(1200, 600, 4)
    MCam = Camera(Pos=Vector3(0, 25, -100), RayLength=150, FocalLength=60)
    MainOBJ = OBJ()
    
    # モダンデザインでスタートアップウィンドウを表示
    show_startup_window(WS)
    
    # モダンGUIでメインウィンドウを作成
    root, canvas, main_container = WindowMaker(WS.x, WS.y)
    
    # GUIコントロールの作成
    controls = GUIMaker(main_container, WS, ILL, MCam.Pos, MCam.FocalLength)
    (render_button, ill_entry, ws_entry, cpx_entry, cpy_entry, cpz_entry, 
     fl_entry, rx_entry, ry_entry, rz_entry, status_label, crx_entry, cry_entry, crz_entry, preset_buttons) = controls
    
    # レンダリングフィードバック用のプログレスバーを追加
    progress_frame = ttk.Frame(main_container)
    progress_frame.grid(row=1, column=0, columnspan=2, sticky='ew', padx=10, pady=(0, 10))
    
    progress_label = ttk.Label(progress_frame, text="")
    progress_label.pack(side=tk.LEFT)
    
    progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate')
    progress_bar.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))
    
    def update_status(message, is_error=False, show_progress=False):
        """ステータスメッセージとプログレス表示を更新"""
        status_label.config(text=message)
        progress_label.config(text=message)
        
        if show_progress:
            progress_bar.start()
        else:
            progress_bar.stop()
        
        root.update_idletasks()
    
    def apply_quality_preset(preset_name):
        """品質プリセットをGUIコントロールに適用"""
        if preset_name in QUALITY_PRESETS:
            preset = QUALITY_PRESETS[preset_name]
            ill_entry.delete(0, tk.END)
            ill_entry.insert(0, str(preset['ill']))
            ws_entry.delete(0, tk.END)
            ws_entry.insert(0, str(preset['pixel_size']))
            update_status(f"{preset_name}プリセットを適用しました")
    
    def apply_camera_preset(preset_name):
        """カメラプリセットをGUIコントロールに適用"""
        if preset_name in CAMERA_PRESETS:
            preset = CAMERA_PRESETS[preset_name]
            
            # 位置を更新
            cpx_entry.delete(0, tk.END)
            cpx_entry.insert(0, str(preset['pos'].x))
            cpy_entry.delete(0, tk.END)
            cpy_entry.insert(0, str(preset['pos'].y))
            cpz_entry.delete(0, tk.END)
            cpz_entry.insert(0, str(preset['pos'].z))
            
            # 回転を更新
            crx_entry.delete(0, tk.END)
            crx_entry.insert(0, str(preset['rot'].x))
            cry_entry.delete(0, tk.END)
            cry_entry.insert(0, str(preset['rot'].y))
            crz_entry.delete(0, tk.END)
            crz_entry.insert(0, str(preset['rot'].z))
            
            update_status(f"{preset_name}カメラプリセットを適用しました")
    
    def quick_rotate(axis, degrees):
        """オブジェクトにクイック回転を適用"""
        entries = {'x': rx_entry, 'y': ry_entry, 'z': rz_entry}
        if axis in entries:
            current = entries[axis].get()
            try:
                new_value = int(current) + degrees
                entries[axis].delete(0, tk.END)
                entries[axis].insert(0, str(new_value))
                update_status(f"{axis.upper()}軸を{degrees}°回転しました")
            except ValueError:
                update_status("無効な回転値です", is_error=True)
    
    def reset_rotation():
        """全てのオブジェクト回転をゼロにリセット"""
        for entry in [rx_entry, ry_entry, rz_entry]:
            entry.delete(0, tk.END)
            entry.insert(0, "0")
        update_status("全ての回転をリセットしました")
    
    def validate_inputs():
        """レンダリング前に全ての入力フィールドを検証"""
        try:
            # GUIから値を取得
            ill_val = int(ill_entry.get())
            ws_val = int(ws_entry.get())
            
            # 品質設定を検証
            if ill_val <= 0:
                raise ValueError("走査間隔は0より大きい値にする必要があります")
            if ws_val <= 0:
                raise ValueError("ピクセルサイズは0より大きい値にする必要があります")
            
            # カメラ位置を検証（基本チェック）
            float(cpx_entry.get())
            float(cpy_entry.get())
            float(cpz_entry.get())
            int(fl_entry.get())
            
            # 回転を検証
            int(rx_entry.get())
            int(ry_entry.get())
            int(rz_entry.get())
            int(crx_entry.get())
            int(cry_entry.get())
            int(crz_entry.get())
            
            return True
            
        except ValueError as e:
            update_status(f"入力エラー: {str(e)}", is_error=True)
            return False
    
    def render_scene_threaded():
        """GUIの凍結を防ぐために別スレッドでシーンをレンダリング"""
        global RenderingNow
        
        try:
            # 入力値を取得
            (ILL, WS.z, MCam.Pos.x, MCam.Pos.y, MCam.Pos.z, MCam.FocalLength,
             RX, RY, RZ, MCam.Rotate.x, MCam.Rotate.y, MCam.Rotate.z) = GetOption(
                ill_entry, ws_entry, cpx_entry, cpy_entry, cpz_entry, fl_entry,
                rx_entry, ry_entry, rz_entry, crx_entry, cry_entry, crz_entry)
            
            # オブジェクトを回転
            MainOBJ.RotateALL(RX, RY, RZ)
            
            # キャンバスをクリア
            canvas.delete("all")
            canvas.create_rectangle(2, 2, WS.x-2, WS.y-2, outline="#3498db", width=1)
            
            # レンダリングを実行
            start_time = time.time()
            update_status("シーンをレンダリング中...", show_progress=True)
            
            Rendering(canvas, WS, MCam, MainOBJ, ILL=ILL)
            
            render_time = time.time() - start_time
            
            # 回転入力をリセット
            for entry, default in [(rx_entry, "0"), (ry_entry, "0"), (rz_entry, "0")]:
                entry.delete(0, tk.END)
                entry.insert(0, default)
            
            # 完了時間でステータスを更新
            root.after(0, lambda: update_status(f"レンダリング完了 {render_time:.2f}秒"))
            
        except Exception as e:
            root.after(0, lambda: update_status(f"レンダリングエラー: {str(e)}", is_error=True))
        
        finally:
            # レンダリングボタンを再有効化
            RenderingNow = False
            root.after(0, lambda: render_button.config(state=tk.NORMAL, text="🎨 シーンをレンダリング"))
            root.after(0, lambda: update_status("レンダリング準備完了"))
    
    def start_render():
        """検証付きでレンダリングプロセスを開始"""
        global RenderingNow, render_thread
        
        if RenderingNow:
            return
        
        if not validate_inputs():
            return
        
        # レンダリング状態を設定
        RenderingNow = True
        render_button.config(state=tk.DISABLED, text="⏳ レンダリング中...")
        
        # 別スレッドでレンダリングを開始
        render_thread = threading.Thread(target=render_scene_threaded, daemon=True)
        render_thread.start()
    
    # プリセットボタンをバインド
    preset_buttons['quality']['high'].config(command=lambda: apply_quality_preset('高品質'))
    preset_buttons['quality']['medium'].config(command=lambda: apply_quality_preset('中品質'))
    preset_buttons['quality']['fast'].config(command=lambda: apply_quality_preset('高速'))
    
    preset_buttons['camera']['front'].config(command=lambda: apply_camera_preset('正面'))
    preset_buttons['camera']['side'].config(command=lambda: apply_camera_preset('側面'))
    preset_buttons['camera']['top'].config(command=lambda: apply_camera_preset('上面'))
    preset_buttons['camera']['3/4'].config(command=lambda: apply_camera_preset('3/4'))
    
    preset_buttons['rotation']['15'].config(command=lambda: quick_rotate('y', 15))
    preset_buttons['rotation']['45'].config(command=lambda: quick_rotate('y', 45))
    preset_buttons['rotation']['90'].config(command=lambda: quick_rotate('y', 90))
    preset_buttons['rotation']['reset'].config(command=reset_rotation)
    
    # メインレンダリングボタンを設定
    render_button.config(command=start_render)
    
    # クイックレンダリング用のEnterキーをバインド
    root.bind("<Return>", lambda e: start_render())
    root.bind("<F5>", lambda e: start_render())  # F5でリフレッシュ/レンダリング
    
    # プリセットショートカットをバインド
    root.bind("<Control-1>", lambda e: apply_quality_preset('高品質'))
    root.bind("<Control-2>", lambda e: apply_quality_preset('中品質'))
    root.bind("<Control-3>", lambda e: apply_quality_preset('高速'))
    
    # ウィンドウクローズハンドラーを設定
    def on_closing():
        global render_thread
        if render_thread and render_thread.is_alive():
            if messagebox.askokcancel("終了", "レンダリング中です。強制終了しますか？"):
                root.destroy()
        else:
            root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # 初期ステータス
    update_status("レンダリング準備完了 - Enterキーまたは「シーンをレンダリング」をクリック")
    
    # メインループを開始
    root.mainloop()

def show_startup_window(WS):
    """モダンデザインで強化されたスタートアップウィンドウを表示"""
    startup_root, width_entry, height_entry, button, error_label = StartWindow()
    
    class InputError(Exception):
        pass
    
    def validate_and_start():
        try:
            # 入力値を取得
            width_val = int(width_entry.get())
            height_val = int(height_entry.get())
            
            # 実際のピクセル値に変換
            actual_width = width_val * 100
            actual_height = height_val * 100
            
            # 寸法を検証
            if actual_width < 1000:
                raise InputError("幅は最低10（1000ピクセル）にする必要があります")
            elif actual_height < 600:
                raise InputError("高さは最低6（600ピクセル）にする必要があります")
            elif actual_width > 3000:
                raise InputError("幅が大きすぎます（最大30 - 3000ピクセル）")
            elif actual_height > 2000:
                raise InputError("高さが大きすぎます（最大20 - 2000ピクセル）")
            
            # ウィンドウ寸法を設定
            WS.x = actual_width
            WS.y = actual_height
            
            # 成功メッセージを短時間表示
            error_label.config(text="✓ レンダラーを開始中...", fg="#27ae60")
            startup_root.update()
            startup_root.after(500, startup_root.destroy)
            
        except ValueError:
            error_label.config(text="有効な数字を入力してください")
        except InputError as e:
            error_label.config(text=str(e))
        except Exception as e:
            error_label.config(text=f"エラー: {str(e)}")
    
    # ボタンとEnterキーをバインド
    button.config(command=validate_and_start)
    startup_root.bind("<Return>", lambda e: validate_and_start())
    
    # 最初の入力にフォーカス
    width_entry.focus()
    
    # ウィンドウを中央表示
    startup_root.mainloop()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        messagebox.showerror("アプリケーションエラー", f"予期しないエラーが発生しました:\n{str(e)}")